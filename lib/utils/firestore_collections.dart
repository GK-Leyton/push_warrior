/// Nombres de las colecciones top-level y subcolecciones en Firestore.
/// Mantener este archivo como única fuente de verdad para evitar typos.
class FirestoreCollections {
  // Top-level
  static const String usuarios = 'usuarios';
  static const String niveles = 'niveles';
  static const String dialogos = 'dialogos';
  static const String biomas = 'biomas';
  static const String monstruos = 'monstruos';
  static const String musicas = 'musicas';
  static const String logros = 'logros';

  // Subcolecciones de usuarios/{uid}
  static const String intentosNivel = 'intentos_nivel';
  static const String logrosObtenidos = 'logros_obtenidos';
}
