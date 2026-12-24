import 'dart:math';

import '../../models/enums.dart';
import '../../models/monstruo.dart';
import '../../models/usuario.dart';

/// El enemigo final del juego: el reflejo del propio jugador.
///
/// "A la única persona que realmente debemos derrotar es a nosotros mismos."
///
/// No vive en Firestore como los demás monstruos: se genera en runtime a
/// partir del perfil del jugador (su avatar, su nombre y sus stats), así
/// crece con él y siempre es un muro a su medida. En Firestore solo existe
/// un doc marcador `monstruos/reflejo_jugador` para que el panel admin
/// pueda referenciarlo en niveles; cuando un encuentro usa este id,
/// CombatePage lo reemplaza por el resultado de [crear].
///
/// Las dinámicas finas del Reflejo se ajustarán cuando se planeen las
/// dinámicas de juego; los eventos que aplica vienen del encuentro del nivel.
class ReflejoJugador {
  ReflejoJugador._();

  /// Id centinela: un encuentro con este monstruo_id invoca al reflejo.
  static const String id = 'reflejo_jugador';

  // ---- Constantes de balance del reflejo (ajustar con playtesting) ----
  /// Vida = vidaBase del jugador × este factor: si el jugador compra vida
  /// en la futura tienda, su reflejo también se endurece.
  static const int factorVida = 8;

  /// Su ataque es el daño por rep del jugador: "te golpea con tu propia fuerza".
  static const double velocidadAtaque = 0.5;

  /// Esquiva como dinámica central ("no puedes engañarte a ti mismo").
  static const double esquive = 0.25;

  static const double regeneracion = 1.0;
  static const double critProb = 0.2;
  static const double critMult = 2.0;

  static bool esReflejo(String monstruoId) => monstruoId == id;

  static Monstruo crear(Usuario usuario) {
    final nombre = usuario.nombre.isNotEmpty ? usuario.nombre : 'Guerrero';
    return Monstruo(
      id: id,
      nombre: 'Reflejo de $nombre',
      descripcion:
          'Todo lo que eres, en tu contra. La última batalla siempre es contra uno mismo.',
      tier: MonstruoTier.leyenda,
      vida: usuario.vidaBase * factorVida,
      ataque: usuario.danioBase,
      velocidadAtaque: velocidadAtaque,
      // Tu propia experiencia lo protege: crece con tu nivel.
      defensa: max(0, usuario.nivelJugador ~/ 2),
      esquive: esquive,
      regeneracion: regeneracion,
      critProb: critProb,
      critMult: critMult,
      // Sin assets: la arena lo dibuja con el avatar del jugador.
      imagenPortada: '',
      animaciones: const {},
    );
  }
}
