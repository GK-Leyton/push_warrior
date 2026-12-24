import 'package:flutter/material.dart';

/// Catálogo del personaje del jugador: qué partes y colores puede elegir.
///
/// Los ids coinciden con las piezas de `assets/guerrero`, que se generan con
/// `herramientas/enemigos/guerrero.py`. No cambiarlos: están guardados en el
/// perfil de cada jugador.
class AvatarPartes {
  AvatarPartes._();

  /// Opciones por parte, en el orden del editor. La primera es la inicial.
  static const Map<String, List<String>> partes = {
    'genero': ['guerrero', 'guerrera'],
    'cuerpo': ['atletico', 'robusto', 'esbelto'],
    'cabello': [
      'corto', 'rizado', 'largo', 'cresta', 'recogido', 'rapado', 'trenza',
      'coleta',
    ],
    'ojos': ['normales', 'rasgados', 'grandes', 'furiosos'],
    'cejas': ['rectas', 'pobladas', 'finas'],
    'boca': ['neutra', 'sonrisa', 'seria', 'grunido'],
    'vello': ['ninguno', 'barba', 'candado', 'bigote'],
    'cabeza': ['ninguno', 'casco', 'corona', 'bandana', 'capucha'],
    'torso': ['armadura', 'chaleco', 'camiseta', 'tunica', 'descubierto'],
    'manos': ['guantes', 'punos', 'garras', 'vendas'],
    'piernas': ['pantalon', 'botas', 'short', 'falda'],
    'arma': ['espada', 'hacha', 'baculo', 'escudo', 'arco', 'punos'],
  };

  static const Map<String, String> etiquetaSlot = {
    'genero': 'Personaje', 'cuerpo': 'Cuerpo', 'piernas': 'Piernas',
    'torso': 'Torso', 'manos': 'Manos', 'cabello': 'Cabello', 'ojos': 'Ojos',
    'cejas': 'Cejas', 'boca': 'Boca', 'vello': 'Vello facial',
    'cabeza': 'Tocado', 'arma': 'Arma',
  };

  static const Map<String, String> _etiquetaOpcion = {
    'atletico': 'Atlético', 'tunica': 'Túnica', 'pantalon': 'Pantalón',
    'botas': 'Grebas', 'short': 'Pantaloneta', 'falda': 'Faldón',
    'grunido': 'Gruñido', 'baculo': 'Báculo', 'punos': 'Puños',
    'coleta': 'Cola alta',
  };

  static String etiquetaOpcion(String id) =>
      _etiquetaOpcion[id] ?? '${id[0].toUpperCase()}${id.substring(1)}';

  /// Partes que se pueden elegir: la guerrera no lleva vello facial.
  static List<String> slotsDe(Map<String, String> elegidas) => [
        for (final s in partes.keys)
          if (s != 'vello' || elegidas['genero'] != 'guerrera') s,
      ];

  /// Al cambiar de personaje, un peinado y unas cejas que le van bien.
  static Map<String, String> aspectoInicial(String genero) =>
      genero == 'guerrera'
          ? const {'genero': 'guerrera', 'cabello': 'largo', 'cejas': 'finas'}
          : const {'genero': 'guerrero', 'cabello': 'corto', 'cejas': 'rectas'};

  /// Colores elegibles (clave → color inicial).
  static const Map<String, String> tintesDefault = {
    'piel': '#E0AC69',
    'cabello': '#3B2A1E',
    'ojos': '#FFC107',
    'principal': '#7C4DFF',
    'secundario': '#455A64',
  };

  static const Map<String, String> etiquetaTinte = {
    'piel': 'Piel', 'cabello': 'Cabello', 'ojos': 'Ojos y energía',
    'principal': 'Ropa principal', 'secundario': 'Ropa secundaria',
  };

  static const _ropa = [
    '#7C4DFF', '#E53935', '#4CAF50', '#FFC107', '#03A9F4', '#FF7043',
    '#26A69A', '#9C27B0', '#D4AF37', '#455A64', '#ECEFF1', '#0B0B0B', '#5B3A29',
  ];

  /// Colores ofrecidos para cada tinte.
  static const Map<String, List<String>> paleta = {
    'piel': ['#FFDBAC', '#E0AC69', '#C68642', '#8D5524', '#5B3A29'],
    'cabello': [
      '#0B0B0B', '#3B2A1E', '#8A4B22', '#D4AF37', '#ECEFF1', '#E53935',
      '#03A9F4', '#9C27B0', '#4CAF50',
    ],
    'ojos': [
      '#FFC107', '#FF7043', '#E53935', '#4CAF50', '#26E0C0', '#03A9F4',
      '#9C4DFF', '#FF4DB8',
    ],
    'principal': _ropa,
    'secundario': _ropa,
  };

  static Map<String, String> partesDefault() =>
      {for (final e in partes.entries) e.key: e.value.first};

  /// Rellena lo que falte o ya no exista en un perfil guardado.
  static Map<String, String> completar(Map<String, String> elegidas) => {
        for (final e in partes.entries)
          e.key: e.value.contains(elegidas[e.key])
              ? elegidas[e.key]!
              : e.value.first,
      };

  static Color color(String hex, {Color porDefecto = const Color(0xFF7C4DFF)}) {
    if (hex.length != 7 || !hex.startsWith('#')) return porDefecto;
    final v = int.tryParse(hex.substring(1), radix: 16);
    return v == null ? porDefecto : Color(0xFF000000 | v);
  }
}
