import 'package:flutter_test/flutter_test.dart';
import 'package:push_warrior/screens/jugador/resumen_pasos_page.dart';
import 'package:push_warrior/utils/esfuerzo.dart';
import 'package:push_warrior/utils/periodo_pasos.dart';

void main() {
  // Los mismos números que CuentaPasosTest.kt.
  test('estima distancia y calorías', () {
    const c = Cuerpo(170, 70);
    expect(c.km(10000), closeTo(7.038, .0001));
    expect(c.kcal(10000), closeTo(246.33, .01));
    expect([textoKm(7.038), textoKm(12.34), textoKm(1234.5)], ['7,04', '12,3', '1.235']);
  });

  test('la semana va de lunes a domingo y cruza meses', () {
    final hoy = DateTime(2026, 12, 2); // miércoles
    final p = PeriodoPasos(TipoPeriodo.semana, hoy, 0,
        {'2026-11-29': 9999, '2026-11-30': 1000, '2026-12-02': 3000});
    expect(p.dias, [1000, null, 3000, null, null, null, null]);
    expect((p.total, p.promedio), (4000, 2000));
    expect(p.titulo(hoy), '30 de noviembre al 6 de diciembre');
    expect(PeriodoPasos(TipoPeriodo.semana, hoy, 1, {'2026-11-29': 9}).total, 9);
  });

  test('los meses tienen sus días y retroceden de año', () {
    final hoy = DateTime(2027, 1, 31);
    final feb = PeriodoPasos(TipoPeriodo.mes, DateTime(2028, 2, 5), 0, {});
    expect(feb.dias.length, 29);
    expect((feb.total, feb.promedio), (0, 0));
    final dic = PeriodoPasos(TipoPeriodo.mes, hoy, 1, {'2026-12-31': 7});
    expect((dic.dias.length, dic.dias.last), (31, 7));
    expect(dic.titulo(hoy), 'Diciembre de 2026');
  });

  test('el día', () {
    final hoy = DateTime(2026, 3, 1);
    expect(PeriodoPasos(TipoPeriodo.dia, hoy, 0, {}).titulo(hoy), 'Hoy');
    expect(PeriodoPasos(TipoPeriodo.dia, hoy, 1, {}).titulo(hoy), 'Sábado 28 de febrero');
  });

  test('el eje cubre siempre la barra más alta', () {
    for (final n in [0, 999, 1001, 8000, 8001, 18000, 99999]) {
      expect(BarrasPasos.tope(n), greaterThanOrEqualTo(n));
    }
    expect(BarrasPasos.tope(8001), 10000);
  });
}
