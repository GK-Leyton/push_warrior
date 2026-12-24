import 'dart:math' as math;
import 'dart:typed_data';
import 'dart:ui' as ui;

import 'package:flutter/rendering.dart';

import '../services/guerrero_service.dart';

enum AccionGuerrero {
  reposo(2000),
  ataque(1000),
  danio(560),
  muerte(1500);

  const AccionGuerrero(this.ms);
  final int ms;
  Duration get duracion => Duration(milliseconds: ms);
}

/// Transformación 2D (a, b, c, d, e, f), en el orden habitual de los lienzos.
class _M {
  final double a, b, c, d, e, f;
  const _M(this.a, this.b, this.c, this.d, this.e, this.f);

  static const uno = _M(1, 0, 0, 1, 0, 0);

  _M por(_M o) => _M(
        a * o.a + c * o.b,
        b * o.a + d * o.b,
        a * o.c + c * o.d,
        b * o.c + d * o.d,
        a * o.e + c * o.f + e,
        b * o.e + d * o.f + f,
      );
  _M mover(double x, double y) => por(_M(1, 0, 0, 1, x, y));
  _M escalar(double x, [double? y]) => por(_M(x, 0, 0, y ?? x, 0, 0));
  _M girar(double grados) {
    final r = grados * math.pi / 180, s = math.sin(r), k = math.cos(r);
    return por(_M(k, s, -s, k, 0, 0));
  }

  Float64List get lista => Float64List.fromList(
      [a, b, 0, 0, c, d, 0, 0, 0, 0, 1, 0, e, f, 0, 1]);
}

/// Interpola suavemente entre pares (tiempo, valor).
double _kf(double t, List<double> p) {
  if (t <= p[0]) return p[1];
  for (var i = 2; i < p.length; i += 2) {
    if (t <= p[i]) {
      final u = (t - p[i - 2]) / (p[i] - p[i - 2]);
      return p[i - 1] + (p[i + 1] - p[i - 1]) * u * u * (3 - 2 * u);
    }
  }
  return p.last;
}

Offset _polar(Offset p, double grados, double largo) {
  final r = grados * math.pi / 180;
  return p + Offset(math.cos(r) * largo, math.sin(r) * largo);
}

/// Ángulos (hombro, codo) de los dos brazos, cargando y al golpear.
class _Golpe {
  final List<double> carga, golpe, cargaIzq, golpeIzq;
  final double giroCarga, giroGolpe;
  const _Golpe(this.carga, this.golpe, this.cargaIzq, this.golpeIzq,
      [this.giroCarga = 0, this.giroGolpe = 0]);
}

/// Dibuja al guerrero como una marioneta: cada pieza se mueve sobre su
/// articulación. [t] va de 0 a 1 dentro de [accion]; [reloj] son segundos
/// corridos, para lo que nunca se detiene.
class PintorGuerrero extends CustomPainter {
  final GuerreroListo guerrero;
  final AccionGuerrero accion;
  final double t, reloj;

  /// De 0 (recién llegado) a 1 (el máximo de su musculatura).
  final double musculatura;

  /// Encuadra cabeza y hombros, para los círculos pequeños.
  final bool busto;

  PintorGuerrero({
    required this.guerrero,
    required this.accion,
    required this.t,
    required this.reloj,
    required this.musculatura,
    this.busto = false,
  });

  static const _complexion = {
    'atletico': [1.0, 1.0, 1.0],
    'robusto': [1.13, 1.13, 1.0],
    'esbelto': [.88, .87, 1.03],
  };
  static const _tipo = {
    'espada': 'tajo',
    'hacha': 'tajo',
    'baculo': 'hechizo',
    'arco': 'disparo',
    'punos': 'aplasta',
    'escudo': 'embiste',
  };
  static const _golpes = {
    'tajo': _Golpe([-26, -88], [52, 38], [48, 96], [66, 84], -50, 118),
    'hechizo': _Golpe([10, -58], [62, -14], [112, 196], [58, 62], -10, -38),
    'disparo': _Golpe([108, 173], [110, 166], [133, 220], [92, 176], 8, 8),
    'aplasta': _Golpe([-62, -100], [84, 100], [-62, -100], [84, 100]),
    'embiste': _Golpe([96, 20], [60, 20], [40, 60], [98, 196]),
  };

