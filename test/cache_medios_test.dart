import 'dart:io';
import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:push_warrior/services/cache_medios.dart';

void main() {
  late Directory dir;
  late List<http.Request> pedidos;
  late Map<String, int> relleno; // contenido actual en el "servidor"
  var hayRed = true;

  setUp(() {
    dir = Directory.systemTemp.createTempSync('medios');
    pedidos = [];
    relleno = {};
    hayRed = true;
  });
  tearDown(() => dir.deleteSync(recursive: true));

  // Cada instancia es como volver a abrir la app.
  CacheMedios abrir({int tope = 1 << 20}) => CacheMedios(
    tope: tope,
    carpeta: () async => dir,
    cliente: MockClient((r) async {
      pedidos.add(r);
      if (!hayRed) throw const SocketException('sin red');
      final v = relleno[r.url.path] ?? 1;
      if (v == 0) return http.Response('', 404);
      if (r.headers['If-None-Match'] == '"$v"') return http.Response('', 304);
      return http.Response.bytes(
        Uint8List(1000)..fillRange(0, 1000, v),
        200,
        headers: {'etag': '"$v"'},
      );
    }),
  );
  String url(String n) => 'https://x.test/$n';

  test('descarga una vez y después usa lo guardado', () async {
    final c = abrir();
    expect((await c.bytes(url('a.gif'))).length, 1000);
    await c.bytes(url('a.gif'));
    expect(pedidos.length, 1);
    final f = await c.archivo(url('m.wav'));
    expect(f!.path, endsWith('.wav'));
    expect(f.lengthSync(), 1000);
  });

  test('dos pedidos a la vez son una sola descarga', () async {
    final c = abrir();
    await Future.wait([c.bytes(url('a.gif')), c.bytes(url('a.gif'))]);
    expect(pedidos.length, 1);
  });

  test(
    'al reabrir detecta un archivo nuevo, y sin cambios no lo baja',
    () async {
      await abrir().bytes(url('a.gif'));
      expect((await abrir().bytes(url('a.gif'))).first, 1);
      expect(pedidos.last.headers['If-None-Match'], '"1"');
      relleno['/a.gif'] = 7;
      expect((await abrir().bytes(url('a.gif'))).first, 7);
      expect((await abrir().bytes(url('a.gif'))).first, 7);
    },
  );

  test('sin internet usa lo guardado', () async {
    await abrir().bytes(url('a.gif'));
    hayRed = false;
    expect((await abrir().bytes(url('a.gif'))).length, 1000);
    await expectLater(abrir().bytes(url('b.gif')), throwsA(anything));
  });

  test('una dirección con versión no se vuelve a preguntar', () async {
    await abrir().bytes(url('a.webp?v=1'), fija: true);
    await abrir().bytes(url('a.webp?v=1'), fija: true);
    expect(pedidos.length, 1);
  });

  test('un archivo dañado se vuelve a bajar y un error no se guarda', () async {
    final f = await abrir().archivo(url('m.wav'));
    f!.writeAsBytesSync([1, 2]);
    expect((await abrir().bytes(url('m.wav'))).length, 1000);
    relleno['/z.gif'] = 0;
    await expectLater(abrir().bytes(url('z.gif')), throwsA(anything));
    relleno['/z.gif'] = 3;
    expect((await abrir().bytes(url('z.gif'))).first, 3);
  });

  test('al pasar el tope borra lo que lleva más tiempo sin usarse', () async {
    final c = abrir(tope: 3000);
    final archivos = <String, File>{};
    for (final (i, n) in ['a', 'b', 'c'].indexed) {
      archivos[n] = (await c.archivo(url('$n.gif')))!;
      archivos[n]!.setLastModifiedSync(DateTime(2026, 1, 1 + i));
    }
    await c.bytes(url('a.gif')); // «a» es la más vieja, pero se acaba de usar
    final d = await c.archivo(url('d.gif'));
    await c.limpieza;
    expect(archivos['a']!.existsSync(), isTrue);
    expect(archivos['b']!.existsSync(), isFalse);
    expect(File('${archivos['b']!.path}.json').existsSync(), isFalse);
    expect(archivos['c']!.existsSync(), isTrue);
    expect(d!.existsSync(), isTrue);
  });
}
