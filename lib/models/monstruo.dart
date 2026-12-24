import 'enums.dart';

class Monstruo {
  final String id;
  final String nombre;
  final String descripcion;
  final MonstruoTier tier;

  // Stats base
  final int vida;
  final int ataque;
  final double velocidadAtaque; // ataques por segundo
  final int defensa;
  final double esquive;          // 0.0–1.0
  final double regeneracion;     // HP por segundo
  final double critProb;         // 0.0–1.0
  final double critMult;         // multiplicador de crítico

  final String imagenPortada;
  final Map<String, String> animaciones;
  // claves esperadas: idle, attack, damage, death

  Monstruo({
    required this.id,
    required this.nombre,
    required this.descripcion,
    this.tier = MonstruoTier.general,
    required this.vida,
    required this.ataque,
    this.velocidadAtaque = 1.0,
    this.defensa = 0,
    this.esquive = 0.0,
    this.regeneracion = 0.0,
    this.critProb = 0.0,
    this.critMult = 1.5,
    required this.imagenPortada,
    required this.animaciones,
  });

  Map<String, dynamic> toMap() {
    return {
      'nombre': nombre,
      'descripcion': descripcion,
      'tier': tier.toValue(),
      'vida': vida,
      'ataque': ataque,
      'velocidad_ataque': velocidadAtaque,
      'defensa': defensa,
      'esquive': esquive,
      'regeneracion': regeneracion,
      'crit_prob': critProb,
      'crit_mult': critMult,
      'imagen_portada': imagenPortada,
      'animaciones': animaciones,
    };
  }

  factory Monstruo.fromMap(String id, Map<String, dynamic> map) {
    return Monstruo(
      id: id,
      nombre: map['nombre'] ?? '',
      descripcion: map['descripcion'] ?? '',
      tier: MonstruoTier.fromValue(map['tier']),
      vida: map['vida'] ?? 0,
      ataque: map['ataque'] ?? 0,
      velocidadAtaque: (map['velocidad_ataque'] ?? 1.0).toDouble(),
      defensa: map['defensa'] ?? 0,
      esquive: (map['esquive'] ?? 0.0).toDouble(),
      regeneracion: (map['regeneracion'] ?? 0.0).toDouble(),
      critProb: (map['crit_prob'] ?? 0.0).toDouble(),
      critMult: (map['crit_mult'] ?? 1.5).toDouble(),
      // Fallback al key viejo "imagenPortada" para docs creados antes del rename.
      imagenPortada: map['imagen_portada'] ?? map['imagenPortada'] ?? '',
      animaciones: Map<String, String>.from(map['animaciones'] ?? const {}),
    );
  }
}
