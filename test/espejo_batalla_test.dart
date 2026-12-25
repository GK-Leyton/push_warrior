import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:push_warrior/screens/combate/widgets/espejo_batalla.dart';

// PANTALLAS=carpeta [FONDO=bioma.webp ENEMIGO=idle.webp] flutter test  → PNG.
final carpeta = Platform.environment['PANTALLAS'];

Widget imagen(String variable) {
  final f = Platform.environment[variable];
  return f == null
      ? const ColoredBox(color: Colors.indigo)
      : Image.file(File(f), fit: BoxFit.cover);
}

Widget combate({required double progreso, required int reglas}) => EscenarioCombate(
      colorProfundo: const Color(0xFF0E0A1C),
      fondo: imagen('FONDO'),
      enemigo: imagen('ENEMIGO'),
      suelo: .78,
      cabecera: Row(children: [
        IconButton(
            onPressed: () {},
            icon: const Icon(Icons.pause_circle_outline, color: Colors.white, size: 30)),
        const Expanded(
            child: FittedBox(
                fit: BoxFit.scaleDown,
                child: Text('El Alquimista de la Sal Angelical',
                    style: TextStyle(color: Colors.white, fontSize: 16)))),
        const Ficha('01:37', icono: Icons.timer, tamano: 13.5),
      ]),
      vidaEnemigo: const BarraVida(
          fraccion: .7, colores: BarraVida.enemigo, texto: '840 / 1200'),
      reglas: SingleChildScrollView(
        scrollDirection: Axis.horizontal,
        child: Row(spacing: 8, children: [
          for (var i = 0; i < reglas; i++) const Ficha('Calentamiento', icono: Icons.thermostat),
        ]),
      ),
      espejo: MarcoEspejo(
        progreso: progreso,
        izquierda: const ContadorReps(
            reps: 128, perfectas: 41, ejercicio: 'Flexión de pecho',
            estados: [Ficha('ESPRINT', icono: Icons.local_fire_department), Ficha('x1.5')]),
        derecha: Column(mainAxisSize: MainAxisSize.min, children: [
          IconButton.filledTonal(onPressed: () {}, icon: const Icon(Icons.accessibility_new)),
          IconButton.filledTonal(onPressed: () {}, icon: const Icon(Icons.cameraswitch)),
        ]),
        child: const ColoredBox(key: Key('camara'), color: Colors.blueGrey),
      ),
      vidaJugador: const BarraVida(
          fraccion: .85, colores: BarraVida.jugador, texto: 'Tú · 85 / 100'),
    );

void main() {
  setUpAll(() async {
    if (carpeta == null) return;
    final bytes = File('C:/Windows/Fonts/segoeui.ttf').readAsBytesSync();
    await (FontLoader('Roboto')..addFont(Future.value(ByteData.sublistView(bytes)))).load();
  });

  for (final (nombre, tamano) in [
    ('chico', const Size(360, 592)),
    ('comun', const Size(360, 752)),
    ('alto', const Size(412, 915)),
    ('tableta', const Size(800, 1180)),
  ]) {
    testWidgets('el espejo cabe y no deforma la cámara: $nombre', (t) async {
      t.view.physicalSize = tamano * 2;
      t.view.devicePixelRatio = 2;
      t.view.padding = const FakeViewPadding(top: 60);
      addTearDown(t.view.reset);
      await t.pumpWidget(RepaintBoundary(
        child: MaterialApp(
          debugShowCheckedModeBanner: false,
          home: Scaffold(body: combate(progreso: .6, reglas: 5)),
        ),
      ));
      for (var i = 0; i < 6; i++) {
        await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 80)));
        await t.pump(const Duration(milliseconds: 150));
      }
      expect(t.takeException(), isNull);
      final cam = t.getSize(find.byKey(const Key('camara')));
      expect(cam.aspectRatio, closeTo(2 / 3, .01));
      final m = t.getRect(find.byKey(const Key('camara')));
      expect(t.getRect(find.byType(ContadorReps)).right, lessThanOrEqualTo(m.left));
      expect(t.getRect(find.byIcon(Icons.cameraswitch)).left, greaterThan(m.right));
      expect(cam.height, greaterThan(tamano.height * .3), reason: 'hay que verse bien');
      if (carpeta != null) {
        await t.runAsync(() async {
          final img = await t
              .renderObject<RenderRepaintBoundary>(find.byType(RepaintBoundary).first)
              .toImage(pixelRatio: 1.5);
          final png = await img.toByteData(format: ui.ImageByteFormat.png);
          File('$carpeta/espejo_$nombre.png').writeAsBytesSync(png!.buffer.asUint8List());
        });
      }
    });
  }
}
