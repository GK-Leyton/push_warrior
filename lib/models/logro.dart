import 'package:cloud_firestore/cloud_firestore.dart';

/// Definición de un logro disponible en el juego.
/// Colección top-level: logros/{logroId}
class Logro {
  final String id;
  final String nombre;
  final String descripcion;
  final String iconoUrl;
  final String condicion; // expresión/clave que evalúa el motor de logros

  Logro({
    required this.id,
    required this.nombre,
    required this.descripcion,
    required this.iconoUrl,
    required this.condicion,
  });

  Map<String, dynamic> toMap() {
    return {
      'nombre': nombre,
      'descripcion': descripcion,
      'icono_url': iconoUrl,
      'condicion': condicion,
    };
  }

  factory Logro.fromMap(String id, Map<String, dynamic> map) {
    return Logro(
      id: id,
      nombre: map['nombre'] ?? '',
      descripcion: map['descripcion'] ?? '',
      iconoUrl: map['icono_url'] ?? '',
      condicion: map['condicion'] ?? '',
    );
  }
}

/// Registro de un logro obtenido por un usuario.
/// Subcolección: usuarios/{uid}/logros_obtenidos/{logroId}
class LogroObtenido {
  final String logroId;
  final Timestamp fechaObtenido;

  LogroObtenido({
    required this.logroId,
    required this.fechaObtenido,
  });

  Map<String, dynamic> toMap() {
    return {
      'fecha_obtenido': fechaObtenido,
    };
  }

  factory LogroObtenido.fromMap(String logroId, Map<String, dynamic> map) {
    return LogroObtenido(
      logroId: logroId,
      fechaObtenido: map['fecha_obtenido'] ?? Timestamp.now(),
    );
  }
}
