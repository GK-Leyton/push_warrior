class Dialogo {
  String id;
  String nivelId;
  int orden;
  String personaje;
  String texto;
  String? emocion;
  String? imagenAvatar;

  Dialogo({
    required this.id,
    required this.nivelId,
    required this.orden,
    required this.personaje,
    required this.texto,
    this.emocion,
    this.imagenAvatar,
  });

  Map<String, dynamic> toMap() {
    return {
      'nivel_id': nivelId,
      'orden': orden,
      'personaje': personaje,
      'texto': texto,
      'emocion': emocion,
      'imagen_avatar': imagenAvatar,
    };
  }

  factory Dialogo.fromMap(String id, Map<String, dynamic> map) {
    return Dialogo(
      id: id,
      nivelId: map['nivel_id'],
      orden: map['orden'],
      personaje: map['personaje'],
      texto: map['texto'],
      emocion: map['emocion'],
      imagenAvatar: map['imagen_avatar'],
    );
  }
}