  static final _pSombra = Paint()
    ..blendMode = BlendMode.srcATop
    ..filterQuality = FilterQuality.medium;
  static final _pColor = Paint()..filterQuality = FilterQuality.medium;

  @override
  void paint(Canvas canvas, Size size) {
    final lado = size.shortestSide;
    if (lado <= 0) return;
    final g = guerrero, h = g.esqueleto, p = g.partes, refl = g.reflejo;
    final suelo = h.suelo, mu = musculatura.clamp(0.0, 1.0);
    final mujer = p['genero'] == 'guerrera', fem = mujer ? 'f_' : '';
    final medidas = _complexion[p['cuerpo']] ?? _complexion['atletico']!;
    final ancho = medidas[0], brazoBase = medidas[1], alto = medidas[2];

    // Proporciones: los hombros y brazos crecen mucho más que la cintura.
    final hombros = ancho * (mujer ? .64 + .20 * mu : .82 + .36 * mu);
    final cintura = ancho * (mujer ? .80 + .08 * mu : .88 + .14 * mu);
    final grueso = brazoBase * (mujer ? .47 + .33 * mu : .66 + .62 * mu);
    final largo = .96 + .08 * mu;
    final mano = mujer ? .62 + .16 * mu : .84 + .32 * mu;
    final piernas = ancho * (mujer ? .84 + .08 * mu : .88 + .18 * mu);
    final hombrera = mujer ? .60 + .20 * mu : .80 + .36 * mu;
    final piernaLarga = mujer ? 1.27 : 1.0, alza = mujer ? 36.0 : 0.0;

    final ataca = accion == AccionGuerrero.ataque;
    final herido = accion == AccionGuerrero.danio;
    final muere = accion == AccionGuerrero.muerte;
    final reposo = accion == AccionGuerrero.reposo;
    final arma = p['arma']!;
    final tipo = _tipo[arma] ?? 'aplasta';
    final gp = _golpes[tipo]!;

    // ------------------------------------------------ postura general
    final f = (reloj / 2) % 1;
    final onda = 2 * math.pi * f;
    final res = reposo ? math.sin(onda) : 0.0;
    var est = 1 + .022 * res;
    var lag = reposo ? 5 * math.sin(onda - .9) : 0.0;
    var sube = 0.0, giro = 0.0, alfa = 1.0;
    var escala = refl ? 1.07 : 1.0;
    if (ataca) {
      est = tipo == 'aplasta'
          ? _kf(t, const [0, 1, .26, 1.07, .42, 1.08, .58, .78, .68, .80, .84, 1.03, 1, 1])
          : _kf(t, const [0, 1, .24, .90, .32, .90, .44, 1.07, .58, .94, .72, 1.02, 1, 1]);
      lag = _kf(t, const [0, 0, .26, -20, .33, -20, .56, 22, .66, 18, .84, -4, 1, 0]) *
          (tipo == 'aplasta' ? .4 : 1);
      sube = _kf(t, const [.32, 0, .45, 22, .57, 0]);
      escala *= _kf(t, const [.3, 1, .52, 1.09, .66, 1.09, .88, 1]);
    } else if (herido) {
      est = _kf(t, const [0, 1, .16, .90, .42, 1.04, .70, .99, 1, 1]);
      lag = _kf(t, const [0, 0, .16, -34, .44, 12, .72, -5, 1, 0]);
    } else if (muere) {
      est = _kf(t, const [0, 1, .10, .90, .24, 1.03, .50, .97, .60, .92, .72, 1]);
      lag = _kf(t, const [0, 0, .10, -30, .26, -8, .4, 0]);
      giro = _kf(t, const [.18, 0, .52, -86, .60, -80, .68, -84]);
      sube = _kf(t, const [.18, 0, .36, 70, .52, 62, .60, 74, .68, 62]);
      alfa = _kf(t, const [.70, 1, .98, 0]);
    }
    est *= alto;
    if (alfa <= 0) return;

    // ------------------------------------------------ encuadre
    final k = busto ? lado / 236 : lado * 1.02 / 640;
    final corre = !busto && ataca && (tipo == 'tajo' || tipo == 'hechizo')
        ? (refl ? 62 : 42) *
            lado / 640 *
            _kf(t, const [.42, 0, .56, 1, .68, 1, .92, 0])
        : 0.0;
    final origen = Offset(
      size.width / 2 - corre,
      busto
          ? size.height / 2 + (suelo - 158 + alza * 1.5) * k
          : (size.height - lado) / 2 + lado * .875,
    );
    canvas.save();
    canvas.translate(origen.dx, origen.dy);
    canvas.scale(k);
    canvas.translate(-256, -suelo);
    if (!busto) _sombraSuelo(canvas, hombros, lag, sube, giro, alfa, refl);

    // Capa propia: la sombra de una pieza solo cae sobre las que ya están.
    canvas.saveLayer(
        null, Paint()..color = Color.fromRGBO(0, 0, 0, alfa.clamp(0, 1)));
    final ex = escala / math.sqrt(est), ey = escala * est;
    final incl = lag / h.alto * escala;
    final base = const _M(1, 0, 0, 1, 0, 0)
        .mover(256 - giro * 1.6, suelo - sube)
        .girar(giro)
        .por(_M(ex, 0, -incl, ey, 0, 0))
        .mover(-256, -suelo - alza);

    // Algunos peinados tienen versión propia para la guerrera.
    String propia(String n) => g.piezas.containsKey('$fem$n') ? '$fem$n' : n;

    void pon(String nombre, [_M m = _M.uno]) {
      final c = g.piezas[nombre];
      if (c == null) return;
      canvas.save();
      canvas.transform(base.por(m).lista);
      canvas.drawImage(c.sombra, Offset(c.x, c.y), _pSombra);
      canvas.drawImage(c.color, Offset(c.x, c.y), _pColor);
      canvas.restore();
    }

    _M eje(double x, [double y = 0]) => _M(x, 0, 0, 1, 256 - 256 * x, y);

    // Torso en V: una malla que pasa del ancho de hombros al de cintura.
    void tronco(String nombre) {
      final c = g.piezas[nombre];
      if (c == null) return;
      const pasos = 14;
      final w = c.color.width.toDouble(), al = c.color.height.toDouble();
      final pos = Float32List((pasos + 1) * 4), tex = Float32List((pasos + 1) * 4);
      for (var i = 0; i <= pasos; i++) {
        final v = al * i / pasos;
        final u = ((c.y + v - 196) / 96).clamp(0.0, 1.0);
        final x = hombros + (cintura - hombros) * u * u * (3 - 2 * u);
        pos.setAll(i * 4, [
          256 + (c.x - 256) * x, c.y + v,
          256 + (c.x + w - 256) * x, c.y + v,
        ]);
        tex.setAll(i * 4, [0, v, w, v]);
      }
      final malla = ui.Vertices.raw(ui.VertexMode.triangleStrip, pos,
          textureCoordinates: tex);
      canvas.save();
      canvas.transform(base.mover(0, -1.6 * res).lista);
      for (final (img, modo) in [
        (c.sombra, BlendMode.srcATop),
        (c.color, BlendMode.srcOver),
      ]) {
        canvas.drawVertices(
          malla,
          BlendMode.srcOver,
          Paint()
            ..blendMode = modo
            ..shader = ui.ImageShader(
              img, TileMode.clamp, TileMode.clamp, _M.uno.lista,
              filterQuality: FilterQuality.medium,
            ),
        );
      }
      canvas.restore();
      malla.dispose();
    }

    // ------------------------------------------------ de atrás hacia adelante
    final cab = _M(1, 0, 0, 1, 1.5 * math.sin(onda - 1.7),
        -2.6 * res - (mujer ? 20 : 0));
    final vuelo = ataca
        ? _kf(t, const [0, 0, .25, -.08, .5, .16, .62, -.10, 1, 0])
        : .02 * math.sin(onda - 1.7);
    if (refl) {
      final crece = ataca ? 1 + .12 * _kf(t, const [.2, 0, .55, 1, .9, 0]) : 1.0;
      pon(
        'reflejo/espejo',
        _M.uno
            .mover(256, 176 - 6 * math.sin(reloj * 1.3))
            .girar(8 * math.sin(reloj * .7))
            .escalar(crece)
            .mover(-256, -176),
      );
    }
    pon(
      'espalda/${p['torso']}',
      _M.uno.mover(0, 200).por(_M(1, 0, -vuelo, 1, 0, 0)).por(
          _M(hombros, 0, 0, 1, 256 - 256 * hombros, -200)),
    );
    final tapado = p['cabeza'] == 'casco' || p['cabeza'] == 'capucha';
    if (p['cabeza'] == 'capucha') {
      pon('cabeza_atras/capucha', cab);
    } else {
      pon(propia('cabello_atras/${p['cabello']}'), cab);
    }
    pon(
      '${fem}piernas/${p['piernas']}',
      _M(piernas, 0, 0, piernaLarga, 256 - 256 * piernas,
          (suelo - 6) * (1 - piernaLarga) + alza),
    );
    tronco('${fem}torso/${p['torso']}');
    if (refl) tronco('reflejo/pecho');
    pon('cinto/${p['piernas']}', eje(cintura));
    pon('${fem}cara/base', cab);
    final parpadea = reposo && (f - .62).abs() < .028;
    final cerrados = parpadea || (muere && t > .5) || (herido && t < .45);
    pon('${fem}ojos/${cerrados ? 'cerrados' : refl ? 'furiosos' : p['ojos']}', cab);
    final grita = (ataca && t > .36 && t < .78) ||
        (herido && t < .7) ||
        (muere && t < .6);
    pon('${fem}boca/${grita ? 'abierta' : refl ? 'grunido' : p['boca']}', cab);
    if (refl) pon('reflejo/cara', cab);
    if (!mujer) pon('vello/${p['vello']}', cab);
    if (!tapado) pon(propia('cabello/${p['cabello']}'), cab);
    pon('${fem}cejas/${p['cejas']}', cab);
    pon('cabeza/${p['cabeza']}', cab);

    // ------------------------------------------------ brazos
    double lleva(double a, double carga, double golpe) {
      var v = a + (carga - a) * _kf(t, const [.02, 0, .27, 1]);
      v += (golpe - v) * _kf(t, const [.42, 0, .53, 1]);
      return v + (a - v) * _kf(t, const [.68, 0, .94, 1]);
    }

    final reposoDer = h.angulo['der']!;
    final reposoIzq = [for (final a in h.angulo['izq']!) 180 - a];
    final encoge = herido
        ? _kf(t, const [0, 0, .18, 1, .5, .6, 1, 0])
        : muere
            ? _kf(t, const [0, 0, .12, 1, .5, -1.4])
            : 0.0;
    var punta = const Offset(256, 300);
    for (final l in const ['izq', 'der']) {
      final iz = l == 'izq', cod = h.codo[l]!, a0 = h.angulo[l]!;
      final r = iz ? reposoIzq : reposoDer;
      var u = r[0] + 2 * res - 22 * encoge, v = r[1] + 2 * res - 58 * encoge;
      if (ataca) {
        final c = iz ? gp.cargaIzq : gp.carga, d = iz ? gp.golpeIzq : gp.golpe;
        u = lleva(r[0], c[0], d[0]);
        v = lleva(r[1], c[1], d[1]);
      }
      if (iz) {
        u = 180 - u;
        v = 180 - v;
      }
      final s = Offset(
          256 + (cod[0].dx - 256) * hombros, cod[0].dy - 2.4 * res);
      final codo = _polar(s, u, 72 * largo), muneca = _polar(codo, v, 70 * largo);
      _M hueso(Offset en, double w, double w0, Offset b) => _M.uno
          .mover(en.dx, en.dy)
          .girar(w)
          .escalar(largo, grueso)
          .girar(-w0)
          .mover(-b.dx, -b.dy);
      _M agarre(double w, double z) => _M.uno
          .mover(muneca.dx, muneca.dy)
          .girar(w)
          .escalar(z)
          .mover(-cod[2].dx, -cod[2].dy);
      final crece = ataca && (tipo == 'aplasta' || (tipo == 'embiste' && iz))
          ? 1 + .34 * _kf(t, const [.44, 0, .56, 1, .66, 1, .85, 0])
          : 1.0;
      pon('brazo/$l', hueso(s, u, a0[0], cod[0]));
      pon('antebrazo/$l', hueso(codo, v, a0[1], cod[1]));
      var giroMano = v - a0[1];
      final angArma = iz ? null : h.anguloArma[arma];
      if (angArma != null) {
        final da = ataca ? lleva(0, gp.giroCarga, gp.giroGolpe) : 0.0;
        if (ataca && tipo == 'tajo') {
          final w = _kf(t, const [.46, 0, .54, 1, .6, 1, .72, 0]);
          if (w > .02) _estela(canvas, base, s, muneca, angArma + da, w);
        }
        pon('arma/$arma', agarre(da, 1));
        giroMano = da;
        final tiro = tipo == 'disparo';
        punta = _polar(muneca, angArma + da + (tiro ? 90 : 0), tiro ? 70 : 118);
      }
      pon('mano_$l/${p['manos']}', agarre(giroMano, mano * crece));
      if (iz && arma == 'escudo') pon('arma/escudo', agarre(0, crece));
    }

    // ------------------------------------------------ hombreras, una por lado
    final hx = h.codo['der']![0].dx - 256;
    for (final d in const [-1.0, 1.0]) {
      final m = _M(hombrera, 0, 0, hombrera,
          256 + d * hx * hombros - (256 + d * hx) * hombrera,
          176 * (1 - hombrera) - 2.4 * res);
      final c = g.piezas['hombros/${p['torso']}'];
      if (c == null) break;
      canvas.save();
      canvas.transform(base.por(m).lista);
      canvas.clipRect(d < 0
          ? const Rect.fromLTRB(-200, -250, 256, 650)
          : const Rect.fromLTRB(256, -250, 712, 650));
      canvas.drawImage(c.sombra, Offset(c.x, c.y), _pSombra);
      canvas.drawImage(c.color, Offset(c.x, c.y), _pColor);
      canvas.restore();
    }
    if (p['cabello'] == 'trenza' && !tapado) {
      final v = math.sin(onda - 1);
      pon('trenza/frente', cab.por(_M(1, 0, .03 * v, 1, -6 * v, 0)));
    }
    if (ataca && !busto) _efecto(canvas, base, punta, tipo);
    canvas.restore();
    canvas.restore();
  }

