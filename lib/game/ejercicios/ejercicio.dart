import 'package:google_mlkit_pose_detection/google_mlkit_pose_detection.dart';

/// Calidad de una repetición detectada por la cámara.
/// - [ninguno]: la pose no completó nada esta vez.
/// - [normal]: rep completa pero sin profundidad plena.
/// - [perfecta]: rep completa con profundidad plena y movimiento limpio.
/// - [fallida]: el jugador bajó a medias y volvió a subir sin llegar al fondo.
///
/// `normal` y `perfecta` cuentan como repetición válida (golpean). `fallida`
/// NO es una flexión completa: no cuenta ni golpea, pero el motor la registra
/// (desacierto) y la usan dinámicas como "las desgracias de uno".
enum ResultadoRep { ninguno, normal, perfecta, fallida }

/// Contrato base para los ejercicios reconocidos por la cámara.
///
/// Cada ejercicio implementa su propia lógica de detección sobre los
/// landmarks de pose. Para añadir un ejercicio nuevo:
/// 1. Crear una clase que extienda [Ejercicio].
/// 2. Registrarla en [CatalogoEjercicios].
abstract class Ejercicio {
  String get id;          // identificador estable (ej: 'push_up')
  String get nombre;      // visible al usuario
  String get descripcion;
  String get gifAssetUrl; // GIF de demostración (raw.githubusercontent...)

  /// Procesa una pose y devuelve la calidad de la repetición que se acaba de
  /// completar (o [ResultadoRep.ninguno] si no hubo evento en esta pose).
  ///
  /// [ahora] es el instante en que se CAPTURÓ el frame (no cuando ML Kit
  /// terminó), para medir bien los tiempos aunque el análisis vaya lento.
  ResultadoRep procesarPose(Pose pose, {DateTime? ahora});

  /// Qué le falta ver a la cámara para poder contar (p. ej. "No veo tus pies"),
  /// o null si el encuadre sirve. Lo que no se ve no se puede contar.
  String? get avisoEncuadre;

  /// Avance del movimiento actual, 0.0 (posición alta) a 1.0 (fondo de la
  /// repetición). Sirve para dar feedback visual en vivo al jugador.
  double get progreso;

  /// Articulaciones CLAVE de este ejercicio (las que más miran los detectores).
  /// El overlay de esqueleto las resalta para que el jugador sepa dónde fijarse
  /// (p. ej. codos/hombros en flexión, rodillas/cadera en sentadilla).
  List<PoseLandmarkType> get articulacionesClave;

  /// Resetea el estado interno (al cambiar de ejercicio o reiniciar nivel).
  void reset();
}
