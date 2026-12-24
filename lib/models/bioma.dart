import 'enums.dart';

class Bioma {

  final String id;
  final String nombre;
  final String descripcion;
  final String gifUrl;
  final String musicaId;
  final int orden;
  final String color;
  final BiomaTier tier;
  final List<String> monstruosSugeridosIds;

  Bioma({
    required this.id,
    required this.nombre,
    required this.descripcion,
    required this.gifUrl,
    required this.musicaId,
    required this.orden,
    required this.color,
    this.tier = BiomaTier.inicial,
    this.monstruosSugeridosIds = const [],
  });

  Map<String, dynamic> toMap() {
    return {
      "nombre": nombre,
      "descripcion": descripcion,
      "gif_url": gifUrl,
      "musica_id": musicaId,
      "orden": orden,
      "color": color,
      "tier": tier.toValue(),
      "monstruos_sugeridos_ids": monstruosSugeridosIds,
    };
  }

  factory Bioma.fromMap(String id, Map<String, dynamic> map) {
    return Bioma(
      id: id,
      nombre: map["nombre"] ?? "",
      descripcion: map["descripcion"] ?? "",
      gifUrl: map["gif_url"] ?? "",
      // Fallback a "musica_url" para compatibilidad con docs creados antes del rename.
      musicaId: map["musica_id"] ?? map["musica_url"] ?? "",
      orden: map["orden"] ?? 0,
      color: map["color"] ?? "#FFFFFF",
      tier: BiomaTier.fromValue(map["tier"]),
      monstruosSugeridosIds: ((map["monstruos_sugeridos_ids"] as List?) ?? const [])
          .map((e) => e.toString())
          .toList(),
    );
  }

}
