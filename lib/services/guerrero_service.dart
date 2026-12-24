import 'dart:async';
import 'dart:convert';
import 'dart:ui' as ui;

import 'package:flutter/services.dart';

import '../utils/avatar_partes.dart';

/// Una pieza del guerrero ya coloreada: el dibujo y la sombra que deja sobre
/// lo que queda detrás. [x] e [y] la ubican en el lienzo común de 512.
class PiezaGuerrero {
  final ui.Image color, sombra;
  final double x, y;
  const PiezaGuerrero(this.color, this.sombra, this.x, this.y);
}

/// Medidas del esqueleto con las que se dibujaron las piezas.
class EsqueletoGuerrero {
  /// Hombro, codo y muñeca por lado ('der' / 'izq').
  final Map<String, List<ui.Offset>> codo;

  /// Ángulo del brazo y del antebrazo por lado, en grados.
  final Map<String, List<double>> angulo;
  final Map<String, double> anguloArma;
  final double suelo, alto;

  const EsqueletoGuerrero({
    required this.codo,
    required this.angulo,
    required this.anguloArma,
    required this.suelo,
    required this.alto,
  });
}

/// Un guerrero listo para pintar.
class GuerreroListo {
  final EsqueletoGuerrero esqueleto;
  final Map<String, PiezaGuerrero> piezas;
  final Map<String, String> partes;
  final bool reflejo;
  final ui.Color energia;

  const GuerreroListo({
    required this.esqueleto,
    required this.piezas,
    required this.partes,
    required this.reflejo,
    required this.energia,
  });
}

class _Hoja {
  final int ancho, alto;
  final double x, y;
  final List<String> mapas;
  final Uint8List px;
  const _Hoja(this.ancho, this.alto, this.x, this.y, this.mapas, this.px);
}

typedef _Rgb = List<double>;

/// Colorea y guarda las piezas de `assets/guerrero`, generadas con
/// `herramientas/enemigos/guerrero.py`.
///
/// Cada pieza trae un color fijo y un mapa por tinte, así que basta sumar:
/// `color = fijo + Σ mapa × tinte`. Conserva luces, dorados y sombras exactos.
class GuerreroService {
  GuerreroService._();

  static const _carpeta = 'assets/guerrero';
  static Future<Map<String, dynamic>>? _indice;
  static final Map<String, Future<_Hoja>> _hojas = {};

  // Las imágenes no se liberan a mano: un pintor puede seguir usándolas. Al
  // salir de esta memoria las recoge el recolector.
  static final Map<String, Future<PiezaGuerrero>> _piezas = {};
  static const _maxPiezas = 160;

  static Future<Map<String, dynamic>> _leerIndice() async {
    final texto = await rootBundle.loadString('$_carpeta/piezas.json');
    return jsonDecode(texto) as Map<String, dynamic>;
  }

  static Future<GuerreroListo> preparar({
    required Map<String, String> partes,
    required Map<String, String> tintes,
    double musculatura = 0,
    bool reflejo = false,
  }) async {
    final Map<String, dynamic> indice;
    try {
      indice = await (_indice ??= _leerIndice());
    } catch (_) {
      _indice = null; // que el siguiente intento vuelva a leer
      rethrow;
    }
    final p = AvatarPartes.completar(partes);
    final colores = _colores(tintes, reflejo);
    final datos = indice['piezas'] as Map<String, dynamic>;
    final nombres = [
      for (final n in _nombres(p, reflejo))
        if (datos.containsKey(n)) n,
    ];
    final listas = await Future.wait([
      for (final n in nombres)
        _pieza(n, datos[n] as Map<String, dynamic>, colores, musculatura, reflejo),
    ]);
    final e = colores['ojos']!;
    return GuerreroListo(
      esqueleto: _esqueleto(indice),
      piezas: Map.fromIterables(nombres, listas),
      partes: p,
      reflejo: reflejo,
      energia: ui.Color.fromARGB(255, e[0].round(), e[1].round(), e[2].round()),
    );
  }

  static EsqueletoGuerrero _esqueleto(Map<String, dynamic> j) {
    double n(dynamic v) => (v as num).toDouble();
    return EsqueletoGuerrero(
      codo: (j['codo'] as Map<String, dynamic>).map((l, v) => MapEntry(
          l, [for (final p in v as List) ui.Offset(n(p[0]), n(p[1]))])),
      angulo: (j['ang'] as Map<String, dynamic>)
          .map((l, v) => MapEntry(l, [for (final a in v as List) n(a)])),
      anguloArma: (j['arma_ang'] as Map<String, dynamic>)
          .map((k, v) => MapEntry(k, n(v))),
      suelo: n(j['suelo']),
      alto: n(j['alto']),
    );
  }

