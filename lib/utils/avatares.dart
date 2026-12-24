import 'package:flutter/material.dart';

/// Catálogo de avatares personalizables: el jugador combina un ícono y un
/// color de fondo. Se guarda en `usuarios/{uid}` como `avatar_icono` (clave
/// del mapa) y `avatar_color` (#RRGGBB). Sin assets externos: cero descargas
/// y cero problemas de privacidad (no se suben fotos a un repo público).
class Avatares {
  Avatares._();

  static const Map<String, IconData> iconos = {
    'guerrero': Icons.sports_martial_arts,
    'pesa': Icons.fitness_center,
    'rayo': Icons.bolt,
    'fuego': Icons.local_fire_department,
    'estrella': Icons.star,
    'trofeo': Icons.emoji_events,
    'escudo': Icons.shield,
    'corazon': Icons.favorite,
    'diamante': Icons.diamond,
    'cohete': Icons.rocket_launch,
    'mascota': Icons.pets,
    'control': Icons.sports_esports,
  };

  static const List<String> colores = [
    '#7C4DFF', // violeta (primario)
    '#E53935', // rojo
    '#4CAF50', // verde
    '#FFC107', // ámbar
    '#03A9F4', // azul
    '#FF7043', // naranja
    '#9C27B0', // púrpura
    '#26A69A', // teal
  ];

  static IconData icono(String clave) => iconos[clave] ?? Icons.person;

  static Color color(String hex, {Color porDefecto = const Color(0xFF7C4DFF)}) {
    if (hex.length != 7 || !hex.startsWith('#')) return porDefecto;
    final valor = int.tryParse(hex.substring(1), radix: 16);
    if (valor == null) return porDefecto;
    return Color(0xFF000000 | valor);
  }
}
