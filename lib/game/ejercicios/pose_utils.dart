import 'dart:math';

import 'package:google_mlkit_pose_detection/google_mlkit_pose_detection.dart';

import 'ejercicio.dart';

/// Utilidades compartidas por los detectores de ejercicios.
///
/// Principios de la detección "justa" (ni robar ni regalar reps):
/// 1. Ángulos articulares en vez de píxeles: invariantes a la distancia
///    y a la resolución de la cámara.
/// 2. Usar ambos lados del cuerpo y QUEDARSE con lo que ML Kit ve bien:
///    si la confianza de un lado es claramente mayor, se usa ese; si son
///    parecidas, se promedian ponderando por confianza. Así un lado ocluido
///    (típico en vista de perfil) no corrompe el ángulo.
/// 3. Suavizado exponencial para que un frame ruidoso no cambie de estado.
/// 4. Cierre de repetición por INVERSIÓN del movimiento (no por volver a la
///    extensión total): cuenta en cuanto el usuario revierte claramente desde
///    el fondo, sirviendo tanto a quien bloquea arriba como a quien entrena en
///    tensión continua o muy rápido.
class PoseUtils {
  PoseUtils._();

  /// Confianza mínima para aceptar un landmark.
  static const double minLikelihood = 0.6;

  /// Brecha de confianza entre lados a partir de la cual se ignora el lado peor
  /// (en vez de promediar) — evita que un lado ocluido arrastre el ángulo.
  static const double _brechaConfianza = 0.2;

  /// Cuánto más alto que ancho debe verse el cuerpo para considerarlo "de pie"
  /// (en múltiplos del ancho de hombros). Distingue una persona erguida de una
  /// plancha vista de frente (escorzada), donde el eje del cuerpo apunta a la
  /// cámara y se proyecta corto. Ajustable con playtesting.
  static const double _factorErguido = 1.3;

  /// Ángulo (grados, 0-180) en la articulación [b] formado por a-b-c, junto a la
  /// confianza del lado (mínimo likelihood de los 3 landmarks). null si falta
  /// algún landmark, no es confiable, o la geometría es degenerada.
  static (double angulo, double confianza)? _anguloConf(
    Pose pose,
    PoseLandmarkType a,
    PoseLandmarkType b,
    PoseLandmarkType c,
  ) {
    final la = pose.landmarks[a];
    final lb = pose.landmarks[b];
    final lc = pose.landmarks[c];
    if (la == null || lb == null || lc == null) return null;
    final conf = [la.likelihood, lb.likelihood, lc.likelihood].reduce(min);
    if (conf < minLikelihood) return null;

    final abx = la.x - lb.x;
    final aby = la.y - lb.y;
    final cbx = lc.x - lb.x;
    final cby = lc.y - lb.y;
    final magAB = sqrt(abx * abx + aby * aby);
    final magCB = sqrt(cbx * cbx + cby * cby);
    if (magAB == 0 || magCB == 0) return null;

    final cos = ((abx * cbx + aby * cby) / (magAB * magCB)).clamp(-1.0, 1.0);
    return (acos(cos) * 180 / pi, conf);
  }

  /// Ángulo (en grados, 0-180) en la articulación [b] formado por a-b-c.
  /// Devuelve null si algún landmark falta o no es confiable.
  static double? angulo(
    Pose pose,
    PoseLandmarkType a,
    PoseLandmarkType b,
    PoseLandmarkType c,
  ) =>
      _anguloConf(pose, a, b, c)?.$1;

  /// Ángulo de ambos lados combinado, PONDERADO por confianza. Si un lado es
  /// mucho más confiable que el otro (brecha ≥ [_brechaConfianza]) usa solo ese;
  /// si son parecidos, promedia ponderando. Si solo uno es confiable, usa ese.
  static double? anguloBilateral(
    Pose pose, {
    required PoseLandmarkType aIzq,
    required PoseLandmarkType bIzq,
    required PoseLandmarkType cIzq,
    required PoseLandmarkType aDer,
    required PoseLandmarkType bDer,
    required PoseLandmarkType cDer,
  }) {
    final i = _anguloConf(pose, aIzq, bIzq, cIzq);
    final d = _anguloConf(pose, aDer, bDer, cDer);
    if (i != null && d != null) {
      final (ai, wi) = i;
      final (ad, wd) = d;
      if ((wi - wd).abs() >= _brechaConfianza) return wi > wd ? ai : ad;
      return (ai * wi + ad * wd) / (wi + wd);
    }
    return i?.$1 ?? d?.$1;
  }

