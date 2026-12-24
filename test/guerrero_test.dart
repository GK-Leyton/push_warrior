import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:push_warrior/services/guerrero_service.dart';
import 'package:push_warrior/utils/avatar_partes.dart';
import 'package:push_warrior/utils/crecimiento.dart';
import 'package:push_warrior/widgets/pintor_guerrero.dart';

Future<ui.Image> dibujar(
  Map<String, String> partes, {
  int derrotados = 0,
  bool reflejo = false,
  bool busto = false,
  AccionGuerrero accion = AccionGuerrero.reposo,
  double t = 0,
  Map<String, String> tintes = AvatarPartes.tintesDefault,
  double lado = 300,
}) async {
  final mu = Crecimiento.musculatura(derrotados);
  final g = await GuerreroService.preparar(
      partes: partes, tintes: tintes, musculatura: mu, reflejo: reflejo);
  final r = ui.PictureRecorder();
  PintorGuerrero(
          guerrero: g, accion: accion, t: t, reloj: 0, musculatura: mu, busto: busto)
      .paint(Canvas(r), Size.square(lado));
  final foto = r.endRecording();
  final img = await foto.toImage(lado.toInt(), lado.toInt());
  foto.dispose();
  return img;
}

/// Columnas con algo pintado en la franja de los hombros y brazos.
Future<int> anchura(ui.Image img) async {
  final px = (await img.toByteData())!;
  final w = img.width;
  var n = 0;
  for (var x = 0; x < w; x++) {
    for (var y = w ~/ 3; y < w * .7; y++) {
      if (px.getUint8((y * w + x) * 4 + 3) > 128) {
        n++;
        break;
      }
    }
  }
  return n;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('crece sin saltos y se detiene en 1500 victorias', () {
    expect(Crecimiento.musculatura(0), 0);
    expect(Crecimiento.musculatura(1500), 1);
    expect(Crecimiento.musculatura(9000), 1);
    for (var n = 1; n <= 1500; n++) {
      final d = Crecimiento.musculatura(n) - Crecimiento.musculatura(n - 1);
      expect(d, inExclusiveRange(0, .003), reason: 'victoria $n');
    }
  });

  test('un perfil viejo o con partes desconocidas sigue sirviendo', () {
    final p = AvatarPartes.completar({'torso': 'tunica', 'arma': 'laser'});
    expect(p['genero'], 'guerrero');
    expect(p['torso'], 'tunica');
    expect(p['arma'], 'espada');
    expect(AvatarPartes.slotsDe({'genero': 'guerrera'}), isNot(contains('vello')));
  });

  test('todas las opciones tienen su dibujo', () async {
    const sinDibujo = {'vello/ninguno', 'cabeza/ninguno', 'arma/punos'};
    const nombre = {
      'manos': ['mano_der', 'mano_izq'],
    };
    for (final f in ['', 'f_']) {
      for (final slot in AvatarPartes.partes.keys) {
        if (slot == 'genero' || slot == 'cuerpo') continue;
        for (final id in AvatarPartes.partes[slot]!) {
          if (sinDibujo.contains('$slot/$id')) continue;
          for (final s in nombre[slot] ?? [slot]) {
            final existe = File('assets/guerrero/$f${s}_$id.webp').existsSync() ||
                File('assets/guerrero/${s}_$id.webp').existsSync();
            expect(existe, isTrue, reason: '$f$s/$id');
          }
        }
      }
    }
  });

  testWidgets('se dibuja, crece y no se corta', (tester) async {
    await tester.runAsync(() async {
      for (final genero in ['guerrero', 'guerrera']) {
        final p = AvatarPartes.aspectoInicial(genero);
        final flaco = await anchura(await dibujar(p));
        final fornido = await anchura(await dibujar(p, derrotados: 1500));
        expect(flaco, greaterThan(60), reason: genero);
        expect(fornido, greaterThan(flaco + 8), reason: genero);
      }
      // Al terminar de morir no queda nada.
      final fin = await dibujar({}, reflejo: true, accion: AccionGuerrero.muerte, t: 1);
      expect(await anchura(fin), 0);
    });
  });

  // GUERRERO_LAMINA=ruta.png flutter test test/guerrero_test.dart
  final lamina = Platform.environment['GUERRERO_LAMINA'];
  testWidgets('lámina para revisar a ojo', (tester) async {
    await tester.runAsync(() async {
      const him = {'genero': 'guerrero'};
      final her = AvatarPartes.aspectoInicial('guerrera');
      final arco = {...her, 'cabello': 'coleta', 'arma': 'arco', 'torso': 'chaleco'};
      const d = AccionGuerrero.danio, m = AccionGuerrero.muerte, a = AccionGuerrero.ataque;
      final fotos = [
        await dibujar(him), await dibujar(him, derrotados: 1500),
        await dibujar(her), await dibujar(her, derrotados: 1500),
        await dibujar({...him, 'arma': 'hacha'}, accion: a, t: .57, derrotados: 700),
        await dibujar(arco, accion: a, t: .55, derrotados: 700),
        await dibujar(her, reflejo: true, derrotados: 700),
        await dibujar(her, reflejo: true, accion: d, t: .18),
        await dibujar(him, reflejo: true, accion: d, t: .2, derrotados: 700),
        for (final t in [.1, .3, .45, .6, .85])
          await dibujar(him, reflejo: true, accion: m, t: t, derrotados: 700),
        await dibujar(him, busto: true), await dibujar(her, busto: true),
      ];
      final r = ui.PictureRecorder(), c = Canvas(r);
      c.drawColor(const Color(0xFF8FC4A4), BlendMode.src);
      for (var i = 0; i < fotos.length; i++) {
        c.drawImage(fotos[i], Offset(i % 4 * 300, i ~/ 4 * 300), Paint());
      }
      final img = await r.endRecording().toImage(1200, 1200);
      final png = await img.toByteData(format: ui.ImageByteFormat.png);
      File(lamina!).writeAsBytesSync(png!.buffer.asUint8List());
    });
  }, skip: lamina == null);
}