  /// Piezas que puede necesitar este personaje en cualquier animación.
  static List<String> _nombres(Map<String, String> p, bool reflejo) {
    final f = p['genero'] == 'guerrera' ? 'f_' : '';
    final ojos = reflejo ? 'furiosos' : p['ojos'];
    final boca = reflejo ? 'grunido' : p['boca'];
    return [
      if (reflejo) ...['reflejo/espejo', 'reflejo/pecho', 'reflejo/cara'],
      'espalda/${p['torso']}',
      'cabeza_atras/${p['cabeza']}',
      'cabello_atras/${p['cabello']}',
      if (f.isNotEmpty) ...[
        'f_cabello_atras/${p['cabello']}',
        'f_cabello/${p['cabello']}',
      ],
      '${f}piernas/${p['piernas']}',
      '${f}torso/${p['torso']}',
      'cinto/${p['piernas']}',
      '${f}cara/base',
      '${f}ojos/$ojos',
      '${f}ojos/cerrados',
      '${f}boca/$boca',
      '${f}boca/abierta',
      if (f.isEmpty) 'vello/${p['vello']}',
      'cabello/${p['cabello']}',
      if (p['cabello'] == 'trenza') 'trenza/frente',
      '${f}cejas/${p['cejas']}',
      'cabeza/${p['cabeza']}',
      for (final l in const ['izq', 'der']) ...[
        'brazo/$l',
        'antebrazo/$l',
        'mano_$l/${p['manos']}',
      ],
      'arma/${p['arma']}',
      'hombros/${p['torso']}',
    ];
  }

  // ---------------------------------------------------------------- colores

  static _Rgb _rgb(String hex, String clave) {
    final c = AvatarPartes.color(hex,
        porDefecto: AvatarPartes.color(AvatarPartes.tintesDefault[clave]!));
    return [c.r * 255, c.g * 255, c.b * 255];
  }

  static _Rgb _mezcla(_Rgb a, _Rgb b, double q) =>
      [for (var i = 0; i < 3; i++) a[i] + (b[i] - a[i]) * q];

  /// La energía siempre brilla: se lleva el color a su máxima intensidad.
  static _Rgb _vivo(_Rgb c) {
    final mayor = c.reduce((a, b) => a > b ? a : b);
    final menor = c.reduce((a, b) => a < b ? a : b);
    if (mayor < 1 || (mayor - menor) / mayor <= .25) return [255, 214, 140];
    return [for (final v in c) v * 255 / mayor];
  }

  static _Rgb _tono(_Rgb c, double e) {
    final g = (c[0] + c[1] + c[2]) / 3;
    return [for (final v in c) (g + (v - g) * .96) * e];
  }

  static Map<String, _Rgb> _colores(Map<String, String> tintes, bool reflejo) {
    final o = <String, _Rgb>{
      for (final k in AvatarPartes.tintesDefault.keys)
        k: k == 'ojos'
            ? _vivo(_rgb(tintes[k] ?? '', k))
            : _tono(_rgb(tintes[k] ?? '', k), k == 'piel' ? 1.12 : .95),
    };
    if (reflejo) {
      o['ojos'] = [255, 38, 48];
      o['piel'] = _mezcla(o['piel']!, [74, 64, 92], .72);
      o['principal'] = _mezcla(o['principal']!, [34, 18, 30], .62);
      o['secundario'] = _mezcla(o['secundario']!, [26, 18, 28], .66);
      o['cabello'] = _mezcla(o['cabello']!, [196, 190, 206], .86);
    }
    return o;
  }

  // ---------------------------------------------------------------- piezas

  static final _conVenas = RegExp(r'^(antebrazo|brazo|(f_)?torso)/');