  /// Distancia entre dos landmarks confiables, o null.
  static double? distancia(Pose pose, PoseLandmarkType a, PoseLandmarkType b) {
    final la = pose.landmarks[a];
    final lb = pose.landmarks[b];
    if (la == null || lb == null) return null;
    if (la.likelihood < minLikelihood || lb.likelihood < minLikelihood) {
      return null;
    }
    final dx = la.x - lb.x;
    final dy = la.y - lb.y;
    return sqrt(dx * dx + dy * dy);
  }

  /// X media de un par de landmarks (los confiables); null si ninguno lo es.
  static double? centroX(Pose pose, PoseLandmarkType izq, PoseLandmarkType der) =>
      _media(pose, izq, der, (l) => l.x);

  /// Y media de un par de landmarks (los confiables); null si ninguno lo es.
  static double? centroY(Pose pose, PoseLandmarkType izq, PoseLandmarkType der) =>
      _media(pose, izq, der, (l) => l.y);

  static double? _media(Pose pose, PoseLandmarkType izq, PoseLandmarkType der,
      double Function(PoseLandmark) sel) {
    final li = pose.landmarks[izq];
    final ld = pose.landmarks[der];
    final vals = <double>[];
    if (li != null && li.likelihood >= minLikelihood) vals.add(sel(li));
    if (ld != null && ld.likelihood >= minLikelihood) vals.add(sel(ld));
    if (vals.isEmpty) return null;
    return vals.reduce((a, b) => a + b) / vals.length;
  }

  /// Ancho corporal de referencia (separación de hombros; si no, de caderas).
  /// Sirve de escala invariante a la distancia de la cámara.
  static double? _anchoCorporal(Pose pose) {
    final hombros = distancia(
        pose, PoseLandmarkType.leftShoulder, PoseLandmarkType.rightShoulder);
    if (hombros != null && hombros > 0) return hombros;
    final caderas =
        distancia(pose, PoseLandmarkType.leftHip, PoseLandmarkType.rightHip);
    if (caderas != null && caderas > 0) return caderas;
    return null;
  }

  /// ¿El segmento del cuerpo entre [topo] y la primera [bases] visible se ve
  /// VERTICAL (de pie) y no horizontal/escorzado (plancha)?
  ///
  /// No basta comparar el desnivel vertical contra el horizontal: una plancha
  /// vista de FRENTE (cámara frontal, el caso por defecto) se proyecta escorzada
  /// —hombros y tobillos casi en el mismo punto— y el pequeño residuo vertical
  /// superaría al horizontal, marcándola erróneamente como "de pie". Por eso
  /// además se exige que la altura del cuerpo sea un múltiplo grande del ancho
  /// de hombros: una persona de pie mide varias anchuras de hombro; una plancha
  /// escorzada se proyecta corta. Devuelve null si faltan datos (gate tolerante).
  static bool? _ejeVertical(
    Pose pose,
    PoseLandmarkType topoIzq,
    PoseLandmarkType topoDer,
    List<(PoseLandmarkType, PoseLandmarkType)> bases,
  ) {
    final tx = centroX(pose, topoIzq, topoDer);
    final ty = centroY(pose, topoIzq, topoDer);
    if (tx == null || ty == null) return null;
    double? bx, by;
    for (final (i, d) in bases) {
      bx = centroX(pose, i, d);
      by = centroY(pose, i, d);
      if (bx != null && by != null) break;
    }
    if (bx == null || by == null) return null;

    final dy = (ty - by).abs();
    final dx = (tx - bx).abs();
    if (dy <= dx) return false; // el cuerpo se extiende más a lo ancho: horizontal
    final ancho = _anchoCorporal(pose);
    if (ancho != null && dy < _factorErguido * ancho) {
      return false; // demasiado corto en vertical para ser una persona de pie
    }
    return true;
  }

