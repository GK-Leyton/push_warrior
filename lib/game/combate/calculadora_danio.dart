import 'dart:math';

/// Resultado de una repetición del jugador convertida en golpe.
class GolpeJugador {
  final int danio;
  final bool esquivado;
  final bool bloqueadoPorEscudo;
  final bool inmune;

  const GolpeJugador({
    this.danio = 0,
    this.esquivado = false,
    this.bloqueadoPorEscudo = false,
    this.inmune = false,
  });
}

/// Resultado de un ataque del monstruo al jugador.
class AtaqueMonstruo {
  final int danio;
  final bool critico;

  const AtaqueMonstruo({required this.danio, required this.critico});
}

/// Fórmulas de daño del combate. Separadas del controller para poder
/// testearlas y ajustar el balance sin tocar el flujo del juego.
class CalculadoraDanio {
  final Random _random;

  CalculadoraDanio([Random? random]) : _random = random ?? Random();

  /// Convierte una repetición del jugador en daño sobre el monstruo.
  /// El daño mínimo de un golpe que conecta es 1 (la defensa nunca anula).
  GolpeJugador golpeJugador({
    required double danioJugador,
    required double defensa,
    required double probEsquive,
    required bool monstruoInmune,
    required bool escudoActivo,
  }) {
    if (monstruoInmune) return const GolpeJugador(inmune: true);
    if (_random.nextDouble() < probEsquive) {
      return const GolpeJugador(esquivado: true);
    }
    if (escudoActivo) return const GolpeJugador(bloqueadoPorEscudo: true);

    final danio = max(1, (danioJugador - defensa).round());
    return GolpeJugador(danio: danio);
  }

  /// Tirada genérica de probabilidad (curación sagrada, futuros eventos).
  bool tirada(double probabilidad) => _random.nextDouble() < probabilidad;

  /// Daño de un ataque del monstruo, con tirada de crítico.
  AtaqueMonstruo ataqueMonstruo({
    required double ataque,
    required double critProb,
    required double critMult,
  }) {
    final critico = _random.nextDouble() < critProb;
    final danio = max(1, (critico ? ataque * critMult : ataque).round());
    return AtaqueMonstruo(danio: danio, critico: critico);
  }
}
