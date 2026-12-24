class Musica {

  final String id;
  final String nombre;
  final String url;

  Musica({
    required this.id,
    required this.nombre,
    required this.url,
  });

  Map<String, dynamic> toMap() {
    return {
      "nombre": nombre,
      "url": url,
    };
  }

  factory Musica.fromMap(String id, Map<String, dynamic> map) {
    return Musica(
      id: id,
      nombre: map["nombre"] ?? "",
      url: map["url"] ?? "",
    );
  }

}