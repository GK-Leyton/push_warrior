import 'dart:math';

import 'package:flutter_test/flutter_test.dart';
import 'package:google_mlkit_pose_detection/google_mlkit_pose_detection.dart';
import 'package:push_warrior/game/ejercicios/ejercicio.dart';
import 'package:push_warrior/game/ejercicios/pose_utils.dart';
import 'package:push_warrior/game/ejercicios/push_up.dart';
import 'package:push_warrior/game/ejercicios/sentadilla.dart';

typedef L = PoseLandmarkType;

/// Recorrido suave entre dos valores en [seg] segundos a [fps].
List<double> tramo(double a, double b, double seg, int fps) {
  final n = max(1, (seg * fps).round());
  return [for (var i = 1; i <= n; i++) a + (b - a) * (1 - cos(pi * i / n)) / 2];
}

List<double> quieto(double v, double seg, int fps) =>
    List.filled(max(1, (seg * fps).round()), v);

List<double> reps(int n, double fondo, double segCiclo, int fps,
        {double arriba = 0}) =>
    [
      for (var i = 0; i < n; i++) ...[
        ...tramo(arriba, fondo, segCiclo / 2, fps),
        ...tramo(fondo, arriba, segCiclo / 2, fps),
      ],
    ];

bool cuenta(ResultadoRep r) =>
    r == ResultadoRep.normal || r == ResultadoRep.perfecta;

int contar(List<double> serie, int fps, {Set<int> malaPostura = const {}}) {
  final m = MaquinaRepeticion();
  var t = DateTime(2026);
  var n = 0;
  for (var i = 0; i < serie.length; i++) {
    t = t.add(Duration(microseconds: 1000000 ~/ fps));
    if (cuenta(m.procesar(serie[i], t,
        posturaValida: !malaPostura.contains(i)))) {
      n++;
    }
  }
  return n;
}

Pose pose(Map<L, Point<double>> p, {Set<L> ocultos = const {}}) => Pose(
      landmarks: {
        for (final e in p.entries)
          e.key: PoseLandmark(
            type: e.key,
            x: e.value.x,
            y: e.value.y,
            z: 0,
            likelihood: ocultos.contains(e.key) ? 0.2 : 0.95,
          ),
      },
    );

Point<double> desde(Point<double> o, double grados, double largo) => Point(
    o.x + largo * cos(grados * pi / 180), o.y + largo * sin(grados * pi / 180));

/// Flexión vista de perfil: manos fijas, el hombro baja hasta dejar el codo en
/// [angulo] grados.
Pose flexion(double angulo, {Set<L> ocultos = const {}}) {
  // Antebrazo vertical, como en una flexión real: el brazo gira en el codo.
  const mano = Point(200.0, 500.0);
  const codo = Point(200.0, 400.0);
  final hombro = desde(codo, 90 - angulo, 100);
  final tobillo = const Point(620.0, 490.0);
  Point<double> en(double f) => Point(hombro.x + (tobillo.x - hombro.x) * f,
      hombro.y + (tobillo.y - hombro.y) * f);
  return pose({
    L.leftShoulder: hombro, L.rightShoulder: hombro + const Point(8, 0),
    L.leftElbow: codo, L.rightElbow: codo + const Point(8, 0),
    L.leftWrist: mano, L.rightWrist: mano + const Point(8, 0),
    L.leftHip: en(.4), L.rightHip: en(.4) + const Point(8, 0),
    L.leftKnee: en(.7), L.rightKnee: en(.7) + const Point(8, 0),
    L.leftAnkle: tobillo, L.rightAnkle: tobillo + const Point(8, 0),
  }, ocultos: ocultos);
}

/// Solo se ven los brazos: hombros quietos y manos que suben y bajan.
Pose soloBrazos(double angulo) {
  const hombro = Point(200.0, 200.0);
  final codo = desde(hombro, 90, 100);
  final mano = desde(codo, 90 - (180 - angulo), 100);
  return pose({
    L.leftShoulder: hombro, L.rightShoulder: hombro + const Point(90, 0),
    L.leftElbow: codo, L.rightElbow: codo + const Point(90, 0),
    L.leftWrist: mano, L.rightWrist: mano + const Point(90, 0),
  });
}

/// Sentadilla de perfil: pies fijos; [f] 0 = de pie, 1 = rodilla y cadera a 90°.
Pose sentadilla(double f, {Set<L> ocultos = const {}}) {
  const tobillo = Point(300.0, 700.0);
  final canilla = -90.0 + 20 * f; // la rodilla avanza
  final rodilla = desde(tobillo, canilla, 110);
  final muslo = canilla - (90 * f);
  final cadera = desde(rodilla, muslo, 110);
  final hombro = desde(cadera, muslo + 90 * f, 140);
  return pose({
    L.leftShoulder: hombro, L.rightShoulder: hombro + const Point(30, 0),
    L.leftHip: cadera, L.rightHip: cadera + const Point(30, 0),
    L.leftKnee: rodilla, L.rightKnee: rodilla + const Point(30, 0),
    L.leftAnkle: tobillo, L.rightAnkle: tobillo + const Point(30, 0),
  }, ocultos: ocultos);
}

int correr(Ejercicio e, Iterable<Pose?> poses, int fps) {
  var t = DateTime(2026);
  var n = 0;
  for (final p in poses) {
    t = t.add(Duration(microseconds: 1000000 ~/ fps));
    if (p != null && cuenta(e.procesarPose(p, ahora: t))) n++;
  }
  return n;
}

