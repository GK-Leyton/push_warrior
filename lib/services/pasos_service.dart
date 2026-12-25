import 'package:flutter/services.dart';

import '../utils/esfuerzo.dart';

/// Lo que sabe el contador nativo (ver PasosService.kt).
class EstadoPasos {
  final bool sensor;
  final bool permiso;
  final bool encendido;

  /// Día actual según el teléfono, AAAA-MM-DD.
  final String fecha;
  final int pasos;

  /// Pasos de los días anteriores, por fecha.
  final Map<String, int> historial;

  /// null si no se han indicado la altura y el peso.
  final Cuerpo? cuerpo;

  const EstadoPasos({
    this.sensor = false,
    this.permiso = false,
    this.encendido = false,
    required this.fecha,
    this.pasos = 0,
    this.historial = const {},
    this.cuerpo,
  });

  /// Todos los días conocidos, con el de hoy.
  Map<String, int> get porDia => {
        ...historial,
        if (contando || pasos > 0) fecha: pasos,
      };

  bool get contando => sensor && permiso && encendido;
}

/// Puente con el servicio de Android que cuenta pasos y mantiene la
/// notificación. Donde no existe, se comporta como un teléfono sin sensor.
class PasosService {
  static const _canal = MethodChannel('push_warrior/pasos');

  Future<EstadoPasos> estado() async {
    try {
      final m = (await _canal.invokeMapMethod<String, dynamic>('estado'))!;
      return EstadoPasos(
        sensor: m['sensor'] == true,
        permiso: m['permiso'] == true,
        encendido: m['encendido'] == true,
        fecha: m['fecha'] as String,
        pasos: m['pasos'] as int,
        historial: Map<String, int>.from(m['historial'] as Map),
        cuerpo: (m['altura'] as int? ?? 0) > 0
            ? Cuerpo(m['altura'] as int, m['peso'] as double)
            : null,
      );
    } on MissingPluginException {
      return EstadoPasos(fecha: DateTime.now().toIso8601String().substring(0, 10));
    }
  }

  Future<bool> pedirPermiso() async =>
      await _canal.invokeMethod<bool>('permiso') ?? false;

  Future<bool> iniciar() async =>
      await _canal.invokeMethod<bool>('iniciar') ?? false;

  Future<void> detener() => _canal.invokeMethod('detener');

  /// Queda en el teléfono: la notificación también lo usa.
  Future<void> guardarCuerpo(Cuerpo c) => _canal
      .invokeMethod('cuerpo', {'altura': c.alturaCm, 'peso': c.pesoKg});

  Future<void> abrirAjustes() => _canal.invokeMethod('ajustes');

  /// Rival que se muestra en la notificación permanente.
  Future<void> mostrarRival(String nombre, int meta, String fecha) async {
    try {
      await _canal.invokeMethod(
          'rival', {'nombre': nombre, 'meta': meta, 'fecha': fecha});
    } on MissingPluginException {
      // Sin contador no hay notificación que actualizar.
    }
  }
}
