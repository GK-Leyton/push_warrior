import 'package:flutter/material.dart';

/// Catálogo del AVATAR MODULAR (paper-doll por capas), de CUERPO COMPLETO con
/// rasgos granulares: el jugador elige cuerpo, piernas, torso, manos, cabello,
/// ojos, cejas, boca, vello facial, tocado y arma, más sus colores.
///
/// Cada parte es un PNG en el CDN de GitHub, dibujado sobre un LIENZO FIJO
/// cuadrado (512×512), personaje centrado y pies en una línea base común — así
/// todas las capas calzan al apilarse, sin offsets. Las partes recolorables se
/// entregan en BLANCO/escala de grises y se tiñen en runtime (ColorFilter).
///
/// Spec de assets para el artista:
///   `avatares/<slot>/<id>.png`   (512×512, fondo transparente, parte en blanco)
///   z-order = [ordenZ]; ids esperados por slot = [partes].
///   Los rasgos de cara (ojos/cejas/boca) van dibujados sobre la cabeza del
///   lienzo (cara mirando al frente, centrada arriba).
///
/// Mientras [assetsDisponibles] sea false, el avatar se dibuja con un placeholder
/// PROCEDURAL (siluetas) que el mismo widget reemplaza por los PNG al subirlos.
class AvatarPartes {
  AvatarPartes._();

  static const String _base =
      'https://raw.githubusercontent.com/GK-Leyton/push_warrior_assets/main/avatares';

  /// Poner en true cuando los PNG de partes estén subidos al CDN.
  static const bool assetsDisponibles = false;

  /// Slots en orden de apilado (abajo → arriba).
  static const List<String> ordenZ = [
    'cuerpo', 'piernas', 'torso', 'manos',
    'cabello', 'ojos', 'cejas', 'boca', 'vello', 'cabeza', 'arma',
  ];

  /// Opciones (ids) por slot. El primero de cada lista es el valor por defecto.
  static const Map<String, List<String>> partes = {
    'cuerpo':  ['atletico', 'robusto', 'esbelto'],
    'piernas': ['pantalon', 'botas', 'short', 'falda'],
    'torso':   ['armadura', 'chaleco', 'camiseta', 'tunica', 'descubierto'],
    'manos':   ['guantes', 'punos', 'garras', 'vendas'],
    'cabello': ['corto', 'rizado', 'largo', 'cresta', 'recogido', 'rapado'],
    'ojos':    ['normales', 'rasgados', 'grandes', 'furiosos'],
    'cejas':   ['rectas', 'pobladas', 'finas'],
    'boca':    ['neutra', 'sonrisa', 'seria', 'grunido'],
    'vello':   ['ninguno', 'barba', 'candado', 'bigote'],
    'cabeza':  ['ninguno', 'casco', 'corona', 'bandana', 'capucha'],
    'arma':    ['espada', 'hacha', 'baculo', 'escudo', 'arco', 'punos'],
  };

  /// Qué color usa cada slot: una clave de tinte elegible, 'metal' (fijo) o un
  /// hex literal '#RRGGBB' (color fijo, p. ej. la boca).
  static const Map<String, String> tinteDeSlot = {
    'cuerpo': 'piel',
    'piernas': 'secundario',
    'torso': 'principal',
    'manos': 'secundario',
    'cabello': 'cabello',
    'ojos': 'ojos',
    'cejas': 'cabello',
    'boca': '#6B2B2B',
    'vello': 'cabello',
    'cabeza': 'principal',
    'arma': 'metal',
  };

  /// Tintes elegibles por el jugador (clave → color por defecto en hex).
  static const Map<String, String> tintesDefault = {
    'piel': '#E0AC69',
    'cabello': '#3B2A1E',
    'ojos': '#5B3A29',
    'principal': '#7C4DFF',
    'secundario': '#455A64',
  };

  /// Color fijo del metal (arma); no es elegible.
  static const Color metal = Color(0xFFB0BEC5);

  static const Map<String, String> etiquetaSlot = {
    'cuerpo': 'Cuerpo', 'piernas': 'Piernas', 'torso': 'Torso', 'manos': 'Manos',
    'cabello': 'Cabello', 'ojos': 'Ojos', 'cejas': 'Cejas', 'boca': 'Boca',
    'vello': 'Vello facial', 'cabeza': 'Tocado', 'arma': 'Arma',
  };

  static const Map<String, String> etiquetaTinte = {
    'piel': 'Piel', 'cabello': 'Cabello', 'ojos': 'Ojos',
    'principal': 'Ropa principal', 'secundario': 'Ropa secundaria',
  };

  /// Paleta ofrecida en el selector de color.
  static const List<String> paleta = [
    '#E0AC69', '#C68642', '#8D5524', '#FFDBAC', '#3B2A1E', '#0B0B0B',
    '#7C4DFF', '#E53935', '#4CAF50', '#FFC107', '#03A9F4', '#FF7043',
    '#9C27B0', '#26A69A', '#455A64', '#ECEFF1', '#D4AF37', '#5B3A29',
  ];

  /// Partes por defecto (avatar inicial coherente).
  static Map<String, String> partesDefault() => {
        for (final slot in ordenZ) slot: partes[slot]!.first,
      };

  static String url(String slot, String parteId) => '$_base/$slot/$parteId.png';

  static Color color(String hex, {Color porDefecto = const Color(0xFF7C4DFF)}) {
    if (hex.length != 7 || !hex.startsWith('#')) return porDefecto;
    final v = int.tryParse(hex.substring(1), radix: 16);
    return v == null ? porDefecto : Color(0xFF000000 | v);
  }

  /// Color resuelto para un slot dados los tintes del jugador.
  static Color colorDeSlot(String slot, Map<String, String> tintes) {
    final clave = tinteDeSlot[slot];
    if (clave == null) return metal;
    if (clave == 'metal') return metal;
    if (clave.startsWith('#')) return color(clave);
    final hex = tintes[clave] ?? tintesDefault[clave] ?? '#7C4DFF';
    return color(hex);
  }
}
