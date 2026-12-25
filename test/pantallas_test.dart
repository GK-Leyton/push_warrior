import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:push_warrior/models/enums.dart';
import 'package:push_warrior/models/monstruo.dart';
import 'package:push_warrior/models/usuario.dart';
import 'package:push_warrior/screens/jugador/caminar_page.dart';
import 'package:push_warrior/screens/jugador/editor_guerrero_page.dart';
import 'package:push_warrior/screens/jugador/resumen_pasos_page.dart';
import 'package:push_warrior/services/caminata_service.dart';
import 'package:push_warrior/services/objetivo_service.dart';
import 'package:push_warrior/services/pasos_service.dart';
import 'package:push_warrior/theme/app_theme.dart';
import 'package:push_warrior/utils/periodo_pasos.dart';
import 'package:shared_preferences/shared_preferences.dart';

// PANTALLAS=carpeta flutter test test/pantallas_test.dart  → guarda PNG.
final carpeta = Platform.environment['PANTALLAS'];

Usuario usuario() => Usuario.fromMap('u', {'nombre': 'Prueba', 'enemigos_derrotados': 300});

Future<void> montar(WidgetTester t, Widget w) async {
  t.view.physicalSize = const Size(720, 1280);
  t.view.devicePixelRatio = 2; // 360 × 640: un teléfono pequeño
  addTearDown(t.view.reset);
  await t.pumpWidget(RepaintBoundary(
    child: MaterialApp(theme: AppTheme.tema, debugShowCheckedModeBanner: false, home: w),
  ));
  for (var i = 0; i < 8; i++) {
    await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 60)));
    await t.pump(const Duration(milliseconds: 60));
  }
}

Future<void> foto(WidgetTester t, String nombre) async {
  if (carpeta == null) return;
  await t.runAsync(() async {
    final img = await t.renderObject<RenderRepaintBoundary>(find.byType(RepaintBoundary).first).toImage(pixelRatio: 1.5);
    final png = await img.toByteData(format: ui.ImageByteFormat.png);
    File('$carpeta/$nombre.png').writeAsBytesSync(png!.buffer.asUint8List());
  });
}

void contador(WidgetTester t, Map<String, dynamic> Function() estado) {
  t.binding.defaultBinaryMessenger.setMockMethodCallHandler(
      const MethodChannel('push_warrior/pasos'),
      (c) async => c.method == 'estado' ? estado() : true);
}

Map<String, dynamic> estado(int pasos, {bool encendido = true}) => {
      'sensor': true, 'permiso': encendido, 'encendido': encendido,
      'fecha': '2026-12-24', 'pasos': pasos, 'historial': <String, int>{},
    };

