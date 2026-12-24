import 'dart:convert';
import 'dart:math';

import 'package:flutter_test/flutter_test.dart';
import 'package:push_warrior/models/enums.dart';
import 'package:push_warrior/models/monstruo.dart';
import 'package:push_warrior/screens/jugador/caminar_page.dart';
import 'package:push_warrior/services/caminata_service.dart';
import 'package:push_warrior/services/pasos_service.dart';

Monstruo m(String id, [MonstruoTier t = MonstruoTier.general]) => Monstruo(
    id: id, nombre: id, descripcion: '', tier: t, vida: 1, ataque: 1,
    imagenPortada: '', animaciones: const {'idle': 'x'});

void main() {
  test('la meta va de 3000 a 18000 y crece con el rango', () {
    final metas = MonstruoTier.values.map(CaminataService.meta).toList();
    expect(metas.first, 3000);
    expect(metas.last, 18000);
    expect(metas, [...metas]..sort());
  });

  test('no repite hasta vencerlos a todos y nunca sale el Reflejo', () {
    final todos = [m('a'), m('b'), m('c'), m('reflejo_jugador')];
    final vencidos = <String>{};
    for (var i = 0; i < 3; i++) {
      final r = CaminataService.elegir(todos, vencidos, Random(i))!;
      expect(vencidos.add(r.id), isTrue);
    }
    expect(vencidos, {'a', 'b', 'c'});
    expect(CaminataService.elegir(todos, vencidos, Random(1)), isNotNull);
    expect(CaminataService.elegir([m('reflejo_jugador')], {}, Random(1)), isNull);
  });

  test('el que escapó no vuelve al día siguiente, salvo que sea el único', () {
    for (var i = 0; i < 50; i++) {
      expect(CaminataService.elegir([m('a'), m('b')], {}, Random(i), evitar: 'a')!.id, 'b');
    }
    expect(CaminataService.elegir([m('a')], {}, Random(1), evitar: 'a')!.id, 'a');
  });

  test('las leyendas salen menos que los generales', () {
    final azar = Random(7);
    var leyendas = 0;
    for (var i = 0; i < 7000; i++) {
      if (CaminataService.elegir([m('g'), m('l', MonstruoTier.leyenda)], {}, azar)!.id == 'l') leyendas++;
    }
    expect(leyendas, inInclusiveRange(800, 1200)); // 1 de cada 7
  });

  test('cuenta los pasos del día del rival aunque se abra al día siguiente', () {
    final r = Rival(m('a'), '2026-12-23', 3000);
    const e = EstadoPasos(fecha: '2026-12-24', pasos: 10, historial: {'2026-12-23': 3500});
    expect(CaminataService.pasosDe(r, e), 3500);
    expect(CaminataService.pasosDe(Rival(m('a'), '2026-12-24', 3000), e), 10);
    expect(CaminataService.pasosDe(Rival(m('a'), '2026-12-01', 3000), e), 0);
  });

  test('logro de rango solo cuando no falta ninguno', () {
    final todos = [m('a'), m('b'), m('l', MonstruoTier.leyenda)];
    expect(CaminataService.rangosCompletos(todos, {'a'}, todos[0]), isEmpty);
    expect(CaminataService.rangosCompletos(todos, {'a', 'b'}, todos[1]), [MonstruoTier.general]);
  });

  test('el rival se guarda y se recupera igual', () {
    final r = Rival.fromMap(jsonDecode(jsonEncode(
        Rival(m('a', MonstruoTier.rey), '2026-12-24', 11000, vencido: true).toMap())));
    expect((r.monstruo.id, r.monstruo.tier, r.meta, r.vencido), ('a', MonstruoTier.rey, 11000, true));
  });

  test('miles', () {
    expect([miles(0), miles(999), miles(3000), miles(1234567)], ['0', '999', '3.000', '1.234.567']);
  });
}
