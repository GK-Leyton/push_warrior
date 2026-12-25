import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../../models/bioma.dart';
import '../../../theme/app_theme.dart';

/// Colores del combate: oscuro y dorado, para que el bioma sea el protagonista.
class ColoresCombate {
  ColoresCombate._();
  static const oro = Color(0xFFFFC860);
  static const oroClaro = Color(0xFFFFE3A8);
  static const bronce = Color(0xFF5B4630);
  static const velo = Color(0xB3100C18);

  /// Tono del bioma llevado casi a negro: lo que hay debajo del escenario.
  static Color profundo(Bioma? bioma) {
    final v = int.tryParse(
      (bioma?.color ?? '').replaceFirst('#', ''),
      radix: 16,
    );
    final h = HSLColor.fromColor(Color(0xFF000000 | (v ?? 0x201A33)));
    return h
        .withSaturation(h.saturation.clamp(0.0, .45))
        .withLightness(.065)
        .toColor();
  }
}

const _sombraTexto = [Shadow(color: Colors.black, blurRadius: 5)];

/// Reparte la pantalla: un solo escenario con el enemigo de pie sobre el bioma
/// y, delante, el espejo donde se ve el jugador.
class EscenarioCombate extends StatelessWidget {
  final Widget fondo;
  final Color colorProfundo;
  final Widget cabecera, vidaEnemigo, reglas, espejo, vidaJugador;
  final Widget? enemigo;

  /// Altura de los pies dentro del cuadro del enemigo (0 arriba, 1 abajo).
  final double suelo;

  const EscenarioCombate({
    super.key,
    required this.fondo,
    required this.colorProfundo,
    required this.cabecera,
    required this.vidaEnemigo,
    required this.reglas,
    required this.espejo,
    required this.vidaJugador,
    this.enemigo,
    this.suelo = .8,
  });

  /// Dónde pisan los enemigos en la imagen del bioma.
  static const pisoBioma = .67;

  @override
  Widget build(BuildContext context) {
    final borde = MediaQuery.paddingOf(context);
    return LayoutBuilder(
      builder: (context, c) {
        final w = c.maxWidth;
        final lado = (c.maxHeight * .56).clamp(w, w * 1.3);
        final pies = lado * pisoBioma;
        final arriba = borde.top + 88;
        final enem = math.min(w * .95, (pies - arriba) / suelo * 1.28);
        return Stack(
          clipBehavior: Clip.hardEdge,
          children: [
            Positioned.fill(child: ColoredBox(color: colorProfundo)),
            Positioned(
              left: (w - lado) / 2,
              top: 0,
              width: lado,
              height: lado,
              child: fondo,
            ),
            // El suelo del bioma se funde con la parte de abajo: sin costura.
            Positioned(
              left: 0,
              right: 0,
              top: 0,
              height: lado + 1,
              child: DecoratedBox(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    colors: [
                      Colors.black.withValues(alpha: .62),
                      Colors.black.withValues(alpha: 0),
                      colorProfundo.withValues(alpha: 0),
                      colorProfundo,
                    ],
                    stops: const [0, .3, .64, 1],
                  ),
                ),
              ),
            ),
            if (enemigo != null)
              Positioned(
                left: (w - enem) / 2,
                top: pies - enem * suelo,
                width: enem,
                height: enem,
                child: enemigo!,
              ),
            Positioned(
              left: 14,
              right: 14,
              top: borde.top + 4,
              child: Column(children: [cabecera, vidaEnemigo]),
            ),
            Positioned(
              left: 0,
              right: 0,
              top: pies + 14,
              bottom: borde.bottom + 12,
              child: Column(
                children: [
                  reglas,
                  Expanded(
                    child: Padding(
                      padding: const EdgeInsets.symmetric(vertical: 8),
                      child: espejo,
                    ),
                  ),
                  Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 18),
                    child: vidaJugador,
                  ),
                ],
              ),
            ),
          ],
        );
      },
    );
  }
}

/// Marco del espejo. Se llena de luz con [progreso]: así se ve qué tan
/// profunda va la repetición sin apartar la vista de uno mismo.
class MarcoEspejo extends StatelessWidget {
  final double progreso;

  /// Ancho entre alto de la imagen que va dentro.
  final double proporcion;
  final Widget? izquierda, derecha;
  final Widget child;