  void _sombraSuelo(Canvas canvas, double hombros, double lag, double sube,
      double giro, double alfa, bool refl) {
    final caido = (giro / -84).clamp(0.0, 1.0);
    canvas.save();
    canvas.translate(256, guerrero.esqueleto.suelo);
    final alto = sube * (1 - caido); // tumbado ya no está en el aire
    canvas.scale(183 * hombros * (1 - alto / 160), 26);
    final c = refl ? const Color(0xFF000000) : const Color(0xFF08281E);
    final a = (refl ? .75 : .5) * alfa;
    canvas.drawCircle(
      Offset.zero,
      1,
      Paint()
        ..shader = ui.Gradient.radial(Offset.zero, 1, [
          c.withValues(alpha: a),
          c.withValues(alpha: a * .6),
          c.withValues(alpha: 0),
        ], const [0, .6, 1]),
    );
    canvas.restore();
  }

  // ---------------------------------------------------------------- efectos

  Color get _energia => guerrero.energia;

  void _estela(Canvas canvas, _M base, Offset hombro, Offset mano, double ang,
      double w) {
    final v = _polar(mano, ang, 120) - hombro;
    final radio = v.distance - 22, fin = v.direction;
    final c = Color.lerp(_energia, const Color(0xFFFFFFFF), .5)!;
    canvas.save();
    canvas.transform(base.lista);
    for (var i = 0; i < 14; i++) {
      canvas.drawArc(
        Rect.fromCircle(center: hombro, radius: radio),
        fin - (i + 1) * .12,
        .12,
        false,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 34
          ..color = c.withValues(alpha: w * .05 * (14 - i) / 3),
      );
    }
    canvas.restore();
  }

