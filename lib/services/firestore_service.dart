import 'package:cloud_firestore/cloud_firestore.dart';

import '../models/bioma.dart';
import '../models/dialogo.dart';
import '../models/intento_nivel.dart';
import '../models/logro.dart';
import '../models/monstruo.dart';
import '../models/musica.dart';
import '../models/nivel.dart';
import '../models/usuario.dart';
import '../utils/firestore_collections.dart';

class FirestoreService {
  final FirebaseFirestore _db = FirebaseFirestore.instance;

  // ------------------- Usuarios -------------------

  Future<void> crearUsuario(Usuario usuario) =>
      _db.collection(FirestoreCollections.usuarios).doc(usuario.uid).set(usuario.toMap());

  Future<Usuario?> obtenerUsuario(String uid) async {
    final doc = await _db.collection(FirestoreCollections.usuarios).doc(uid).get();
    if (doc.exists) return Usuario.fromMap(doc.id, doc.data()!);
    return null;
  }

  Future<void> actualizarUsuario(Usuario usuario) =>
      _db.collection(FirestoreCollections.usuarios).doc(usuario.uid).update(usuario.toMap());

  /// Actualiza SOLO los campos indicados del perfil (máscara). Úsalo para
  /// cambios cosméticos/de perfil (avatar, nombre): así no se tocan los campos
  /// económicos (monedas/xp/stats), que las reglas reservan al servidor.
  Future<void> actualizarCamposUsuario(String uid, Map<String, dynamic> campos) =>
      _db.collection(FirestoreCollections.usuarios).doc(uid).update(campos);

  // ------------------- Niveles -------------------

  Future<void> crearNivel(Nivel nivel) async {
    await _db
        .collection(FirestoreCollections.niveles)
        .doc(nivel.id)
        .set(nivel.toMap());
  }

  Stream<List<Nivel>> escucharNiveles() {
    return _db
        .collection(FirestoreCollections.niveles)
        .orderBy('orden')
        .snapshots()
        .map((snapshot) => snapshot.docs
            .map((doc) => Nivel.fromMap(doc.id, doc.data()))
            .toList());
  }

  Stream<List<Nivel>> obtenerNiveles() => escucharNiveles();

  Future<Nivel?> obtenerNivel(String id) async {
    final doc = await _db.collection(FirestoreCollections.niveles).doc(id).get();
    if (!doc.exists) return null;
    return Nivel.fromMap(doc.id, doc.data()!);
  }

  Future<void> eliminarNivel(String id) async {
    await _db.collection(FirestoreCollections.niveles).doc(id).delete();
  }

  Future<void> actualizarNivel(Nivel nivel) async {
    await _db
        .collection(FirestoreCollections.niveles)
        .doc(nivel.id)
        .set(nivel.toMap()); // set en lugar de update para no dejar campos huérfanos del schema viejo
  }

  // ------------------- Diálogos -------------------

  Future<void> crearDialogo(Dialogo dialogo) =>
      _db.collection(FirestoreCollections.dialogos).doc(dialogo.id).set(dialogo.toMap());

  Future<List<Dialogo>> obtenerDialogosPorNivel(String nivelId) async {
    final snapshot = await _db
        .collection(FirestoreCollections.dialogos)
        .where('nivel_id', isEqualTo: nivelId)
        .orderBy('orden')
        .get();
    return snapshot.docs
        .map((doc) => Dialogo.fromMap(doc.id, doc.data()))
        .toList();
  }

  // ------------------- Monstruos -------------------

  Future<void> crearMonstruo(Monstruo monstruo) async {
    await _db
        .collection(FirestoreCollections.monstruos)
        .doc(monstruo.id)
        .set(monstruo.toMap());
  }

  Future<List<Monstruo>> obtenerMonstruos() async {
    final snapshot = await _db.collection(FirestoreCollections.monstruos).get();
    return snapshot.docs
        .map((doc) => Monstruo.fromMap(doc.id, doc.data()))
        .toList();
  }

  Future<Monstruo?> obtenerMonstruo(String id) async {
    final doc = await _db.collection(FirestoreCollections.monstruos).doc(id).get();
    if (!doc.exists) return null;
    return Monstruo.fromMap(doc.id, doc.data()!);
  }

  Future<void> actualizarMonstruo(Monstruo monstruo) async {
    await _db
        .collection(FirestoreCollections.monstruos)
        .doc(monstruo.id)
        .set(monstruo.toMap());
  }

  Future<void> eliminarMonstruo(String id) async {
    await _db.collection(FirestoreCollections.monstruos).doc(id).delete();
  }

  // ------------------- Biomas -------------------

  Future<void> crearBioma(Bioma bioma) async {
    await _db
        .collection(FirestoreCollections.biomas)
        .doc(bioma.id)
        .set(bioma.toMap());
  }

  Future<List<Bioma>> obtenerBiomas() async {
    final snapshot = await _db
        .collection(FirestoreCollections.biomas)
        .orderBy('orden')
        .get();
    return snapshot.docs
        .map<Bioma>((doc) => Bioma.fromMap(doc.id, doc.data()))
        .toList();
  }

