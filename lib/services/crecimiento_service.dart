import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../models/usuario.dart';
import 'firestore_service.dart';

/// Lleva la cuenta de enemigos derrotados, que hace crecer al personaje.
///
/// Va aparte del resultado del combate y con copia en el teléfono: si la nube
/// la rechaza o no hay red, ni se pierde la cuenta ni se afecta el progreso.
class CrecimientoService {
  late final _firestore = FirestoreService();

  static const _campo = 'enemigos_derrotados';
  static String _clave(String uid) => 'derrotados_$uid';

  /// Deja [Usuario.enemigosDerrotados] al día. A quien jugaba antes de que
  /// existiera la cuenta se le suman los enemigos de los niveles que ya ganó.
  Future<void> cargar(Usuario usuario) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final local = prefs.getInt(_clave(usuario.uid));
      final nube = usuario.enemigosDerrotados;
      final base = nube ?? local ?? await _historicos(usuario);
      final total = local != null && local > base ? local : base;
      usuario.enemigosDerrotados = total;
      await prefs.setInt(_clave(usuario.uid), total);
      if (nube != total) _guardar(usuario.uid, total);
    } catch (e) {
      debugPrint('No se pudo leer el crecimiento: $e');
    }
  }

  Future<int> _historicos(Usuario usuario) async {
    final intentos = await _firestore.obtenerIntentosNivel(usuario.uid);
    final niveles = await _firestore.escucharNiveles().first;
    // Sin conexión llegan listas vacías: mejor contar otro día que dejar en
    // cero a quien ya había jugado.
    if (niveles.isEmpty || (intentos.isEmpty && usuario.experiencia > 0)) {
      throw StateError('historial no disponible');
    }
    final enemigos = {for (final n in niveles) n.id: n.encuentros.length};
    return intentos
        .where((i) => i.victoria)
        .fold<int>(0, (s, i) => s + (enemigos[i.nivelId] ?? 1));
  }

  Future<void> sumar(Usuario usuario, int cuantos) async {
    if (cuantos <= 0) return;
    if (usuario.enemigosDerrotados == null) await cargar(usuario);
    final previos = usuario.enemigosDerrotados;
    if (previos == null) return; // se contará con el historial al reconectar
    final total = previos + cuantos;
    usuario.enemigosDerrotados = total;
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setInt(_clave(usuario.uid), total);
    } catch (e) {
      debugPrint('No se pudo guardar el crecimiento: $e');
    }
    _guardar(usuario.uid, FieldValue.increment(cuantos));
  }

  // Sin esperar: sin conexión, Firestore no termina hasta que vuelve la red.
  void _guardar(String uid, Object valor) {
    _firestore
        .actualizarCamposUsuario(uid, {_campo: valor})
        .catchError((Object e) => debugPrint('Crecimiento sin subir: $e'));
  }
}
