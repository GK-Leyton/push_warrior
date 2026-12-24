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
/// 3. Filtro de mediana: un frame aislado con una lectura absurda se descarta
///    por completo, sin retrasar el movimiento real.
/// 4. Una rep es un recorrido COMPLETO: arriba → fondo → arriba. Ver
///    [MaquinaRepeticion].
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

/// Mediana de las últimas 3 muestras: elimina picos de un solo frame (los
/// errores típicos de ML Kit) con solo un frame de retraso.
class FiltroMediana {
  final List<double> _ventana = [];

  double agregar(double muestra) {
    _ventana.add(muestra);
    if (_ventana.length > 3) _ventana.removeAt(0);
    if (_ventana.length < 3) return _ventana.reduce(min);
    final orden = [..._ventana]..sort();
    return orden[1];
  }

  void reset() => _ventana.clear();
}

/// Comprueba que se mueve el CUERPO y no los puntos de apoyo.
///
/// En una flexión las manos están plantadas y bajan los hombros; en una
/// sentadilla los pies están plantados y baja la cadera. Mover solo los brazos
/// frente a la cámara, o levantar una pierna, hace lo contrario: por eso es la
/// señal que distingue el ejercicio de un gesto que dobla la misma articulación.
class VerificadorApoyo {
  double? _cuerpoMin, _cuerpoMax, _apoyoMin, _apoyoMax, _escala;

  void agregar({double? cuerpoY, double? apoyoY, double? escala}) {
    if (cuerpoY != null) {
      _cuerpoMin = min(_cuerpoMin ?? cuerpoY, cuerpoY);
      _cuerpoMax = max(_cuerpoMax ?? cuerpoY, cuerpoY);
    }
    if (apoyoY != null) {
      _apoyoMin = min(_apoyoMin ?? apoyoY, apoyoY);
      _apoyoMax = max(_apoyoMax ?? apoyoY, apoyoY);
    }
    if (escala != null) _escala = max(_escala ?? escala, escala);
  }

  /// false solo si hay evidencia CLARA de que se movió el apoyo y no el cuerpo.
  /// Sin datos suficientes devuelve true, para no robar repeticiones.
  bool get apoyoFijo {
    final e = _escala;
    if (e == null || e <= 0 || _apoyoMin == null || _cuerpoMin == null) {
      return true;
    }
    final apoyo = (_apoyoMax! - _apoyoMin!) / e;
    final cuerpo = (_cuerpoMax! - _cuerpoMin!) / e;
    return apoyo < 0.5 || apoyo <= cuerpo * 1.2;
  }

  void reset() =>
      _cuerpoMin = _cuerpoMax = _apoyoMin = _apoyoMax = _escala = null;
}

/// Máquina de estados de una repetición sobre una "profundidad" normalizada
/// (0 = arriba, 1 = fondo mínimo válido, >1 = más profundo).
///
/// Una rep es un viaje completo ARRIBA → FONDO → ARRIBA, con dos umbrales
/// separados ([umbralArriba] y 1.0). De ahí salen las garantías:
/// - Rebotar en el fondo no suma: hay que volver arriba para poder contar otra.
/// - Empezar abajo no suma: primero hay que haber estado arriba.
/// - Un frame ruidoso no suma ni resta: la profundidad pasa por una mediana.
/// - No hace falta bloquear los codos: basta con subir hasta [umbralArriba].
///
/// La postura se decide por MAYORÍA de frames durante la parte baja del
/// movimiento, no por el único frame del pico.
class MaquinaRepeticion {
  /// Profundidad ≤ este valor = volvió arriba (cierra la rep).
  final double umbralArriba;

  /// Un intento que superó esto sin llegar al fondo es una rep fallida.
  final double umbralFallo;

  /// Para dar por fallido un intento hay que haber vuelto claramente arriba.
  final double umbralFalloCierre;

  /// Pico de profundidad ≥ este valor (>1) marca la rep como perfecta.
  final double umbralPerfecta;

  /// Ciclo más corto físicamente creíble (de dejar arriba a volver arriba).
  final Duration cicloMinimo;

  /// Si la cámara pierde al jugador más de esto, el ciclo en curso se anula y
  /// hay que volver a verlo arriba: no se cuenta lo que no se vio.
  final Duration perdidaMaxima;

  final _filtro = FiltroMediana();
  bool _armada = false; // ya se le vio arriba
  bool _enFondo = false; // tocó el fondo en este ciclo
  double _pico = 0;
  int _posturaOk = 0;
  int _posturaMal = 0;
  DateTime? _inicioCiclo;
  DateTime? _ultimaMuestra;

  MaquinaRepeticion({
    this.umbralArriba = 0.5,
    this.umbralFallo = 0.65,
    this.umbralFalloCierre = 0.35,
    this.umbralPerfecta = 1.3,
    this.cicloMinimo = const Duration(milliseconds: 350),
    this.perdidaMaxima = const Duration(milliseconds: 1500),
  });

  double progresoDe(double profundidad) => profundidad.clamp(0.0, 1.0);

  /// true mientras el jugador está arriba, sin un ciclo en curso.
  bool get enReposo => _armada && _pico <= umbralArriba;

  ResultadoRep procesar(double profundidad, DateTime ahora,
      {bool posturaValida = true}) {
    final previa = _ultimaMuestra;
    if (previa != null && ahora.difference(previa) > perdidaMaxima) {
      anularCiclo();
      _filtro.reset();
    }
    _ultimaMuestra = ahora;

    final p = _filtro.agregar(profundidad);

    if (!_armada) {
      if (p <= umbralArriba) _abrirCiclo(ahora);
      return ResultadoRep.ninguno;
    }

    if (p > umbralArriba) {
      posturaValida ? _posturaOk++ : _posturaMal++;
      if (p > _pico) _pico = p;
      if (p >= 1.0) _enFondo = true;
      return ResultadoRep.ninguno;
    }

    // Está arriba (p ≤ umbralArriba).
    if (_pico <= umbralArriba) {
      _inicioCiclo = ahora; // sigue en reposo: el ciclo aún no empieza
      return ResultadoRep.ninguno;
    }
    final fallo = !_enFondo && _pico >= umbralFallo;
    // Un fallo se confirma solo al subir del todo; si vuelve a bajar antes, es
    // el mismo intento.
    if (fallo && p > umbralFalloCierre) return ResultadoRep.ninguno;

    final pico = _pico;
    final fondo = _enFondo;
    final posturaOk = _posturaOk >= _posturaMal;
    final duracion = ahora.difference(_inicioCiclo ?? ahora);
    _abrirCiclo(ahora);

    if (!posturaOk) return ResultadoRep.ninguno; // no era el ejercicio
    if (fondo) {
      if (duracion < cicloMinimo) return ResultadoRep.ninguno;
      return pico >= umbralPerfecta
          ? ResultadoRep.perfecta
          : ResultadoRep.normal;
    }
    return fallo ? ResultadoRep.fallida : ResultadoRep.ninguno;
  }

  void _abrirCiclo(DateTime ahora) {
    _armada = true;
    _enFondo = false;
    _pico = 0;
    _posturaOk = 0;
    _posturaMal = 0;
    _inicioCiclo = ahora;
  }

  /// Descarta el ciclo en curso; hay que volver a pasar por arriba.
  void anularCiclo() {
    _armada = false;
    _enFondo = false;
    _pico = 0;
    _posturaOk = 0;
    _posturaMal = 0;
    _inicioCiclo = null;
  }

  void reset() {
    anularCiclo();
    _filtro.reset();
    _ultimaMuestra = null;
  }
}