  Future<Bioma?> obtenerBioma(String id) async {
    final doc = await _db.collection(FirestoreCollections.biomas).doc(id).get();
    if (!doc.exists) return null;
    return Bioma.fromMap(doc.id, doc.data()!);
  }

  Future<void> actualizarBioma(Bioma bioma) async {
    await _db
        .collection(FirestoreCollections.biomas)
        .doc(bioma.id)
        .set(bioma.toMap());
  }

  Future<void> eliminarBioma(String id) async {
    await _db.collection(FirestoreCollections.biomas).doc(id).delete();
  }

  // ------------------- Música -------------------

  Future<void> crearMusica(Musica musica) async {
    await _db
        .collection(FirestoreCollections.musicas)
        .doc(musica.id)
        .set(musica.toMap());
  }

  Future<List<Musica>> obtenerMusicas() async {
    final snapshot = await _db.collection(FirestoreCollections.musicas).get();
    return snapshot.docs
        .map((doc) => Musica.fromMap(doc.id, doc.data()))
        .toList();
  }

  Future<Musica?> obtenerMusica(String id) async {
    final doc = await _db.collection(FirestoreCollections.musicas).doc(id).get();
    if (!doc.exists) return null;
    return Musica.fromMap(doc.id, doc.data()!);
  }

  Future<void> actualizarMusica(Musica musica) async {
    await _db
        .collection(FirestoreCollections.musicas)
        .doc(musica.id)
        .update(musica.toMap());
  }

  Future<void> eliminarMusica(String id) async {
    await _db.collection(FirestoreCollections.musicas).doc(id).delete();
  }

  // ------------------- Datos compuestos para crear nivel -------------------

  /// Trae biomas + monstruos + músicas que el admin necesita para armar
  /// un nivel. Los ejercicios viven en el catálogo en código, no aquí.
  Future<Map<String, dynamic>> obtenerDatosParaCrearNivel() async {
    final biomas = await obtenerBiomas();
    final monstruos = await obtenerMonstruos();
    final musicas = await obtenerMusicas();

    return {
      'biomas': biomas,
      'monstruos': monstruos,
      'musicas': musicas,
    };
  }

  // ------------------- Intentos de nivel (subcolección) -------------------

  Future<void> registrarIntentoNivel(String uid, IntentoNivel intento) async {
    await _db
        .collection(FirestoreCollections.usuarios)
        .doc(uid)
        .collection(FirestoreCollections.intentosNivel)
        .doc(intento.id)
        .set(intento.toMap());
  }

  /// Guarda el intento y la progresión JUNTOS (o ninguno). Sin conexión,
  /// Firestore deja la escritura en cola y su Future no termina hasta volver la
  /// red: pasado el límite se da por encolada en vez de bloquear la pantalla.
  Future<void> guardarResultado(
    String uid,
    IntentoNivel intento,
    Map<String, dynamic> camposUsuario,
  ) async {
    final usuario = _db.collection(FirestoreCollections.usuarios).doc(uid);
    final lote = _db.batch()
      ..set(
          usuario
              .collection(FirestoreCollections.intentosNivel)
              .doc(intento.id),
          intento.toMap())
      ..update(usuario, camposUsuario);
    await lote
        .commit()
        .timeout(const Duration(seconds: 8), onTimeout: () {});
  }

  Future<List<IntentoNivel>> obtenerIntentosNivel(String uid, {String? nivelId}) async {
    Query<Map<String, dynamic>> query = _db
        .collection(FirestoreCollections.usuarios)
        .doc(uid)
        .collection(FirestoreCollections.intentosNivel);

    if (nivelId != null) {
      query = query.where('nivel_id', isEqualTo: nivelId);
    }

    final snapshot = await query.orderBy('fecha', descending: true).get();
    return snapshot.docs
        .map((doc) => IntentoNivel.fromMap(doc.id, doc.data()))
        .toList();
  }

  // ------------------- Logros -------------------

  Future<void> crearLogro(Logro logro) async {
    await _db
        .collection(FirestoreCollections.logros)
        .doc(logro.id)
        .set(logro.toMap());
  }

  Future<List<Logro>> obtenerLogros() async {
    final snapshot = await _db.collection(FirestoreCollections.logros).get();
    return snapshot.docs
        .map((doc) => Logro.fromMap(doc.id, doc.data()))
        .toList();
  }

  Future<void> otorgarLogro(String uid, LogroObtenido logroObtenido) async {
    await _db
        .collection(FirestoreCollections.usuarios)
        .doc(uid)
        .collection(FirestoreCollections.logrosObtenidos)
        .doc(logroObtenido.logroId)
        .set(logroObtenido.toMap());
  }

  Future<List<LogroObtenido>> obtenerLogrosObtenidos(String uid) async {
    final snapshot = await _db
        .collection(FirestoreCollections.usuarios)
        .doc(uid)
        .collection(FirestoreCollections.logrosObtenidos)
        .get();
    return snapshot.docs
        .map((doc) => LogroObtenido.fromMap(doc.id, doc.data()))
        .toList();
  }
}
