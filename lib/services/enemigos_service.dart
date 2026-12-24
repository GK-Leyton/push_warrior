import 'dart:convert';
import 'dart:typed_data';

import 'package:http/http.dart' as http;

import '../models/monstruo.dart';

/// Sombra de un cuadro. Todo va en fracciones del lado de la imagen.
class SombraCuadro {
  final double cx, rx, ry, alfa;
  const SombraCuadro(this.cx, this.rx, this.ry, this.alfa);
}

/// Una animación del formato nuevo: WebP sin sombra + sombra por cuadro.
class AnimacionEnemigo {
  final Uint8List bytes;
  final bool bucle;
  final int cuadros;
  final int fps;
  final List<SombraCuadro> sombra;

  const AnimacionEnemigo({
    required this.bytes,
    required this.bucle,
    required this.cuadros,
    required this.fps,
    required this.sombra,
  });

  Duration get duracion => Duration(milliseconds: (cuadros * 1000 / fps).round());
}

/// Enemigo rediseñado según `herramientas/enemigos/ESTANDAR.md`.
class EnemigoRedisenado {
  /// Altura del suelo, en fracción del lado de la imagen.
  final double suelo;
  final int colorSombra;
  final Map<String, AnimacionEnemigo> animaciones;

  const EnemigoRedisenado({
    required this.suelo,
    required this.colorSombra,
    required this.animaciones,
  });

  static const acciones = ['idle', 'attack', 'damage', 'death'];

  /// Lanza [FormatException] si la ficha no cumple el estándar.
  static EnemigoRedisenado leer(
    Map<String, dynamic> ficha,
    Map<String, Uint8List> archivos,
  ) {
    if (ficha['version'] != 1) {
      throw FormatException('Versión de ficha no admitida: ${ficha['version']}');
    }
    final fps = (ficha['fps'] as num).toInt();
    final datos = ficha['animaciones'] as Map<String, dynamic>;
    return EnemigoRedisenado(
      suelo: (ficha['suelo'] as num).toDouble(),
      colorSombra: int.parse(ficha['color_sombra'] as String, radix: 16),
      animaciones: {
        for (final accion in acciones)
          accion: _animacion(accion, datos[accion], archivos[accion], fps),
      },
    );
  }

  static AnimacionEnemigo _animacion(
    String accion,
    dynamic datos,
    Uint8List? bytes,
    int fps,
  ) {
    if (datos is! Map || bytes == null) {
      throw FormatException('Falta la animación $accion');
    }
    final cuadros = (datos['cuadros'] as num).toInt();
    final sombra = [
      for (final s in datos['sombra'] as List)
        SombraCuadro(
          (s[0] as num).toDouble(),
          (s[1] as num).toDouble(),
          (s[2] as num).toDouble(),
          (s[3] as num).toDouble(),
        ),
    ];
    if (cuadros <= 0 || sombra.length != cuadros) {
      throw FormatException('La sombra de $accion no coincide con sus cuadros');
    }
    return AnimacionEnemigo(
      bytes: bytes,
      bucle: datos['bucle'] == true,
      cuadros: cuadros,
      fps: fps,
      sombra: sombra,
    );
  }
}

/// Descarga los enemigos rediseñados. Un enemigo lo está si junto a sus GIF
/// existe `ficha.json`; si no, la app sigue usando los GIF de siempre.
class EnemigosService {
  EnemigosService({http.Client? cliente}) : _cliente = cliente ?? http.Client();

  final http.Client _cliente;
  static const _maxEnMemoria = 6;
  static final Map<String, EnemigoRedisenado> _memoria = {};

  static String? carpetaDe(Monstruo m) {
    final idle = m.animaciones['idle'] ?? '';
    final corte = idle.lastIndexOf('/');
    return idle.startsWith('http') && corte > 8 ? idle.substring(0, corte) : null;
  }

  /// `null` si no está rediseñado o si algo falla: nunca impide el combate.
  Future<EnemigoRedisenado?> cargar(Monstruo m) async {
    final carpeta = carpetaDe(m);
    if (carpeta == null) return null;
    final guardado = _memoria[carpeta];
    if (guardado != null) return guardado;
    try {
      return await _descargar(carpeta).timeout(const Duration(seconds: 12));
    } catch (_) {
      return null;
    }
  }

  Future<EnemigoRedisenado?> _descargar(String carpeta) async {
    final r = await _cliente.get(Uri.parse('$carpeta/ficha.json'));
    if (r.statusCode != 200) return null;
    final ficha = jsonDecode(utf8.decode(r.bodyBytes)) as Map<String, dynamic>;
    // La revisión evita mezclar una ficha nueva con archivos viejos en caché.
    final revision = Uri.encodeQueryComponent('${ficha['revision']}');
    final archivos = <String, Uint8List>{};
    await Future.wait([
      for (final accion in EnemigoRedisenado.acciones)
        () async {
          final a = await _cliente.get(
            Uri.parse('$carpeta/$accion.webp?v=$revision'),
          );
          if (a.statusCode == 200) archivos[accion] = a.bodyBytes;
        }(),
    ]);
    final enemigo = EnemigoRedisenado.leer(ficha, archivos);
    if (_memoria.length >= _maxEnMemoria) _memoria.remove(_memoria.keys.first);
    return _memoria[carpeta] = enemigo;
  }

  void cerrar() => _cliente.close();
}
