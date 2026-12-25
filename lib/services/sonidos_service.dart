import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';

/// Efectos del combate. Se crean con `herramientas/sonidos/crear.py`.
enum Efecto {
  golpe('fx_golpe', .8),
  golpePerfecto('fx_golpe_perfecto', 1),
  fallo('fx_fallo', .6),
  enemigoAtaca('fx_enemigo_ataca', .95),
  teGolpean('fx_te_golpean', .8),
  rugido('fx_rugido', .85),
  enemigoCae('fx_enemigo_cae', 1),
  victoria('fx_victoria', 1),
  derrota('fx_derrota', 1);

  final String archivo;
  final double volumen;
  const Efecto(this.archivo, this.volumen);
}

/// Un efecto que no suena nunca debe interrumpir el combate.
class SonidosService {
  SonidosService._();
  static final instancia = SonidosService._();
  static const _canal = MethodChannel('push_warrior/sonidos');

  Future<void> preparar() =>
      _llamar('preparar', [for (final e in Efecto.values) e.archivo]);

  Future<void> tocar(Efecto e) =>
      _llamar('tocar', {'nombre': e.archivo, 'volumen': e.volumen});

  Future<void> _llamar(String metodo, Object datos) async {
    try {
      await _canal.invokeMethod<void>(metodo, datos);
    } catch (e) {
      debugPrint('Sonido no disponible: $e');
    }
  }
}