void main() {
  setUpAll(() async {
    if (carpeta == null) return;
    // Las pruebas pintan cuadros en vez de letras si no se carga una fuente.
    // ICONOS=ruta de MaterialIcons-Regular.otf, del SDK de Flutter.
    final iconos = Platform.environment['ICONOS'];
    if (iconos != null) {
      await (FontLoader('MaterialIcons')
            ..addFont(Future.value(ByteData.sublistView(File(iconos).readAsBytesSync()))))
          .load();
    }
    final bytes = File('C:/Windows/Fonts/segoeui.ttf').readAsBytesSync();
    for (final f in ['Roboto', 'Segoe UI']) {
      await (FontLoader(f)..addFont(Future.value(ByteData.sublistView(bytes)))).load();
    }
  });

  testWidgets('el editor cabe en un teléfono pequeño y cambia a guerrera', (t) async {
    await montar(t, EditorGuerreroPage(usuario: usuario()));
    await foto(t, 'editor_1');
    await t.tap(find.text('Guerrera'));
    for (var i = 0; i < 6; i++) {
      await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 60)));
      await t.pump(const Duration(milliseconds: 60));
    }
    expect(find.text('Crea tu guerrera'), findsOneWidget);
    await foto(t, 'editor_2');
    await t.pumpWidget(const SizedBox());
  });

  testWidgets('la pestaña Caminar invita a empezar y luego baja la vida', (t) async {
    final m = Monstruo(
        id: 'golem', nombre: 'Gólem', descripcion: '', tier: MonstruoTier.jefe,
        vida: 1, ataque: 1, imagenPortada: '', animaciones: const {});
    SharedPreferences.setMockInitialValues(
        {'rival_u': jsonEncode(Rival(m, '2026-12-24', 8000).toMap())});
    var actual = estado(0, encendido: false);
    contador(t, () => actual);
    await montar(t, CaminarTab(usuario: usuario(), visible: true));
    expect(find.text('Empezar a caminar'), findsOneWidget);
    await foto(t, 'caminar_1');
    actual = estado(4650);
    await t.pump(const Duration(seconds: 3));
    await t.pump(const Duration(milliseconds: 100));
    expect(find.textContaining('3.350'), findsOneWidget);
    expect(find.text('4.650'), findsOneWidget);
    expect(find.text('—'), findsNWidgets(2)); // sin altura ni peso
    await t.scrollUntilVisible(find.text('Ver calendario y resúmenes'), 80);
    await foto(t, 'caminar_2');
    await t.pumpWidget(const SizedBox());
  });

  testWidgets('se elige un objetivo y aparecen la racha y el calendario', (t) async {
    final m = Monstruo(
        id: 'golem', nombre: 'Gólem', descripcion: '', tier: MonstruoTier.jefe,
        vida: 1, ataque: 1, imagenPortada: '', animaciones: const {});
    SharedPreferences.setMockInitialValues(
        {'rival_u': jsonEncode(Rival(m, '2026-12-24', 8000).toMap())});
    final e = estado(4650)..addAll({'altura': 172, 'peso': 72.5});
    e['historial'] = {
      for (var d = DateTime(2026, 6, 20); d.isBefore(DateTime(2026, 12, 24)); d = DateTime(d.year, d.month, d.day + 1))
        if (d.day != 13)
          PeriodoPasos.clave(d): d.day % 9 == 4 ? 900 : d.day % 6 == 2 ? 3900 : 5600 + (d.day * d.month * 3571) % 5000,
    };
    contador(t, () => e);
    await montar(t, CaminarTab(usuario: usuario(), visible: true));
    await t.scrollUntilVisible(find.text('Elegir objetivo'), 80);
    await foto(t, 'racha_0');
    await Scrollable.ensureVisible(t.element(find.text('Elegir objetivo')), alignment: .8);
    await t.pump(const Duration(milliseconds: 100));
    await t.tap(find.text('Elegir objetivo'));
    await t.pump(const Duration(milliseconds: 400));
    await t.tap(find.text('5.000'));
    await t.pump(const Duration(milliseconds: 100));
    await foto(t, 'racha_1');
    await t.tap(find.text('Guardar'));
    await t.pump(const Duration(milliseconds: 400));
    await t.pump(const Duration(milliseconds: 400));
    expect(find.textContaining('Racha de'), findsOneWidget);
    expect(find.text('Hoy 4.650/5.000', findRichText: true), findsOneWidget);
    await t.scrollUntilVisible(find.text('Ver calendario y resúmenes'), 80);
    await foto(t, 'racha_2');
    await t.pumpWidget(const SizedBox());

    await montar(t, ResumenPasosPage(
        pasos: PasosService(), objetivo: ObjetivoService('u')));
    Future<void> ver(String pestana, String clave) async {
      await t.tap(find.text(pestana));
      await t.pumpAndSettle();
      await foto(t, '${clave}_a');
      await t.drag(find.byType(ListView), const Offset(0, -470));
      await t.pumpAndSettle();
      await foto(t, '${clave}_b');
      await t.drag(find.byType(ListView), const Offset(0, -470));
      await t.pumpAndSettle();
      await foto(t, '${clave}_c');
      await t.drag(find.byType(ListView), const Offset(0, 3000));
      await t.pumpAndSettle();
    }

    await ver('Semana', 'semana');
    await ver('Mes', 'mes');
    await ver('Año', 'anio');
    await ver('Día', 'dia');
    await t.tap(find.text('Año'));
    await t.pumpAndSettle();
    await t.ensureVisible(find.text('Ago'));
    await t.pumpAndSettle();
    await t.tap(find.text('Ago'));
    await t.pumpAndSettle();
    expect(find.text('Agosto de 2026'), findsOneWidget);
    await t.ensureVisible(find.text('14'));
    await t.pumpAndSettle();
    await t.tap(find.text('14'));
    await t.pumpAndSettle();
    expect(find.textContaining('viernes 14 de agosto: '), findsWidgets);
    await t.tap(find.byTooltip('Cómo funciona la racha'));
    await t.pumpAndSettle();
    await foto(t, 'racha_3');
    expect(t.takeException(), isNull);
  });

  testWidgets('el resumen pide altura y peso, y muestra semana y mes', (t) async {
    final e = estado(4650);
    e['historial'] = {
      for (var d = 1; d < 24; d++)
        '2026-12-${'$d'.padLeft(2, '0')}': 1500 + (d * 3571) % 11000,
      '2026-11-30': 5000,
    };
    t.binding.defaultBinaryMessenger.setMockMethodCallHandler(
        const MethodChannel('push_warrior/pasos'), (c) async {
      if (c.method == 'cuerpo') e.addAll(Map<String, dynamic>.from(c.arguments as Map));
      return c.method == 'estado' ? e : true;
    });
    await montar(t, ResumenPasosPage(
        pasos: PasosService(), objetivo: ObjetivoService('u')));
    expect(find.text('21 al 27 de diciembre'), findsOneWidget);
    await t.scrollUntilVisible(find.textContaining('Pon tu altura'), 80,
        scrollable: find.byType(Scrollable).first);
    await t.pumpAndSettle();
    await t.tap(find.textContaining('Pon tu altura'));
    await t.pumpAndSettle();
    await t.enterText(find.byType(TextFormField).first, '20');
    await t.enterText(find.byType(TextFormField).last, '72,5');
    await t.tap(find.text('Guardar'));
    await t.pumpAndSettle();
    expect(find.text('Entre 100 y 230 cm'), findsOneWidget);
    await foto(t, 'resumen_0');
    await t.enterText(find.byType(TextFormField).first, '172');
    await t.tap(find.text('Guardar'));
    await t.pumpAndSettle();
    expect((e['altura'], e['peso']), (172, 72.5));
    expect(find.text('—'), findsNothing);
    await foto(t, 'resumen_1');
    await t.drag(find.byType(ListView), const Offset(0, 3000));
    await t.pumpAndSettle();
    await t.tap(find.text('Mes'));
    await t.pumpAndSettle();
    expect(find.text('Diciembre de 2026'), findsOneWidget);
    await foto(t, 'resumen_2');
    await t.tap(find.byTooltip('Anterior'));
    await t.pumpAndSettle();
    expect(find.text('Noviembre de 2026'), findsOneWidget);
    await t.tap(find.text('Día'));
    await t.pumpAndSettle();
    expect(find.text('Hoy'), findsOneWidget);
    await foto(t, 'resumen_3');
  });
}