  static Future<PiezaGuerrero> _pieza(
    String nombre,
    Map<String, dynamic> datos,
    Map<String, _Rgb> colores,
    double musculatura,
    bool reflejo,
  ) {
    final usados = <_Rgb>[];
    for (final m in (datos['mapas'] as List).cast<String>()) {
      var c = colores[m]!;
      // Las venas de energía se encienden a medida que gana músculo. Va por
      // escalones para no volver a colorear con cada victoria.
      if (m == 'ojos' && !reflejo && _conVenas.hasMatch(nombre)) {
        final e = .25 + .15 * (musculatura * 5).round();
        c = [for (final v in c) v * e];
      }
      usados.add(c);
    }
    final clave = '$nombre|$reflejo|'
        '${usados.map((c) => c.map((v) => v.round()).join(',')).join(';')}';
    final guardada = _piezas.remove(clave);
    if (guardada != null) return _piezas[clave] = guardada; // la más reciente
    if (_piezas.length >= _maxPiezas) _piezas.remove(_piezas.keys.first);
    final futura = _colorear(nombre, datos, usados, reflejo);
    _piezas[clave] = futura;
    unawaited(futura.then((_) {}, onError: (_) {
      _piezas.remove(clave);
      _hojas.remove(nombre);
    }));
    return futura;
  }

  static Future<_Hoja> _hoja(String nombre, Map<String, dynamic> d) async {
    final bytes =
        await rootBundle.load('$_carpeta/${nombre.replaceAll('/', '_')}.webp');
    final codec = await ui.instantiateImageCodec(bytes.buffer.asUint8List());
    final imagen = (await codec.getNextFrame()).image;
    final px = await imagen.toByteData(format: ui.ImageByteFormat.rawRgba);
    imagen.dispose();
    codec.dispose();
    return _Hoja(
      d['w'] as int,
      d['h'] as int,
      (d['x'] as num).toDouble(),
      (d['y'] as num).toDouble(),
      (d['mapas'] as List).cast<String>(),
      px!.buffer.asUint8List(),
    );
  }

  static Future<PiezaGuerrero> _colorear(
    String nombre,
    Map<String, dynamic> datos,
    List<_Rgb> tintes,
    bool reflejo,
  ) async {
    final h = await (_hojas[nombre] ??= _hoja(nombre, datos));
    final n = h.ancho * h.alto, s = h.px;
    final color = Uint8List(n * 4), sombra = Uint8List(n * 4);
    final cuantos = h.mapas.length;
    // El mapa m está en la franja 1 + (m+2)/3, canal (m+2)%3.
    final salto = [
      for (var m = 0; m < cuantos; m++) n * 4 * (1 + (m + 2) ~/ 3) + (m + 2) % 3,
    ];
    final esLuz = [for (final m in h.mapas) m == 'ojos'];
    for (var i = 0, j = 0; i < n; i++, j += 4) {
      final alfa = s[j + n * 4];
      sombra[j + 3] = s[j + n * 4 + 1];
      if (alfa == 0) continue;
      double r = s[j].toDouble(), g = s[j + 1].toDouble(), b = s[j + 2].toDouble();
      double lr = 0, lg = 0, lb = 0;
      for (var m = 0; m < cuantos; m++) {
        final v = s[j + salto[m]];
        if (v == 0) continue;
        final q = v / 255, c = tintes[m];
        if (esLuz[m]) {
          lr += q * c[0];
          lg += q * c[1];
          lb += q * c[2];
        } else {
          r += q * c[0];
          g += q * c[1];
          b += q * c[2];
        }
      }
      if (reflejo) {
        // Todo se apaga hacia un violeta ceniza, menos la energía.
        var l = (r * .3 + g * .59 + b * .11) / 255;
        if (l > 1) l = 1;
        final bajo = l < .5, f = bajo ? l * 2 : l * 2 - 1;
        r = r * .62 + (bajo ? 12 + 100 * f : 112 + 143 * f) * .38;
        g = g * .62 + (bajo ? 9 + 83 * f : 92 + 134 * f) * .38;
        b = b * .62 + (bajo ? 20 + 100 * f : 120 + 102 * f) * .38;
      }
      int fin(double v) => (v < 0 ? 0 : v > 255 ? 255 : v) * alfa ~/ 255;
      color[j] = fin(r + lr);
      color[j + 1] = fin(g + lg);
      color[j + 2] = fin(b + lb);
      color[j + 3] = alfa;
    }
    return PiezaGuerrero(
      await _imagen(color, h.ancho, h.alto),
      await _imagen(sombra, h.ancho, h.alto),
      h.x,
      h.y,
    );
  }

  static Future<ui.Image> _imagen(Uint8List px, int ancho, int alto) {
    final c = Completer<ui.Image>();
    ui.decodeImageFromPixels(
        px, ancho, alto, ui.PixelFormat.rgba8888, c.complete);
    return c.future;
  }
}