  const MarcoEspejo({
    super.key,
    required this.child,
    this.progreso = 0,
    this.proporcion = 2 / 3,
    this.izquierda,
    this.derecha,
  });

  static const _grosor = 6.0;
  static const _lateral = 66.0;

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, c) {
        const g = _grosor * 2;
        final libre = math.max(40.0, c.maxWidth - 2 * _lateral);
        final alto = math.max(
          40.0,
          math.min(c.maxHeight - g, (libre - g) / proporcion),
        );
        final ancho = alto * proporcion;
        final lado = (c.maxWidth - ancho - g) / 2;
        return Stack(
          fit: StackFit.expand,
          children: [
            if (izquierda != null)
              Positioned(
                left: 0,
                top: 0,
                bottom: 0,
                width: lado,
                child: Center(child: izquierda),
              ),
            Center(
              child: SizedBox(
                width: ancho + g,
                height: alto + g,
                child: TweenAnimationBuilder<double>(
                  tween: Tween(end: progreso.clamp(0.0, 1.0)),
                  duration: const Duration(milliseconds: 120),
                  builder: (context, p, dentro) => CustomPaint(
                    foregroundPainter: _PintorMarco(p),
                    child: dentro,
                  ),
                  child: Padding(
                    padding: const EdgeInsets.all(_grosor),
                    child: ClipRRect(
                      borderRadius: BorderRadius.circular(16),
                      child: ColoredBox(color: Colors.black, child: child),
                    ),
                  ),
                ),
              ),
            ),
            if (derecha != null)
              Positioned(
                right: 0,
                top: 0,
                bottom: 0,
                width: lado,
                child: Center(child: derecha),
              ),
          ],
        );
      },
    );
  }
}

class _PintorMarco extends CustomPainter {
  final double progreso;
  _PintorMarco(this.progreso);

  @override
  void paint(Canvas canvas, Size size) {
    const g = MarcoEspejo._grosor;
    final marco = RRect.fromRectAndRadius(
      Rect.fromLTWH(g / 2, g / 2, size.width - g, size.height - g),
      const Radius.circular(20),
    );
    // Penumbra del cristal, para que la cámara no parezca una foto pegada.
    canvas.drawRRect(
      marco.deflate(g / 2),
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 16
        ..color = Colors.black.withValues(alpha: .34)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 10),
    );
    final trazo = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = g;
    canvas.drawRRect(marco, trazo..color = ColoresCombate.bronce);

    if (progreso > .01) {
      final lleno = progreso >= .99;
      final color = lleno ? const Color(0xFF8CF5B0) : ColoresCombate.oro;
      final corte = size.height * (1 - progreso);
      canvas.save();
      canvas.clipRect(
        Rect.fromLTRB(-30, corte, size.width + 30, size.height + 30),
      );
      canvas.drawRRect(
        marco,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = g + 5
          ..color = color.withValues(alpha: .35 + .4 * progreso)
          ..maskFilter = MaskFilter.blur(BlurStyle.normal, 5 + 6 * progreso),
      );
      canvas.drawRRect(marco, trazo..color = color);
      canvas.restore();
    }
    canvas.drawRRect(
      marco.deflate(g / 2),
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1
        ..color = ColoresCombate.oroClaro.withValues(alpha: .4),
    );

    for (final y in [g / 2, size.height - g / 2]) {
      final gema = Path();
      for (var i = 0; i < 8; i++) {
        final r = i.isEven ? 11.0 : 4.6, a = i * math.pi / 4;
        final p = Offset(size.width / 2 + r * math.sin(a), y - r * math.cos(a));
        i == 0 ? gema.moveTo(p.dx, p.dy) : gema.lineTo(p.dx, p.dy);
      }
      gema.close();
      canvas.drawPath(gema, Paint()..color = ColoresCombate.oro);
      canvas.drawPath(
        gema,
        Paint()
          ..style = PaintingStyle.stroke
          ..color = const Color(0xFF6B4A1C),
      );
    }
  }

  @override
  bool shouldRepaint(_PintorMarco viejo) => viejo.progreso != progreso;
}

/// Barra de vida con el daño reciente en blanco, que baja con retraso.
class BarraVida extends StatelessWidget {
  final double fraccion;
  final List<Color> colores;
  final String texto;

  const BarraVida({
    super.key,
    required this.fraccion,
    required this.colores,
    required this.texto,
  });

