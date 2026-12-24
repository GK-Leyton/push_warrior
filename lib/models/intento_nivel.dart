import 'package:cloud_firestore/cloud_firestore.dart';

/// Registro de un intento (run) de un nivel por parte de un usuario.
/// Vive como subcolección: usuarios/{uid}/intentos_nivel/{intentoId}
class IntentoNivel {
  final String id;
  final String nivelId;
  final Timestamp fecha;
  final int duracionSegundos;
  final int aciertos;
  final int desaciertos;
  final int perfectos;
  final bool victoria;

  IntentoNivel({
    required this.id,
    required this.nivelId,
    required this.fecha,
    required this.duracionSegundos,
    required this.aciertos,
    required this.desaciertos,
    required this.perfectos,
    required this.victoria,
  });

  Map<String, dynamic> toMap() {
    return {
      'nivel_id': nivelId,
      'fecha': fecha,
      'duracion_segundos': duracionSegundos,
      'aciertos': aciertos,
      'desaciertos': desaciertos,
      'perfectos': perfectos,
      'victoria': victoria,
    };
  }

  factory IntentoNivel.fromMap(String id, Map<String, dynamic> map) {
    return IntentoNivel(
      id: id,
      nivelId: map['nivel_id'] ?? '',
      fecha: map['fecha'] ?? Timestamp.now(),
      duracionSegundos: map['duracion_segundos'] ?? 0,
      aciertos: map['aciertos'] ?? 0,
      desaciertos: map['desaciertos'] ?? 0,
      perfectos: map['perfectos'] ?? 0,
      victoria: map['victoria'] ?? false,
    );
  }
}
