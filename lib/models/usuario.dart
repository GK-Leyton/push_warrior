import 'package:cloud_firestore/cloud_firestore.dart';

enum Rol {
  jugador,
  admin;

  String toValue() => name;

  // Acepta el nombre del enum ('jugador'/'admin') y los strings legacy "0"/"1".
  static Rol fromValue(dynamic value) {
    if (value == null) return Rol.jugador;
    final str = value.toString();
    if (str == 'admin' || str == '1') return Rol.admin;
    return Rol.jugador;
  }
}

// ------------------ Usuario ------------------
class Usuario {
  String uid;
  String nombre;
  String correo;
  Timestamp fechaCreacion;
  Timestamp? fechaInhabilitacion;
  String nivelActualId;
  Rol rol;

  // ---- Progresión y economía ----
  /// Nivel de progresión del jugador (1+). Se deriva de [experiencia]
  /// con ProgresionService.nivelPorXp; se persiste para poder consultarlo
  /// sin recalcular (gating de niveles, rankings futuros).
  int nivelJugador;

  /// XP total acumulada (nunca baja).
  int experiencia;

  /// Moneda blanda del juego.
  int monedas;

  /// HP base del jugador en combate (antes de multVidaJugador del nivel).
  int vidaBase;

  /// Daño base por repetición (antes de multDanioJugador del nivel).
  int danioBase;

  /// Días calendario seguidos con al menos un entrenamiento.
  int racha;

  /// Último día que completó un combate/entrenamiento (para la racha).
  Timestamp? ultimoEntrenamiento;

  /// Enemigos vencidos en combate y caminando: hacen más fornido al personaje.
  /// null = aún no se ha contado (lo resuelve CrecimientoService).
  int? enemigosDerrotados;

  // ---- Avatar viejo (ícono + color): ya no se usa, se conserva el dato ----
  String avatarIcono;

  String avatarColor;

  // ---- Avatar MODULAR por capas (ver lib/utils/avatar_partes.dart) ----
  /// Parte elegida por slot → id. Vacío = el guerrero inicial.
  Map<String, String> avatarPartes;

  /// Tintes elegidos: {piel, principal, secundario} → hex (#RRGGBB).
  Map<String, String> avatarTintes;

  Usuario({
    required this.uid,
    required this.nombre,
    required this.correo,
    required this.fechaCreacion,
    this.fechaInhabilitacion,
    required this.nivelActualId,
    required this.rol,
    this.nivelJugador = 1,
    this.experiencia = 0,
    this.monedas = 0,
    this.vidaBase = 100,
    this.danioBase = 10,
    this.racha = 0,
    this.ultimoEntrenamiento,
    this.enemigosDerrotados,
    this.avatarIcono = '',
    this.avatarColor = '',
    Map<String, String>? avatarPartes,
    Map<String, String>? avatarTintes,
  })  : avatarPartes = avatarPartes ?? {},
        avatarTintes = avatarTintes ?? {};

  Map<String, dynamic> toMap() {
    return {
      'nombre': nombre,
      'correo': correo,
      'fecha_creacion': fechaCreacion,
      'fecha_inhabilitacion': fechaInhabilitacion,
      'nivel_actual_id': nivelActualId,
      'rol': rol.toValue(),
      'nivel_jugador': nivelJugador,
      'experiencia': experiencia,
      'monedas': monedas,
      'vida_base': vidaBase,
      'danio_base': danioBase,
      'racha': racha,
      'ultimo_entrenamiento': ultimoEntrenamiento,
      'enemigos_derrotados': ?enemigosDerrotados,
      'avatar_icono': avatarIcono,
      'avatar_color': avatarColor,
      'avatar_partes': avatarPartes,
      'avatar_tintes': avatarTintes,
    };
  }

  factory Usuario.fromMap(String uid, Map<String, dynamic> map) {
    return Usuario(
      uid: uid,
      nombre: map['nombre'] ?? '',
      correo: map['correo'] ?? '',
      fechaCreacion: map['fecha_creacion'] ?? Timestamp.now(),
      fechaInhabilitacion: map['fecha_inhabilitacion'],
      nivelActualId: map['nivel_actual_id'] ?? '',
      rol: Rol.fromValue(map['rol']),
      nivelJugador: map['nivel_jugador'] ?? 1,
      experiencia: map['experiencia'] ?? 0,
      monedas: map['monedas'] ?? 0,
      vidaBase: map['vida_base'] ?? 100,
      danioBase: map['danio_base'] ?? 10,
      racha: map['racha'] ?? 0,
      ultimoEntrenamiento: map['ultimo_entrenamiento'],
      enemigosDerrotados: (map['enemigos_derrotados'] as num?)?.toInt(),
      avatarIcono: map['avatar_icono'] ?? '',
      avatarColor: map['avatar_color'] ?? '',
      avatarPartes: (map['avatar_partes'] as Map?)
          ?.map((k, v) => MapEntry(k.toString(), v.toString())),
      avatarTintes: (map['avatar_tintes'] as Map?)
          ?.map((k, v) => MapEntry(k.toString(), v.toString())),
    );
  }
}
