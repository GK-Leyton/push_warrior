import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:push_warrior/models/monstruo.dart';
import 'package:push_warrior/screens/combate/widgets/enemigo_animado.dart';
import 'package:push_warrior/services/cache_medios.dart';
import 'package:push_warrior/services/enemigos_service.dart';

/// Muestra pequeña generada con el kit: 6 cuadros de 32 px por animación.
Uint8List archivo(String n) => File('test/datos/enemigo/$n').readAsBytesSync();
Map<String, dynamic> ficha() =>
    jsonDecode(utf8.decode(archivo('ficha.json'))) as Map<String, dynamic>;
Map<String, Uint8List> webps() => {
  for (final a in EnemigoRedisenado.acciones) a: archivo('$a.webp'),
};

CacheMedios sinDisco(http.Client c) =>
    CacheMedios(cliente: c, carpeta: () => throw const FileSystemException());

Monstruo monstruo(String base) => Monstruo(
  id: 'm', nombre: 'M', descripcion: '', vida: 1, ataque: 1,
  velocidadAtaque: 1, imagenPortada: '',
  animaciones: {'idle': '$base/idle.gif'},
);

void main() {
  group('Descarga', () {
    test('usa ficha.json y los WebP que están junto al GIF', () async {
      final pedidos = <String>[];
      final s = EnemigosService(medios: sinDisco(MockClient((r) async {
          pedidos.add(r.url.path);
          return http.Response.bytes(archivo(r.url.pathSegments.last), 200);
        })),
      );
      final e = await s.cargar(monstruo('https://x.test/nuevo'));
      expect(e!.animaciones['death']!.bucle, isFalse);
      expect(pedidos, contains('/nuevo/ficha.json'));
      expect(pedidos.where((p) => p.endsWith('.gif')), isEmpty);
    });

    test('sin ficha, o con un archivo faltante, se queda con los GIF', () async {
      final sinFicha = EnemigosService(medios: sinDisco(MockClient((_) async => http.Response('', 404))),
      );
      expect(await sinFicha.cargar(monstruo('https://x.test/viejo')), isNull);
      final incompleto = EnemigosService(medios: sinDisco(MockClient(
          (r) async => r.url.path.endsWith('death.webp')
              ? http.Response('', 404)
              : http.Response.bytes(archivo(r.url.pathSegments.last), 200),
        )),
      );
      expect(await incompleto.cargar(monstruo('https://x.test/a')), isNull);
    });

    test('rechaza una sombra que no coincide con los cuadros', () {
      final f = ficha();
      (f['animaciones']['idle']['sombra'] as List).removeLast();
      expect(
        () => EnemigoRedisenado.leer(f, webps()),
        throwsFormatException,
      );
    });
  });

  group('Reproducción', () {
    late EnemigoRedisenado enemigo;
    setUp(() => enemigo = EnemigoRedisenado.leer(ficha(), webps()));

    Widget vista(String accion, [int version = 0]) => Center(
      child: SizedBox(
        width: 200,
        height: 120,
        child: EnemigoAnimado(
          enemigo: enemigo, accion: accion, version: version,
        ),
      ),
    );

    // La decodificación es real: hay que dejar correr el reloj de verdad.
    Future<void> decodificar(WidgetTester t) async {
      await t.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 60)),
      );
      await t.pump();
    }

    Future<void> avanzar(WidgetTester t, int cuadros) async {
      for (var i = 0; i < cuadros; i++) {
        await t.pump(const Duration(milliseconds: 34));
        await decodificar(t);
      }
    }

    int cuadro(WidgetTester t) => t
        .state<EnemigoAnimadoState>(find.byType(EnemigoAnimado))
        .cuadroActual;

    testWidgets('el ataque empieza en el primer cuadro y se detiene al final', (
      t,
    ) async {
      await t.pumpWidget(vista('idle'));
      await decodificar(t);
      await avanzar(t, 3);
      expect(cuadro(t), greaterThan(0));

      await t.pumpWidget(vista('attack', 1));
      await decodificar(t);
      expect(cuadro(t), 0);
      await avanzar(t, 10);
      expect(cuadro(t), 5);

      await t.pumpWidget(vista('attack', 2)); // segundo ataque seguido
      await decodificar(t);
      expect(cuadro(t), 0);
      expect(t.takeException(), isNull);
    });

    testWidgets('la espera se repite', (t) async {
      await t.pumpWidget(vista('idle'));
      await decodificar(t);
      final vistos = <int>[];
      for (var i = 0; i < 9; i++) {
        await avanzar(t, 1);
        vistos.add(cuadro(t));
      }
      expect(vistos.toSet().length, 6);
      expect(vistos.last, lessThan(5));
    });

    testWidgets('cambios rápidos y cierre a mitad no dejan errores', (t) async {
      for (var i = 0; i < 8; i++) {
        await t.pumpWidget(vista(EnemigoRedisenado.acciones[i % 4], i));
        await t.pump(const Duration(milliseconds: 40));
      }
      await decodificar(t);
      await t.pump(const Duration(milliseconds: 40));
      await t.pumpWidget(const SizedBox());
      await decodificar(t);
      expect(t.takeException(), isNull);
    });
  });

  test('la sombra se apaga hacia el borde', () {
    expect(PintorEnemigo.caida(0), 1);
    expect(PintorEnemigo.caida(1.9), lessThan(.01));
  });
}