  /// ¿El cuerpo completo (hombros↔tobillos, o rodillas si no ve tobillos) está
  /// erguido (de pie / sentadilla) en vez de horizontal (plancha)? Tolerante:
  /// null si faltan datos. Robusto al escorzo de la cámara frontal.
  static bool? cuerpoErguido(Pose pose) => _ejeVertical(
        pose,
        PoseLandmarkType.leftShoulder,
        PoseLandmarkType.rightShoulder,
        const [
          (PoseLandmarkType.leftAnkle, PoseLandmarkType.rightAnkle),
          (PoseLandmarkType.leftKnee, PoseLandmarkType.rightKnee),
        ],
      );

  /// ¿El TORSO (hombros↔caderas) está vertical (de pie o sentado) en vez de
  /// horizontal (plancha)? Respaldo para el gate de flexión cuando no se ven las
  /// piernas: distingue a alguien sentado/de pie (torso vertical) de una plancha
  /// (torso horizontal). null si no ve hombros o caderas.
  static bool? torsoVertical(Pose pose) => _ejeVertical(
        pose,
        PoseLandmarkType.leftShoulder,
        PoseLandmarkType.rightShoulder,
        const [(PoseLandmarkType.leftHip, PoseLandmarkType.rightHip)],
      );
}

/// Suavizado exponencial simple: amortigua el ruido de ML Kit frame a frame
/// sin introducir tanto retraso como una media móvil larga.
class SuavizadorExponencial {
  final double alpha; // 0-1: más alto = más reactivo, menos suave
  double? _valor;

  SuavizadorExponencial({this.alpha = 0.5});

  double agregar(double muestra) {
    final actual = _valor;
    _valor = actual == null ? muestra : alpha * muestra + (1 - alpha) * actual;
    return _valor!;
  }

  double? get valor => _valor;

  void reset() => _valor = null;
}

/// Máquina de estados de una repetición sobre una "profundidad" normalizada
/// (0 = arriba, 1 = fondo mínimo válido, >1 = más profundo). Detecta la CALIDAD
/// de cada rep y aplica anti-rebote. La comparten todos los ejercicios: cada uno
/// solo traduce sus landmarks a una profundidad y a un gate de postura.
///
/// El ciclo se cierra por INVERSIÓN del movimiento, con histéresis [reversa]:
/// mientras baja, sigue el pico; cuando la profundidad suavizada retrocede
/// [reversa] desde ese pico (o vuelve del todo a la extensión), la rep termina.
/// Esto NO exige re-extender por completo entre reps, así no roba a quien
/// entrena en tensión continua, ni pierde reps rápidas (basta haber cruzado el
/// fondo, medido con la profundidad CRUDA sin el lag del suavizado).
///
/// - Cuenta una rep si cruzó el fondo (crudo ≥ 1) antes de invertir.
///   [ResultadoRep.perfecta] si el pico crudo alcanzó [umbralPerfecta], si no
///   [ResultadoRep.normal].
/// - Si bajó más de [umbralFallo] pero NUNCA llegó al fondo, [ResultadoRep.fallida]
///   (intento incompleto) — salvo que la postura del pico fuese inválida, en cuyo
///   caso es [ResultadoRep.ninguno] (no era el ejercicio, no se penaliza).
/// - El gate de postura ([posturaValida]) se evalúa en el PICO del movimiento:
///   un glitch puntual no roba la rep y una postura equivocada no la regala.
class MaquinaRepeticion {
  /// Profundidad cruda ≤ este valor = volvió arriba (extensión casi total).
  static const double _umbralExtendido = 0.15;

  /// Profundidad ≥ este valor para que un movimiento incompleto cuente como fallo
  /// y para considerar "comprometido" el descenso.
  final double umbralFallo;

  /// Pico de profundidad cruda ≥ este valor (>1) marca la rep como perfecta.
  final double umbralPerfecta;

  /// Histéresis de inversión (sobre la profundidad suavizada): cuánto debe
  /// retroceder desde el pico para dar el movimiento por revertido.
  final double reversa;

  /// Dos reps válidas no pueden contar con menos de este intervalo (anti-rebote).
  final Duration antiRebote;

