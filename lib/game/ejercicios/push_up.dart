import 'package:google_mlkit_pose_detection/google_mlkit_pose_detection.dart';

import 'ejercicio.dart';
import 'pose_utils.dart';

/// Detección de flexión de pecho por ángulo del codo (hombro-codo-muñeca),
/// usando ambos brazos, suavizado y máquina de repetición con calidad.
///
/// Si ML Kit no ve las muñecas (frecuente con las manos bajo el cuerpo), cae a
/// una métrica normalizada por el torso: cuánto baja el hombro respecto al codo
/// en proporción al largo hombro-cadera (invariante a la distancia de la cámara).
class PushUp implements Ejercicio {
  @override
  String get id => 'push_up';

  @override
  String get nombre => 'Flexión de pecho';

  @override
  String get descripcion =>
      'Flexiones tradicionales con manos al ancho de hombros.';

  @override
  String get gifAssetUrl =>
      'https://raw.githubusercontent.com/GK-Leyton/push_warrior_assets/main/ejercicios/push_up.gif';

  // Ángulo de codo: arriba (extendido) → abajo (fondo). Profundidad 1.0 = fondo.
  static const double _anguloArriba = 150;
  static const double _anguloAbajo = 95;

  // Fallback normalizado (caída del hombro / largo de torso).
  static const double _ratioArriba = -0.20;
  static const double _ratioAbajo = 0.10;

  // Gate de cuerpo completo: una flexión real se hace en PLANCHA (cuerpo
  // horizontal) con la cadera casi recta (no sentado ni en cuclillas).
  static const double _planchaCaderaMin = 135;

  final _suavizadorAngulo = SuavizadorExponencial(alpha: 0.5);
  final _suavizadorRatio = SuavizadorExponencial(alpha: 0.5);
  final _maquina = MaquinaRepeticion(
    antiRebote: const Duration(milliseconds: 350),
  );

  double _progreso = 0;
  String? _fuenteAnterior; // 'angulo' | 'ratio': fuente usada el frame anterior

  @override
  double get progreso => _progreso;

  @override
  List<PoseLandmarkType> get articulacionesClave => const [
        PoseLandmarkType.leftShoulder,
        PoseLandmarkType.rightShoulder,
        PoseLandmarkType.leftElbow,
        PoseLandmarkType.rightElbow,
        PoseLandmarkType.leftWrist,
        PoseLandmarkType.rightWrist,
      ];

  @override
  ResultadoRep procesarPose(Pose pose) {
    final angulo = PoseUtils.anguloBilateral(
      pose,
      aIzq: PoseLandmarkType.leftShoulder,
      bIzq: PoseLandmarkType.leftElbow,
      cIzq: PoseLandmarkType.leftWrist,
      aDer: PoseLandmarkType.rightShoulder,
      bDer: PoseLandmarkType.rightElbow,
      cDer: PoseLandmarkType.rightWrist,
    );

    double profCruda, profSuav;
    final String fuente;
    if (angulo != null) {
      fuente = 'angulo';
      final aSuav = _suavizadorAngulo.agregar(angulo);
      // Sin clamp superior: ángulos por debajo de _anguloAbajo dan profundidad >1.
      profSuav = (_anguloArriba - aSuav) / (_anguloArriba - _anguloAbajo);
      profCruda = (_anguloArriba - angulo) / (_anguloArriba - _anguloAbajo);
    } else {
      final ratio = _ratioCaidaHombro(pose);
      if (ratio == null) return ResultadoRep.ninguno;
      fuente = 'ratio';
      final rSuav = _suavizadorRatio.agregar(ratio);
      profSuav = (rSuav - _ratioArriba) / (_ratioAbajo - _ratioArriba);
      profCruda = (ratio - _ratioArriba) / (_ratioAbajo - _ratioArriba);
    }

    _progreso = _maquina.progresoDe(profCruda);

    // Al cambiar de fuente (ángulo↔ratio miden cosas distintas), este frame no
    // decide: el suavizador destino ya quedó sembrado arriba y el siguiente frame
    // ya será continuo. Evita falsos fallidos/perfectas por el salto de escala.
    if (_fuenteAnterior != null && _fuenteAnterior != fuente) {
      _fuenteAnterior = fuente;
      return ResultadoRep.ninguno;
    }
    _fuenteAnterior = fuente;
    return _maquina.procesar(profSuav, profCruda, posturaValida: _esPlancha(pose));
  }

  /// Gate de cuerpo completo: una flexión real se hace en PLANCHA, es decir el
  /// cuerpo HORIZONTAL (no de pie ni sentado) y con la cadera casi recta (no en
  /// cuclillas moviendo solo los brazos). No se exige rodilla recta para no
  /// robarle reps a quien hace flexiones de rodillas.
  ///
  /// Falla CERRADO ante el caso "moviendo los brazos sin estar en plancha":
  /// - Si ve el cuerpo claramente vertical (de pie) → rechaza.
  /// - Si no ve las piernas, recurre al TORSO: torso vertical (sentado/de pie,
  ///   p. ej. en un escritorio) → rechaza. Solo si el torso se ve horizontal
  ///   —o no hay ni piernas ni torso visibles— se acepta como posible plancha.
  /// - Y la cadera, si es medible, no debe estar muy doblada (≥135°).
  bool _esPlancha(Pose pose) {
    final erguido = PoseUtils.cuerpoErguido(pose);
    if (erguido == true) return false; // de pie / vertical confirmado
    if (erguido == null && PoseUtils.torsoVertical(pose) == true) {
      return false; // sin piernas, pero el torso está vertical → sentado/de pie
    }
    final cadera = PoseUtils.anguloBilateral(
      pose,
      aIzq: PoseLandmarkType.leftShoulder,
      bIzq: PoseLandmarkType.leftHip,
      cIzq: PoseLandmarkType.leftKnee,
      aDer: PoseLandmarkType.rightShoulder,
      bDer: PoseLandmarkType.rightHip,
      cDer: PoseLandmarkType.rightKnee,
    );
    return cadera == null || cadera >= _planchaCaderaMin;
  }

  double? _ratioCaidaHombro(Pose pose) {
    double? lado(
      PoseLandmarkType hombro,
      PoseLandmarkType codo,
      PoseLandmarkType cadera,
    ) {
      final lh = pose.landmarks[hombro];
      final lc = pose.landmarks[codo];
      if (lh == null || lc == null) return null;
      if (lh.likelihood < PoseUtils.minLikelihood ||
          lc.likelihood < PoseUtils.minLikelihood) {
        return null;
      }
      final torso = PoseUtils.distancia(pose, hombro, cadera);
      if (torso == null || torso == 0) return null;
      return (lh.y - lc.y) / torso;
    }

    final izq = lado(PoseLandmarkType.leftShoulder, PoseLandmarkType.leftElbow,
        PoseLandmarkType.leftHip);
    final der = lado(PoseLandmarkType.rightShoulder,
        PoseLandmarkType.rightElbow, PoseLandmarkType.rightHip);
    if (izq != null && der != null) return (izq + der) / 2;
    return izq ?? der;
  }

  @override
  void reset() {
    _progreso = 0;
    _fuenteAnterior = null;
    _maquina.reset();
    _suavizadorAngulo.reset();
    _suavizadorRatio.reset();
  }
}