void main() {
  for (final fps in [10, 15, 30]) {
    group('$fps fps', () {
      final arriba = quieto(0, .5, fps);

      test('cuenta exactamente las reps, lentas, normales y rápidas', () {
        for (final seg in [0.8, 1.5, 3.0]) {
          expect(contar([...arriba, ...reps(10, 1.25, seg, fps), ...arriba], fps),
              10,
              reason: 'ciclo de $seg s');
        }
      });

      test('no exige bloquear arriba (tensión continua)', () {
        final s = [
          ...arriba,
          ...tramo(0, .35, .3, fps),
          ...reps(8, 1.3, 1.5, fps, arriba: .35),
        ];
        expect(contar(s, fps), 8);
      });

      test('rebotar en el fondo no regala reps', () {
        final s = [
          ...arriba,
          ...tramo(0, 1.6, .7, fps),
          for (var i = 0; i < 6; i++) ...[
            ...tramo(1.6, .75, .6, fps),
            ...tramo(.75, 1.6, .6, fps),
          ],
          ...tramo(1.6, 0, .7, fps),
          ...arriba,
        ];
        expect(contar(s, fps), 1);
      });

      test('empezar abajo no regala una rep', () {
        expect(
            contar([...quieto(1.3, 1, fps), ...tramo(1.3, 0, .7, fps), ...arriba],
                fps),
            0);
      });

      test('un frame malo no convierte media rep en rep', () {
        final s = [
          ...arriba,
          ...tramo(0, .7, .5, fps),
          1.4,
          ...tramo(.7, 0, .5, fps),
          ...arriba,
        ];
        expect(contar(s, fps), 0);
      });

      test('la postura se decide por mayoría, no por un frame', () {
        final s = [...arriba, ...reps(1, 1.25, 2, fps), ...arriba];
        final fondo = s.indexOf(s.reduce(max));
        expect(contar(s, fps, malaPostura: {fondo}), 1);
        expect(
            contar(s, fps,
                malaPostura: {for (var i = 0; i < s.length; i++) i}),
            0);
      });

      test('con ruido de cámara el conteo sigue exacto', () {
        for (var semilla = 0; semilla < 200; semilla++) {
          final r = Random(semilla);
          double ruido() => (r.nextDouble() + r.nextDouble() - 1) * .12;
          final s = [...arriba, ...reps(10, 1.3, 1.6, fps), ...arriba]
              .map((v) => v + ruido())
              .toList();
          // Un frame absurdo cada ~2 segundos.
          for (var i = r.nextInt(fps); i < s.length; i += 2 * fps) {
            s[i] = r.nextDouble() * 2;
          }
          expect(contar(s, fps), 10, reason: 'semilla $semilla');
        }
      });

      test('flexiones completas', () {
        final a = [...quieto(170, .5, fps), ...reps(10, 80, 1.6, fps, arriba: 170)];
        expect(correr(PushUp(), a.map(flexion), fps), 10);
      });

      test('flexiones cuando las muñecas se pierden abajo', () {
        final a = [...quieto(170, .5, fps), ...reps(10, 75, 1.6, fps, arriba: 170)];
        final poses = a.map((x) => flexion(x,
            ocultos: x < 125 ? {L.leftWrist, L.rightWrist} : const {}));
        expect(correr(PushUp(), poses, fps), 10);
      });

      test('mover solo los brazos no es una flexión', () {
        final a = [...quieto(170, .5, fps), ...reps(10, 60, 1.6, fps, arriba: 170)];
        expect(correr(PushUp(), a.map(soloBrazos), fps), 0);
      });

      test('sentadillas completas y medias', () {
        final ok = [...quieto(0, .5, fps), ...reps(10, 1, 2, fps)];
        expect(correr(Sentadilla(), ok.map(sentadilla), fps), 10);
        final medias = [...quieto(0, .5, fps), ...reps(10, .45, 2, fps)];
        expect(correr(Sentadilla(), medias.map(sentadilla), fps), 0);
      });

      test('una flexión no cuenta como sentadilla ni al revés', () {
        final a = [...quieto(170, .5, fps), ...reps(5, 80, 1.6, fps, arriba: 170)];
        expect(correr(Sentadilla(), a.map(flexion), fps), 0);
      });

      test('si la cámara te pierde más de 1,5 s no inventa la rep', () {
        final baja = tramo(170, 80, .8, fps).map(flexion);
        final sube = tramo(80, 170, .8, fps).map(flexion);
        final poses = <Pose?>[
          ...quieto(170, .5, fps).map(flexion),
          ...baja,
          ...List<Pose?>.filled(2 * fps, null),
          ...sube,
        ];
        expect(correr(PushUp(), poses, fps), 0);
      });
    });
  }

  test('un intento incompleto es fallida, una sola vez', () {
    final m = MaquinaRepeticion();
    var t = DateTime(2026);
    final r = [
      for (final v in [
        ...quieto(0, .5, 20),
        ...tramo(0, .8, .6, 20),
        ...tramo(.8, 0, .6, 20),
        ...quieto(0, .5, 20),
      ])
        m.procesar(v, t = t.add(const Duration(milliseconds: 50))),
    ].where((x) => x != ResultadoRep.ninguno);
    expect(r, [ResultadoRep.fallida]);
  });

  test('avisa si no ve lo necesario', () {
    final s = Sentadilla()
      ..procesarPose(
          sentadilla(0, ocultos: {L.leftAnkle, L.rightAnkle}));
    expect(s.avisoEncuadre, isNotNull);
    s.procesarPose(sentadilla(0));
    expect(s.avisoEncuadre, isNull);
  });
}
