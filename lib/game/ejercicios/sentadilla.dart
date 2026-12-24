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

  final _maquina = MaquinaRepeticion(
    cicloMinimo: const Duration(milliseconds: 450),
  );
  final _apoyo = VerificadorApoyo();

  double _progreso = 0;
  String? _aviso;

  @override
  String? get avisoEncuadre => _aviso;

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
  ResultadoRep procesarPose(Pose pose, {DateTime? ahora}) {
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

    // Hacen falta AMBAS articulaciones: con una sola, doblarla a tope
    // fabricaría una rep falsa. Un frame incompleto se ignora (la máquina
    // tolera huecos cortos) en vez de mezclar escalas distintas.
    if (angRodilla == null || angCadera == null) {
      _aviso = angRodilla == null
          ? 'No veo tus piernas completas: aleja el celular'
          : 'No veo tu torso: aleja el celular';
      return ResultadoRep.ninguno;
    }
    _aviso = null;

    final profRodilla =
        (_rodillaArriba - angRodilla) / (_rodillaArriba - _rodillaAbajo);
    final profCadera =
        (_caderaArriba - angCadera) / (_caderaArriba - _caderaAbajo);
    final prof = (profRodilla + profCadera) / 2;
    _progreso = _maquina.progresoDe(prof);

    _apoyo.agregar(
      cuerpoY: PoseUtils.centroY(
          pose, PoseLandmarkType.leftHip, PoseLandmarkType.rightHip),
      apoyoY: PoseUtils.centroY(
          pose, PoseLandmarkType.leftAnkle, PoseLandmarkType.rightAnkle),
      escala: PoseUtils.distancia(
              pose, PoseLandmarkType.leftKnee, PoseLandmarkType.leftAnkle) ??
          PoseUtils.distancia(
              pose, PoseLandmarkType.rightKnee, PoseLandmarkType.rightAnkle),
    );

    final resultado = _maquina.procesar(
      prof,
      ahora ?? DateTime.now(),
      posturaValida: PoseUtils.cuerpoErguido(pose) ?? true,
    );
    if (resultado != ResultadoRep.ninguno) {
      final plantados = _apoyo.apoyoFijo;
      _apoyo.reset();
      if (!plantados) return ResultadoRep.ninguno;
    } else if (_maquina.enReposo) {
      _apoyo.reset();
    }
    return resultado;
  }

  @override
  void reset() {
    _progreso = 0;
    _aviso = null;
    _maquina.reset();
    _apoyo.reset();
  }
}
