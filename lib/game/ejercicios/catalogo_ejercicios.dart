import 'ejercicio.dart';
import 'push_up.dart';
import 'sentadilla.dart';

/// Información estática (sin estado) de un ejercicio.
class EjercicioInfo {
  final String id;
  final String nombre;
  final String descripcion;
  final String gifAssetUrl;

  const EjercicioInfo({
    required this.id,
    required this.nombre,
    required this.descripcion,
    required this.gifAssetUrl,
  });
}

/// Catálogo único de ejercicios reconocidos por el juego.
/// Para añadir un ejercicio nuevo: registrar su info y su factory aquí.
class CatalogoEjercicios {
  static const List<EjercicioInfo> _info = [
    EjercicioInfo(
      id: 'push_up',
      nombre: 'Flexión de pecho',
      descripcion: 'Flexiones tradicionales con manos al ancho de hombros.',
      gifAssetUrl:
          'https://raw.githubusercontent.com/GK-Leyton/push_warrior_assets/main/ejercicios/push_up.gif',
    ),
    EjercicioInfo(
      id: 'sentadilla',
      nombre: 'Sentadilla',
      descripcion: 'Sentadilla con pies al ancho de hombros, espalda recta.',
      gifAssetUrl:
          'https://raw.githubusercontent.com/GK-Leyton/push_warrior_assets/main/ejercicios/sentadilla.gif',
    ),
  ];

  static List<EjercicioInfo> get info => _info;

  static List<String> get ids => _info.map((e) => e.id).toList();

  static EjercicioInfo? infoPorId(String id) {
    for (final i in _info) {
      if (i.id == id) return i;
    }
    return null;
  }

  /// Crea una instancia con estado para usar durante una partida.
  static Ejercicio? crearPorId(String id) {
    switch (id) {
      case 'push_up':
        return PushUp();
      case 'sentadilla':
        return Sentadilla();
    }
    return null;
  }
}
