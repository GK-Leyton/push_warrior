import 'package:flutter/services.dart';

/// Wrapper para invocar pickers (imagen / archivo) de forma segura.
///
/// Resuelve dos problemas:
/// 1. **Re-entrada**: si el usuario tapea dos veces rápido el botón, el segundo
///    `pickImage` falla con `PlatformException(already_active)`. El flag estático
///    impide que la segunda llamada llegue siquiera al plugin.
/// 2. **Carrera del SO**: aunque el flag esté libre, el SO puede aún tener una
///    galería abriéndose; el catch absorbe ese caso silenciosamente.
class SafePicker {
  static bool _busy = false;

  static Future<T?> run<T>(Future<T?> Function() accion) async {
    if (_busy) return null;
    _busy = true;
    try {
      return await accion();
    } on PlatformException catch (e) {
      if (e.code == 'already_active') return null;
      rethrow;
    } finally {
      _busy = false;
    }
  }
}