  void _luz(Canvas canvas, Offset en, double r, Color c, double a) {
    final alfa = a.clamp(0.0, 1.0);
    if (alfa <= 0 || r <= 0) return;
    canvas.drawCircle(
      en,
      r,
      Paint()
        ..shader = ui.Gradient.radial(en, r, [
          const Color(0xFFFFFFF5).withValues(alpha: alfa),
          c.withValues(alpha: alfa * .85),
          c.withValues(alpha: 0),
        ], const [0, .35, 1]),
    );
  }

  void _astro(Canvas canvas, Offset en, double r, int n, double ang, Color c) {
    canvas.drawPath(
      Path()
        ..addPolygon([
          for (var i = 0; i < 2 * n; i++)
            _polar(en, ang + i * 180 / n, i.isOdd ? r * .3 : r),
        ], true),
      Paint()..color = c,
    );
  }

  void _anillo(Canvas canvas, Rect r, double grosor, Color c) => canvas.drawOval(
      r,
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = grosor
        ..color = c);

  /// Carga, proyectil e impacto, según cómo pelea.
  void _efecto(Canvas canvas, _M base, Offset p, String tipo) {
    final c = _energia, lejos = tipo == 'hechizo' || tipo == 'disparo';
    final blanco = Offset(
        256,
        switch (tipo) {
          'aplasta' => 410,
          'disparo' => 330,
          _ => 300,
        });
    canvas.save();
    canvas.transform(base.lista);
    if (lejos && t > .06 && t < .4) {
      final q = _kf(t, const [.06, 0, .36, 1]);
      _luz(canvas, p, 20 + 34 * q, c, .9 * q);
      for (var i = 0; i < 8; i++) {
        final u = 1 - (t * 3.2 + i * .37) % 1;
        _luz(canvas, _polar(p, i * 45 + 200 * t, 10 + 48 * u), 8, c, q);
      }
    }
    if (lejos && t >= .4 && t < .6) {
      final u = (t - .4) / .2, e = .7 + 1.5 * math.pow(u, 1.6).toDouble();
      final en = Offset.lerp(p, blanco, math.pow(u, 1.15).toDouble())!;
      _luz(canvas, en, 62 * e, c, .95);
      if (tipo == 'disparo') {
        canvas.save();
        canvas.translate(en.dx, en.dy);
        canvas.rotate((en - p + const Offset(0, 30)).direction);
        canvas.scale(e);
        final flecha = Paint()..color = const Color(0xFFE8F6FF);
        canvas.drawRect(const Rect.fromLTWH(-74, -3, 70, 6), flecha);
        canvas.drawPath(
            Path()
              ..addPolygon(const [
                Offset(38, 0), Offset(-14, 20), Offset(-5, 0), Offset(-14, -20),
              ], true),
            flecha);
        canvas.restore();
      } else {
        _astro(canvas, en, 34 * e, 8, t * 500,
            Color.lerp(c, const Color(0xFFFFFFFF), .35)!);
        _astro(canvas, en, 20 * e, 8, -t * 400, const Color(0xFFFFFFFA));
      }
    }
    final ini = lejos ? .6 : .54;
    if (tipo != 'tajo' && t >= ini && t < ini + .26) {
      final q = (t - ini) / .26, a = math.pow(1 - q, 1.1).toDouble();
      final s = 1 - math.pow(1 - q, 2.2).toDouble();
      if (tipo == 'aplasta') {
        for (var i = 0; i < 12; i++) {
          _luz(
              canvas,
              Offset(256 + (i - 5.5) * (20 + 22 * s),
                  418 - math.sin((i + 1) / 13 * math.pi) * 60 * s),
              14 * (1 - q) + 4, const Color(0xFFC4B496), .7 * a);
        }
        _anillo(
            canvas,
            Rect.fromCenter(
                center: const Offset(256, 424),
                width: 2 * (60 + 150 * s), height: 2 * (10 + 18 * s)),
            6 * (1 - q) + 1, c.withValues(alpha: a));
      } else {
        final r = 50 + 58 * s;
        _luz(canvas, blanco, r * 1.2, c, a);
        _astro(canvas, blanco, r * 1.2, 7, 30 * q,
            const Color(0xFFFFFFFA).withValues(alpha: a * .95));
        _anillo(canvas, Rect.fromCircle(center: blanco, radius: r * 1.1),
            5 * (1 - q) + 1, c.withValues(alpha: a));
      }
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(PintorGuerrero v) =>
      v.guerrero != guerrero ||
      v.t != t ||
      v.reloj != reloj ||
      v.accion != accion ||
      v.musculatura != musculatura ||
      v.busto != busto;
}
