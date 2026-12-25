import 'package:flutter_test/flutter_test.dart';
import 'package:push_warrior/services/objetivo_service.dart';
import 'package:push_warrior/utils/periodo_pasos.dart';
import 'package:push_warrior/utils/racha_pasos.dart';
import 'package:shared_preferences/shared_preferences.dart';

const meta = Objetivos({'2026-01-01': 6000});

/// Un valor por día desde el 1 de enero; el último es hoy. -1: sin registro.
RachaPasos racha(List<int> pasos, [Objetivos o = meta]) {
  final dias = <String, int>{};
  var f = '';
  for (var i = 0; i < pasos.length; i++) {
    f = PeriodoPasos.clave(DateTime(2026, 1, 1 + i));
    if (pasos[i] >= 0) dias[f] = pasos[i];
  }
  return RachaPasos(dias, f, o);
}

void main() {
  test('suma los días cumplidos y hoy no castiga mientras no termine', () {
    final r = racha([6000, 7000, 9000, 0]);
    expect((r.actual, r.mejor, r.descansos), (3, 3, 1));
    expect(r.dias['2026-01-04'], EstadoDia.enCurso);
    expect(racha([6000, 7000, 9000, 6000]).actual, 4);
  });

  test('la mitad cuida la racha sin gastar descansos', () {
    final r = racha([6000, 6000, 3000, 6000, 0]);
    expect((r.actual, r.descansos), (3, 1));
    expect(r.dias['2026-01-03'], EstadoDia.casi);
  });

  test('un mal día gasta un descanso; sin descansos baja a la mitad', () {
    final r = racha([6000, 6000, 6000, 6000, 100, 100, 0]);
    expect(r.dias['2026-01-05'], EstadoDia.descanso);
    expect(r.dias['2026-01-06'], EstadoDia.noCumplido);
    expect((r.actual, r.mejor, r.descansos), (2, 4, 0));
  });

  test('sin racha que cuidar no se gastan descansos', () {
    final r = racha([0, 0, 0, 0]);
    expect((r.actual, r.descansos), (0, 1));
  });

  test('cada cinco días cumplidos se gana un descanso, hasta tres', () {
    expect(racha([...List.filled(5, 6000), 0]).descansos, 2);
    expect(racha([...List.filled(4, 6000), 0]).paraDescanso, 1);
    final r = racha([...List.filled(40, 6000), 0]);
    expect((r.descansos, r.paraDescanso, r.actual), (3, 0, 40));
  });

  test('los días con el contador apagado no cuentan', () {
    final r = racha([6000, 6000, -1, -1, 6000, 0]);
    expect((r.actual, r.descansos), (3, 1));
    expect(r.dias['2026-01-03'], EstadoDia.sinRegistro);
  });

  test('cambiar el objetivo no altera los días pasados', () {
    var o = const Objetivos().cambiar('2026-01-10', 6000);
    expect(o.para('2025-12-01'), 6000); // lo caminado antes también cuenta
    o = o.cambiar('2026-01-31', 9000); // subirlo empieza mañana
    expect((o.para('2026-01-31'), o.para('2026-02-01'), o.elegido), (6000, 9000, 9000));
    o = o.cambiar('2026-01-31', 4000); // bajarlo, hoy
    expect((o.para('2026-01-30'), o.para('2026-01-31'), o.elegido), (6000, 4000, 4000));
  });

  test('sugiere algo cercano a lo que ya se camina', () {
    expect(Objetivos.sugerido({}, '2026-01-05'), 5000);
    final dias = {for (var i = 1; i < 9; i++) '2026-01-0$i': 7000};
    expect(Objetivos.sugerido(dias, '2026-01-09'), 7500);
    expect(Objetivos.sugerido({...dias}..updateAll((_, _) => 200), '2026-01-09'), 2000);
  });

  test('sin objetivo no hay racha, y el objetivo se guarda', () async {
    expect(racha([9000, 9000], const Objetivos()).actual, 0);
    SharedPreferences.setMockInitialValues({});
    final s = ObjetivoService('u');
    expect((await s.leer()).vacio, isTrue);
    await s.guardar(meta);
    expect((await ObjetivoService('u').leer()).para('2026-05-05'), 6000);
  });

  test('el año tiene todos sus días', () {
    final p = PeriodoPasos(TipoPeriodo.anio, DateTime(2028, 3, 1), 0, {'2028-12-31': 5, '2027-12-31': 9});
    expect((p.dias.length, p.dias.last, p.total, p.mejorDia), (366, 5, 5, 365));
    expect(p.titulo(DateTime(2028)), '2028');
  });
}