  static const enemigo = [Color(0xFFFF8A6B), Color(0xFFC93A35)];
  static const jugador = [Color(0xFF7FDDA0), Color(0xFF2C8F5A)];

  @override
  Widget build(BuildContext context) {
    final f = fraccion.isFinite ? fraccion.clamp(0.0, 1.0) : 0.0;
    return Container(
      height: 20,
      clipBehavior: Clip.antiAlias,
      foregroundDecoration: BoxDecoration(
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: Colors.white.withValues(alpha: .28)),
      ),
      decoration: BoxDecoration(
        color: Colors.black.withValues(alpha: .62),
        borderRadius: BorderRadius.circular(10),
      ),
      child: Stack(
        fit: StackFit.expand,
        children: [
          AnimatedFractionallySizedBox(
            duration: const Duration(milliseconds: 650),
            curve: Curves.easeIn,
            alignment: Alignment.centerLeft,
            widthFactor: f,
            child: ColoredBox(color: Colors.white.withValues(alpha: .75)),
          ),
          AnimatedFractionallySizedBox(
            duration: const Duration(milliseconds: 130),
            alignment: Alignment.centerLeft,
            widthFactor: f,
            child: DecoratedBox(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: colores,
                ),
              ),
            ),
          ),
          Center(
            child: Text(
              texto,
              maxLines: 1,
              style: const TextStyle(
                color: Colors.white,
                fontSize: 12,
                height: 1,
                fontWeight: FontWeight.w700,
                shadows: _sombraTexto,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/// Etiqueta oscura con icono (reglas activas, tiempo, avisos).
class Ficha extends StatelessWidget {
  final IconData? icono;
  final String texto;
  final Color color;
  final double tamano;
  final bool destacada;

  const Ficha(
    this.texto, {
    super.key,
    this.icono,
    this.color = ColoresCombate.oroClaro,
    this.tamano = 11.5,
    this.destacada = false,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: EdgeInsets.symmetric(
        horizontal: tamano * .85,
        vertical: tamano * .38,
      ),
      decoration: BoxDecoration(
        color: destacada ? AppTheme.peligro : ColoresCombate.velo,
        borderRadius: BorderRadius.circular(tamano * 1.4),
        border: Border.all(color: color.withValues(alpha: .45)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (icono != null) ...[
            Icon(icono, size: tamano * 1.25, color: color),
            SizedBox(width: tamano * .4),
          ],
          Flexible(
            child: Text(
              texto,
              textAlign: TextAlign.center,
              style: TextStyle(
                color: Colors.white,
                fontSize: tamano,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/// Contador a la izquierda del espejo.
class ContadorReps extends StatelessWidget {
  final int reps, perfectas;
  final String ejercicio;
  final List<Widget> estados;

  const ContadorReps({
    super.key,
    required this.reps,
    required this.perfectas,
    required this.ejercicio,
    this.estados = const [],
  });

  @override
  Widget build(BuildContext context) {
    TextStyle estilo(double t, Color c, [FontWeight p = FontWeight.w600]) =>
        TextStyle(
          color: c,
          fontSize: t,
          height: 1.15,
          fontWeight: p,
          shadows: _sombraTexto,
        );
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 4),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          // Cada repetición hace saltar el número.
          TweenAnimationBuilder<double>(
            key: ValueKey(reps),
            tween: Tween(begin: reps == 0 ? 1 : 1.45, end: 1),
            duration: const Duration(milliseconds: 320),
            curve: Curves.easeOutBack,
            builder: (_, k, hijo) => Transform.scale(scale: k, child: hijo),
            child: FittedBox(
              child: Text(
                '$reps',
                style: estilo(42, ColoresCombate.oro, FontWeight.w800),
              ),
            ),
          ),
          Text(
            ejercicio,
            textAlign: TextAlign.center,
            style: estilo(11.5, Colors.white),
          ),
          if (perfectas > 0)
            Padding(
              padding: const EdgeInsets.only(top: 8),
              child: Text(
                perfectas == 1 ? '1 perfecta' : '$perfectas perfectas',
                textAlign: TextAlign.center,
                style: estilo(11.5, const Color(0xFF9BE8B4)),
              ),
            ),
          for (final e in estados)
            Padding(
              padding: const EdgeInsets.only(top: 8),
              child: FittedBox(child: e),
            ),
        ],
      ),
    );
  }
}
