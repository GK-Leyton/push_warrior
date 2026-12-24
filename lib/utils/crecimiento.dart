import 'dart:math' as math;

/// Cuánto músculo ha ganado el personaje con sus victorias.
class Crecimiento {
  Crecimiento._();

  /// Enemigos derrotados para llegar al máximo.
  static const int tope = 1500;

  /// De 0 a 1, sin saltos: cada victoria suma un poquito.
  static double musculatura(int derrotados) =>
      math.pow((derrotados / tope).clamp(0.0, 1.0), .85).toDouble();
}
