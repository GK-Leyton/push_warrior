import 'dart:convert';
import 'dart:io';

import 'package:google_mlkit_pose_detection/google_mlkit_pose_detection.dart';
import 'package:path_provider/path_provider.dart';

/// Graba los puntos del cuerpo de una serie (NO vídeo ni imágenes) junto a las
/// repeticiones que el jugador dice haber hecho. Con esas muestras se ajustan
/// los umbrales y se puede entrenar un modelo de conteo propio.
class GrabadorPoses {
  final List<String> _lineas = [];
  DateTime? _inicio;

  bool get grabando => _inicio != null;
  bool get vacio => _lineas.isEmpty;

  void iniciar() {
    _lineas.clear();
    _inicio = DateTime.now();
  }

  void agregar(Pose pose, DateTime instante) {
    final inicio = _inicio;
    if (inicio == null) return;
    double r(double v) => double.parse(v.toStringAsFixed(3));
    _lineas.add(jsonEncode({
      't': instante.difference(inicio).inMilliseconds,
      'p': {
        for (final l in pose.landmarks.values)
          l.type.name: [r(l.x), r(l.y), r(l.z), r(l.likelihood)],
      },
    }));
  }

  void detener() => _inicio = null;

  Future<File> guardar({
    required String ejercicio,
    required int repsReales,
    required int repsContadas,
  }) async {
    final base = await getApplicationDocumentsDirectory();
    final carpeta = Directory('${base.path}/muestras');
    await carpeta.create(recursive: true);
    final id = DateTime.now().millisecondsSinceEpoch;
    final archivo = File('${carpeta.path}/${ejercicio}_$id.jsonl');
    await archivo.writeAsString([
      jsonEncode({
        'ejercicio': ejercicio,
        'reps_reales': repsReales,
        'reps_contadas': repsContadas,
      }),
      ..._lineas,
    ].join('\n'));
    _lineas.clear();
    return archivo;
  }
}
