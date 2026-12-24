import 'package:flutter/services.dart';

/// Mantiene la pantalla encendida: durante el ejercicio nadie la toca y, si se
/// apaga, la cámara se detiene y las repeticiones dejan de contarse.
class PantallaService {
  static const _canal = MethodChannel('push_warrior/pantalla');

  static Future<void> mantenerEncendida(bool encendida) async {
    try {
      await _canal.invokeMethod('mantenerEncendida', encendida);
    } catch (_) {
      // Sin soporte en la plataforma: no es motivo para tumbar el combate.
    }
  }
}
