import 'dart:async';
import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';

import '../../../services/enemigos_service.dart';

/// Reproduce un enemigo del formato nuevo y dibuja su sombra.
///
/// Con `Image.network` el ataque podía empezar a la mitad, porque Flutter
/// reanuda la animación donde quedó. Aquí cada cambio de [accion] o [version]
/// arranca en el primer cuadro.
class EnemigoAnimado extends StatefulWidget {
  final EnemigoRedisenado enemigo;
  final String accion;

  /// Cambia para repetir la misma acción desde el principio.
  final int version;

  /// Repite también ataque, daño y muerte (vistas previas del panel).
  final bool repetir;

  const EnemigoAnimado({
    super.key,
    required this.enemigo,
    required this.accion,
    this.version = 0,
    this.repetir = false,
  });

  @override
  State<EnemigoAnimado> createState() => EnemigoAnimadoState();
}

class EnemigoAnimadoState extends State<EnemigoAnimado>
    with SingleTickerProviderStateMixin {
  late final Ticker _ticker = createTicker(_alTic);

  AnimacionEnemigo? _anim; // la que se está viendo
  ui.Codec? _codec;
  ui.Image? _imagen;
  int _cuadro = 0; // cuadros mostrados desde el inicio, sin dar la vuelta
  Duration _ahora = Duration.zero;
  Duration _inicio = Duration.zero;
  bool _ocupado = false;
  int _turno = 0;

  @visibleForTesting
  int get cuadroActual => _anim == null ? -1 : _cuadro % _anim!.cuadros;

  @override
  void initState() {
    super.initState();
    _ticker.start();
    unawaited(_empezar());
  }

  @override
  void didUpdateWidget(EnemigoAnimado oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.accion != widget.accion ||
        oldWidget.version != widget.version ||
        oldWidget.enemigo != widget.enemigo) {
      unawaited(_empezar());
    }
  }

  Future<void> _empezar() async {
    final turno = ++_turno;
    final anim = widget.enemigo.animaciones[widget.accion]!;
    ui.Codec? codec;
    try {
      codec = await ui.instantiateImageCodec(anim.bytes);
      final primero = await codec.getNextFrame();
      if (!mounted || turno != _turno) {
        primero.image.dispose();
        codec.dispose();
        return;
      }
      final codecViejo = _codec;
      final imagenVieja = _imagen;
      setState(() {
        _anim = anim;
        _codec = codec;
        _imagen = primero.image;
        _cuadro = 0;
        _inicio = _ahora;
      });
      imagenVieja?.dispose();
      // Si está decodificando, lo libera _avanzar al terminar.
      if (!_ocupado) codecViejo?.dispose();
    } catch (e) {
      codec?.dispose();
      debugPrint('No se pudo reproducir ${widget.accion}: $e');
    }
  }

  void _alTic(Duration ahora) {
    _ahora = ahora;
    final anim = _anim;
    if (anim == null || _ocupado) return;
    var meta = (ahora - _inicio).inMicroseconds * anim.fps ~/ 1000000;
    if (!anim.bucle && !widget.repetir) meta = math.min(meta, anim.cuadros - 1);
    if (meta <= _cuadro) return;
    if (meta - _cuadro > anim.fps ~/ 2) {
      // Volvemos de una pausa larga: seguir desde aquí, sin correr a alcanzar.
      final perdido = meta - _cuadro - 1;
      _inicio += Duration(microseconds: perdido * 1000000 ~/ anim.fps);
      meta = _cuadro + 1;
    }
    unawaited(_avanzar(meta));
  }

  Future<void> _avanzar(int meta) async {
    final codec = _codec!;
    _ocupado = true;
    ui.Image? nueva;
    var pasos = 0;
    try {
      while (_cuadro + pasos < meta && identical(codec, _codec) && mounted) {
        final f = await codec.getNextFrame();
        nueva?.dispose();
        nueva = f.image;
        pasos++;
      }
    } catch (e) {
      debugPrint('Cuadro ilegible: $e');
    } finally {
      _ocupado = false;
    }
    if (!mounted || !identical(codec, _codec)) {
      nueva?.dispose();
      codec.dispose();
      return;
    }
    if (nueva == null) return;
    final vieja = _imagen;
    setState(() {
      _imagen = nueva;
      _cuadro += pasos;
    });
    vieja?.dispose();
  }

  @override
  void dispose() {
    _turno++;
    _ticker.dispose();
    _imagen?.dispose();
    if (!_ocupado) _codec?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final anim = _anim;
    if (anim == null) return const SizedBox.expand();
    return RepaintBoundary(
      child: CustomPaint(
        size: Size.infinite,
        painter: PintorEnemigo(
          imagen: _imagen!,
          sombra: anim.sombra[_cuadro % anim.cuadros],
          suelo: widget.enemigo.suelo,
          colorSombra: widget.enemigo.colorSombra,
        ),
      ),
    );
  }
}

class PintorEnemigo extends CustomPainter {
  final ui.Image imagen;
  final SombraCuadro sombra;
  final double suelo;
  final int colorSombra;

  PintorEnemigo({
    required this.imagen,
    required this.sombra,
    required this.suelo,
    required this.colorSombra,
  });

  /// Radio, en desviaciones, donde la sombra ya no se ve.
  static const _alcance = 1.9;
  static final _paradas = List.generate(13, (i) => i / 12);

  /// Misma caída suave con la que se diseñan los enemigos.
  static double caida(double r) => math.exp(-math.pow(r, 2.6).toDouble());

  @override
  void paint(Canvas canvas, Size size) {
    final lado = size.shortestSide;
    if (lado <= 0) return;
    canvas.save();
    canvas.translate((size.width - lado) / 2, (size.height - lado) / 2);

    if (sombra.alfa > .004 && sombra.rx > 0 && sombra.ry > 0) {
      canvas.save();
      canvas.translate(sombra.cx * lado, suelo * lado);
      canvas.scale(sombra.rx * lado * _alcance, sombra.ry * lado * _alcance);
      final color = Color(0xFF000000 | colorSombra);
      canvas.drawCircle(
        Offset.zero,
        1,
        Paint()
          ..shader = ui.Gradient.radial(Offset.zero, 1, [
            for (final p in _paradas)
              color.withValues(
                alpha: p == 1 ? 0 : sombra.alfa * caida(p * _alcance),
              ),
          ], _paradas),
      );
      canvas.restore();
    }

    canvas.drawImageRect(
      imagen,
      Rect.fromLTWH(0, 0, imagen.width.toDouble(), imagen.height.toDouble()),
      Rect.fromLTWH(0, 0, lado, lado),
      Paint()..filterQuality = FilterQuality.medium,
    );
    canvas.restore();
  }

  @override
  bool shouldRepaint(PintorEnemigo viejo) =>
      viejo.imagen != imagen || viejo.sombra != sombra;
}
