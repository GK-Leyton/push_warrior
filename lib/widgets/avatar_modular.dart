import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';

import '../services/guerrero_service.dart';
import '../utils/crecimiento.dart';
import 'pintor_guerrero.dart';

export 'pintor_guerrero.dart' show AccionGuerrero;

/// El guerrero o la guerrera del jugador, a cuerpo completo y con movimiento.
///
/// Se hace más fornido con [derrotados]. [reflejo] lo convierte en el jefe
/// final: el mismo personaje, sombrío, agrietado y con su halo de espejo roto.
class AvatarModular extends StatefulWidget {
  final Map<String, String> partes;
  final Map<String, String> tintes;

  /// Lado del cuadro. Si es null, ocupa el espacio disponible.
  final double? tamano;
  final int derrotados;
  final bool reflejo;

  /// Solo cabeza y hombros.
  final bool busto;

  /// Con false queda quieto y no consume cuadros.
  final bool animado;
  final AccionGuerrero accion;

  /// Cambia para repetir la misma acción desde el principio.
  final int version;

  const AvatarModular({
    super.key,
    required this.partes,
    required this.tintes,
    this.tamano,
    this.derrotados = 0,
    this.reflejo = false,
    this.busto = false,
    this.animado = true,
    this.accion = AccionGuerrero.reposo,
    this.version = 0,
  });

  @override
  State<AvatarModular> createState() => _AvatarModularState();
}

class _AvatarModularState extends State<AvatarModular>
    with SingleTickerProviderStateMixin {
  late final Ticker _ticker = createTicker(_alTic);
  GuerreroListo? _listo;
  double _reloj = 0, _inicio = 0;
  int _turno = 0;

  double get _musculatura => Crecimiento.musculatura(widget.derrotados);

  @override
  void initState() {
    super.initState();
    _preparar();
    if (widget.animado) _ticker.start();
  }

  @override
  void didUpdateWidget(AvatarModular viejo) {
    super.didUpdateWidget(viejo);
    if (viejo.accion != widget.accion || viejo.version != widget.version) {
      _inicio = _reloj;
    }
    if (widget.animado != _ticker.isActive) {
      if (widget.animado) {
        _reloj = _inicio = 0; // el reloj del ticker también vuelve a cero
        _ticker.start();
      } else {
        _ticker.stop();
      }
    }
    // Siempre se vuelve a pedir: el editor modifica los mismos mapas. Si nada
    // cambió, las piezas ya están guardadas y sale de inmediato.
    _preparar();
  }

  Future<void> _preparar() async {
    final turno = ++_turno;
    try {
      final g = await GuerreroService.preparar(
        partes: widget.partes,
        tintes: widget.tintes,
        musculatura: _musculatura,
        reflejo: widget.reflejo,
      );
      if (mounted && turno == _turno) setState(() => _listo = g);
    } catch (e) {
      debugPrint('No se pudo dibujar al guerrero: $e');
    }
  }

  void _alTic(Duration d) =>
      setState(() => _reloj = d.inMicroseconds / 1000000);

  @override
  void dispose() {
    _ticker.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final g = _listo;
    var accion = widget.accion;
    var t = (_reloj - _inicio) * 1000 / accion.ms;
    if (t > 1) {
      if (accion == AccionGuerrero.muerte) {
        t = 1;
      } else {
        accion = AccionGuerrero.reposo;
      }
    }
    final Widget dibujo = g == null
        ? const SizedBox.expand()
        : RepaintBoundary(
            child: CustomPaint(
              size: Size.infinite,
              painter: PintorGuerrero(
                guerrero: g,
                accion: accion,
                t: t.clamp(0.0, 1.0),
                reloj: _reloj,
                musculatura: _musculatura,
                busto: widget.busto,
              ),
            ),
          );
    return widget.tamano == null
        ? dibujo
        : SizedBox.square(dimension: widget.tamano, child: dibujo);
  }
}