  bool _bajando = false;       // ¿en fase de descenso?
  double _picoSuav = 0;        // máximo de profSuav en el descenso actual
  double _valleSuav = 0;       // mínimo de profSuav desde el último giro arriba
  double _picoCrudo = 0;       // máximo crudo del descenso (calidad/perfecta)
  bool _abajo = false;         // cruzó el fondo (crudo ≥ 1)
  bool _comprometido = false;  // cruzó umbralFallo (para distinguir fallida)
  bool _posturaEnPico = true;  // ¿postura válida al alcanzar el pico crudo?
  DateTime? _ultimaRep;

  MaquinaRepeticion({
    this.umbralFallo = 0.5,
    this.umbralPerfecta = 1.3,
    this.reversa = 0.4,
    this.antiRebote = const Duration(milliseconds: 400),
  });

  /// Progreso 0–1 para el HUD (profundidad recortada).
  double progresoDe(double profundidad) => profundidad.clamp(0.0, 1.0);

  /// Procesa una pose. El fondo y la calidad se miden con la profundidad CRUDA
  /// (sin el lag del suavizado); la suavizada gobierna la detección de inversión,
  /// resistente al ruido de ML Kit.
  ///
  /// [posturaValida] es el gate de cuerpo completo del ejercicio (plancha para
  /// flexión, cuerpo erguido para sentadilla). Solo cuenta (o falla) si la
  /// postura era válida en el pico del movimiento.
  ResultadoRep procesar(double profSuavizada, double profCruda,
      {bool posturaValida = true}) {
    if (!_bajando) {
      // Fase de subida / reposo: esperar el giro hacia un nuevo descenso.
      if (profSuavizada < _valleSuav) _valleSuav = profSuavizada;
      if (profSuavizada >= _valleSuav + reversa) {
        _bajando = true;
        _picoSuav = profSuavizada;
        _picoCrudo = profCruda;
        _abajo = profCruda >= 1.0;
        _comprometido = profSuavizada >= umbralFallo;
        _posturaEnPico = posturaValida;
      }
      return ResultadoRep.ninguno;
    }

    // Fase de bajada.
    if (profCruda > _picoCrudo) {
      _picoCrudo = profCruda;
      _posturaEnPico = posturaValida; // postura en el punto más profundo
    }
    if (profSuavizada > _picoSuav) _picoSuav = profSuavizada;
    if (profCruda >= 1.0) _abajo = true;
    if (profSuavizada >= umbralFallo) _comprometido = true;

    final giro = profSuavizada <= _picoSuav - reversa; // revirtió desde el pico
    final extendido = profCruda <= _umbralExtendido;   // volvió arriba del todo
    if (giro || extendido) {
      final fueAbajo = _abajo;
      final comprometido = _comprometido;
      final posturaOk = _posturaEnPico;
      final picoCrudo = _picoCrudo;
      _bajando = false;
      _valleSuav = profSuavizada;
      _picoSuav = 0;
      _picoCrudo = 0;
      _abajo = false;
      _comprometido = false;
      _posturaEnPico = true;

      if (fueAbajo) {
        // Llegó al fondo pero con mala postura (no era el ejercicio): no cuenta.
        if (!posturaOk) return ResultadoRep.ninguno;
        final ahora = DateTime.now();
        if (_ultimaRep != null && ahora.difference(_ultimaRep!) < antiRebote) {
          return ResultadoRep.ninguno; // demasiado rápido para ser real
        }
        _ultimaRep = ahora;
        return picoCrudo >= umbralPerfecta
            ? ResultadoRep.perfecta
            : ResultadoRep.normal;
      }
      // No llegó al fondo: fallida solo si fue un intento comprometido y con
      // postura válida; con postura inválida no era el ejercicio → ninguno.
      if (comprometido && posturaOk) return ResultadoRep.fallida;
      return ResultadoRep.ninguno;
    }
    return ResultadoRep.ninguno;
  }

  void reset() {
    _bajando = false;
    _picoSuav = 0;
    _valleSuav = 0;
    _picoCrudo = 0;
    _abajo = false;
    _comprometido = false;
    _posturaEnPico = true;
    _ultimaRep = null;
  }
}
