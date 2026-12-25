import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'package:path_provider/path_provider.dart';

/// Guarda en el celular los fondos, la música y los enemigos ya descargados.
///
/// Al pasar de [tope] borra lo que lleva más tiempo sin usarse. La primera vez
/// que se usa un archivo en cada sesión se pregunta al servidor si cambió: si
/// no cambió, casi no gasta datos; sin internet se usa el guardado.
///
/// Cada archivo lleva al lado un `.json` con su versión. La fecha de
/// modificación del archivo es la de su último uso.
class CacheMedios {
  CacheMedios({
    http.Client? cliente,
    Future<Directory> Function()? carpeta,
    this.tope = 250 * 1024 * 1024,
  }) : _cliente = cliente ?? http.Client(),
       _abrir = carpeta ?? _carpetaDelSistema;

  static final instancia = CacheMedios();

  /// Bytes que puede ocupar en total.
  final int tope;
  final http.Client _cliente;
  final Future<Directory> Function() _abrir;

  Future<Directory?>? _carpeta;
  final Map<String, Future<_Medio>> _enCurso = {};
  final Set<String> _revisados = {};
  Future<void> _limpieza = Future.value();

  static const _esperaRevision = Duration(seconds: 4);
  static const _esperaDescarga = Duration(seconds: 60);

  static Future<Directory> _carpetaDelSistema() async =>
      Directory('${(await getTemporaryDirectory()).path}/medios');

  /// Contenido de [url]. Con [fija] no se revisa si cambió: es para
  /// direcciones que ya llevan la versión.
  Future<Uint8List> bytes(String url, {bool fija = false}) async {
    final m = await _obtener(url, fija);
    return m.bytes ?? await m.archivo!.readAsBytes();
  }

  /// Archivo local con [url], o `null` si no se pudo guardar.
  Future<File?> archivo(String url) async =>
      (await _obtener(url, false)).archivo;

  Future<_Medio> _obtener(String url, bool fija) =>
      _enCurso[url] ??= _buscar(url, fija).whenComplete(() {
        // Con llaves: devolver lo quitado la haría esperarse a sí misma.
        _enCurso.remove(url);
      });

  Future<Directory?> _preparar() async {
    try {
      return await (await _abrir()).create(recursive: true);
    } catch (e) {
      debugPrint('Sin carpeta para guardar medios: $e');
      return null;
    }
  }

  Future<_Medio> _buscar(String url, bool fija) async {
    final carpeta = await (_carpeta ??= _preparar());
    if (carpeta == null) return _Medio(null, (await _pedir(url)).bodyBytes);

    final archivo = File('${carpeta.path}/${nombre(url)}');
    final ficha = File('${archivo.path}.json');
    final version = await _version(url, archivo, ficha);
    if (version != null) {
      if (!fija && !_revisados.contains(url)) {
        try {
          final r = await _pedir(url, version: version);
          _revisados.add(url);
          if (r.statusCode == 200)
            return await _guardar(url, r, archivo, ficha);
        } catch (_) {
          // Sin conexión, o ya no está publicado: sirve el que tenemos.
        }
      }
      try {
        await archivo.setLastModified(DateTime.now());
      } catch (_) {}
      return _Medio(archivo, null);
    }
    final r = await _pedir(url);
    _revisados.add(url);
    return _guardar(url, r, archivo, ficha);
  }

  /// La versión guardada, o `null` si no hay un archivo completo.
  Future<String?> _version(String url, File archivo, File ficha) async {
    try {
      final f = jsonDecode(await ficha.readAsString()) as Map<String, dynamic>;
      final completo = f['url'] == url && f['bytes'] == await archivo.length();
      return completo ? f['version'] as String : null;
    } catch (_) {
      return null;
    }
  }

  Future<http.Response> _pedir(String url, {String? version}) async {
    final r = await _cliente
        .get(
          Uri.parse(url),
          headers: {
            if (version != null && version != '') 'If-None-Match': version,
          },
        )
        .timeout(version == null ? _esperaDescarga : _esperaRevision);
    if (r.statusCode == 200 || (version != null && r.statusCode == 304))
      return r;
    throw HttpException('Respuesta ${r.statusCode}', uri: Uri.parse(url));
  }

  Future<_Medio> _guardar(
    String url,
    http.Response r,
    File archivo,
    File ficha,
  ) async {
    final bytes = r.bodyBytes;
    try {
      // Se escribe aparte para no dejar nunca un archivo a medias.
      final nuevo = File('${archivo.path}.tmp');
      await nuevo.writeAsBytes(bytes, flush: true);
      await nuevo.rename(archivo.path);
      await ficha.writeAsString(
        jsonEncode({
          'url': url,
          'version': r.headers['etag'] ?? '',
          'bytes': bytes.length,
        }),
      );
    } catch (e) {
      debugPrint('No se pudo guardar un medio: $e');
      return _Medio(null, bytes);
    }
    _limpieza = _limpieza.then((_) => _limpiar(archivo.parent));
    return _Medio(archivo, bytes);
  }

  /// Termina cuando no queda limpieza pendiente.
  @visibleForTesting
  Future<void> get limpieza => _limpieza;

  Future<void> _limpiar(Directory carpeta) async {
    try {
      final usos = <(File, FileStat)>[];
      var total = 0;
      await for (final f in carpeta.list()) {
        if (f is! File || f.path.endsWith('.json')) continue;
        final s = await f.stat();
        usos.add((f, s));
        total += s.size;
      }
      if (total <= tope) return;
      usos.sort((a, b) => a.$2.modified.compareTo(b.$2.modified));
      // El último es el que se acaba de guardar: ese no se toca.
      for (final (f, s) in usos.take(usos.length - 1)) {
        if (total <= tope) break;
        await f.delete();
        total -= s.size;
        final ficha = File('${f.path}.json');
        if (await ficha.exists()) await ficha.delete();
      }
    } catch (e) {
      debugPrint('No se pudo limpiar la caché de medios: $e');
    }
  }

  /// Nombre de archivo para [url]: huella FNV-1a de 64 bits y su extensión.
  @visibleForTesting
  static String nombre(String url) {
    var h = 0xcbf29ce484222325;
    for (final b in utf8.encode(url)) {
      h = (h ^ b) * 0x100000001b3;
    }
    final alto = (h >>> 32).toRadixString(16).padLeft(8, '0');
    final bajo = (h & 0xffffffff).toRadixString(16).padLeft(8, '0');
    final ext = RegExp(r'\.(\w{2,5})$').firstMatch(Uri.parse(url).path);
    return '$alto$bajo${ext?[0] ?? ''}'.replaceAll('.json', '.ficha');
  }
}

class _Medio {
  final File? archivo;
  final Uint8List? bytes;
  const _Medio(this.archivo, this.bytes);
}
