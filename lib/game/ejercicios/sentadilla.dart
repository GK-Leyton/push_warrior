import 'package:google_mlkit_pose_detection/google_mlkit_pose_detection.dart';

import 'ejercicio.dart';
import 'pose_utils.dart';

/// Detección de sentadilla de CUERPO COMPLETO: combina la flexión de la rodilla
/// (cadera-rodilla-tobillo) con la flexión de la cadera (hombro-cadera-rodilla),
/// que en una sentadilla real bajan juntas. Además exige que el torso esté
/// erguido (cuerpo de pie), lo que la distingue de una flexión en plancha y
/// evita contar movimientos que no son una sentadilla.
class Sentadilla implements Ejercicio {
  @override
  String get id => 'sentadilla';

  @override
  String get nombre => 'Sentadilla';

  @override
  String get descripcion =>
      'Sentadilla con pies al ancho de hombros, espalda recta.';

  @override
  String get gifAssetUrl =>
      'https://raw.githubusercontent.com/GK-Leyton/push_warrior_assets/main/ejercicios/sentadilla.gif';

  // Ángulo de rodilla: extendida → flexión profunda. Profundidad 1.0 = fondo.
  static const double _rodillaArriba = 160;
  static const double _rodillaAbajo = 110;
  // Ángulo de cadera (hombro-cadera-rodilla): de pie ≈170°, sentadilla ≈90°.
  static const double _caderaArriba = 165;
  static const double _caderaAbajo = 95;

  final _suavizador = SuavizadorExponencial(alpha: 0.5);
  final _maquina = MaquinaRepeticion(
    antiRebote: const Duration(milliseconds: 450),
  );

  double _progreso = 0;

  @override
  double get progreso => _progreso;

  @override
  List<PoseLandmarkType> get articulacionesClave => const [
        PoseLandmarkType.leftHip,
        PoseLandmarkType.rightHip,
        PoseLandmarkType.leftKnee,
        PoseLandmarkType.rightKnee,
        PoseLandmarkType.leftAnkle,
        PoseLandmarkType.rightAnkle,
      ];

  @override
  ResultadoRep procesarPose(Pose pose) {
    final angRodilla = PoseUtils.anguloBilateral(
      pose,
      aIzq: PoseLandmarkType.leftHip,
      bIzq: PoseLandmarkType.leftKnee,
      cIzq: PoseLandmarkType.leftAnkle,
      aDer: PoseLandmarkType.rightHip,
      bDer: PoseLandmarkType.rightKnee,
      cDer: PoseLandmarkType.rightAnkle,
    );
    final angCadera = PoseUtils.anguloBilateral(
      pose,
      aIzq: PoseLandmarkType.leftShoulder,
      bIzq: PoseLandmarkType.leftHip,
      cIzq: PoseLandmarkType.leftKnee,
      aDer: PoseLandmarkType.rightShoulder,
      bDer: PoseLandmarkType.rightHip,
      cDer: PoseLandmarkType.rightKnee,
    );

    // Profundidad combinada: promedio de las articulaciones visibles. Una
    // sentadilla real flexiona rodilla Y cadera; doblar solo una no basta.
    final profs = <double>[];
    if (angRodilla != null) {
      profs.add((_rodillaArriba - angRodilla) / (_rodillaArriba - _rodillaAbajo));
    }
    if (angCadera != null) {
      profs.add((_caderaArriba - angCadera) / (_caderaArriba - _caderaAbajo));
    }
    if (profs.isEmpty) return ResultadoRep.ninguno;
    final profCruda = profs.reduce((a, b) => a + b) / profs.length;

    final profSuav = _suavizador.agregar(profCruda);
    _progreso = _maquina.progresoDe(profCruda);

    // Gate de cuerpo completo, exigido en el pico del movimiento:
    // 1. El cuerpo debe estar erguido (de pie); horizontal (plancha) no cuenta.
    // 2. AMBAS articulaciones (rodilla y cadera) deben ser visibles: con una
    //    sola, doblar esa única articulación a tope fabricaría una rep falsa
    //    (la defensa "doblar solo una no basta" solo opera si se ven las dos).
    final erguido = PoseUtils.cuerpoErguido(pose) ?? true;
    final ambasVisibles = angRodilla != null && angCadera != null;
    return _maquina.procesar(profSuav, profCruda,
        posturaValida: erguido && ambasVisibles);
  }

  @override
  void reset() {
    _progreso = 0;
    _maquina.reset();
    _suavizador.reset();
  }
}
