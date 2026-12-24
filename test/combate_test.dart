import 'package:flutter_test/flutter_test.dart';
import 'package:push_warrior/game/combate/combate_controller.dart';
import 'package:push_warrior/game/ejercicios/ejercicio.dart';
import 'package:push_warrior/models/encuentro_monstruo.dart';
import 'package:push_warrior/models/enums.dart';
import 'package:push_warrior/models/monstruo.dart';
import 'package:push_warrior/models/nivel.dart';

CombateController crear({
  int vida = 10,
  double velocidad = 0,
  int monstruos = 1,
  List<EventoMonstruo> eventos = const [],
  List<EventoNivel> eventosNivel = const [],
}) =>
    CombateController(
      nivel: Nivel(
        id: 'n', nombre: 'n', descripcion: '', biomaId: 'b',
        ejerciciosCodigo: const ['push_up'],
        eventos: eventosNivel,
        encuentros: [
          for (var i = 0; i < monstruos; i++)
            EncuentroMonstruo(monstruoId: 'm', eventos: eventos),
        ],
      ),
      monstruosPorId: {
        'm': Monstruo(
          id: 'm', nombre: 'M', descripcion: '', vida: vida, ataque: 1,
          velocidadAtaque: velocidad, imagenPortada: '', animaciones: const {},
        ),
      },
      vidaBaseJugador: 100,
      danioBaseJugador: 10,
    );

void main() {
  testWidgets('avisa la muerte de cada monstruo y termina en victoria',
      (t) async {
    final c = crear(monstruos: 2)..iniciar();
    c.repCompletada(ResultadoRep.normal);
    expect(c.versionMuerte, 1);
    expect(c.ultimoDerrotado, isNotNull);
    expect(c.fase, FaseCombate.enCurso);
    c.repCompletada(ResultadoRep.normal);
    expect(c.versionMuerte, 2);
    expect(c.fase, FaseCombate.victoria);
    c.dispose();
  });

  testWidgets('renacer (fénix) no cuenta como muerte', (t) async {
    final c = crear(eventos: [EventoMonstruo.fenix])..iniciar();
    c.repCompletada(ResultadoRep.normal);
    expect(c.versionMuerte, 0);
    expect(c.fase, FaseCombate.enCurso);
    c.dispose();
  });

  testWidgets('avisa cada ataque y en pausa el monstruo no ataca', (t) async {
    final c = crear(vida: 1000, velocidad: 1)..iniciar();
    await t.pump(const Duration(milliseconds: 2100));
    expect(c.versionAtaqueMonstruo, inInclusiveRange(1, 2));
    final antes = c.vidaJugador;
    c.pausar();
    await t.pump(const Duration(seconds: 10));
    expect(c.vidaJugador, antes);
    c.repCompletada(ResultadoRep.normal);
    expect(c.repsTotales, 0);
    c.rendirse();
    expect(c.fase, FaseCombate.derrota);
    c.dispose();
  });

  testWidgets('una fallida se registra pero no cuenta ni golpea', (t) async {
    final c = crear(vida: 100)..iniciar();
    c.repCompletada(ResultadoRep.fallida);
    expect(c.repsTotales, 0);
    expect(c.repsFallidas, 1);
    expect(c.monstruoActual!.vida, 100);
    c.dispose();
  });
}
