import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

import '../utils/racha_pasos.dart';

/// Guarda en el teléfono el objetivo diario, junto a los pasos.
class ObjetivoService {
  ObjetivoService(this.uid);
  final String uid;

  String get _clave => 'objetivos_pasos_$uid';

  Future<Objetivos> leer() async {
    final prefs = await SharedPreferences.getInstance();
    try {
      final texto = prefs.getString(_clave);
      return texto == null
          ? const Objetivos()
          : Objetivos(Map<String, int>.from(jsonDecode(texto) as Map));
    } catch (_) {
      return const Objetivos(); // dato ilegible: se vuelve a elegir
    }
  }

  Future<void> guardar(Objetivos o) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_clave, jsonEncode(o.cambios));
  }
}
