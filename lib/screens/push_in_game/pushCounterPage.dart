import 'package:flutter/material.dart';

import '../../game/ejercicios/catalogo_ejercicios.dart';
import '../../game/ejercicios/ejercicio.dart';
import '../../services/grabador_poses.dart';
import '../../theme/app_theme.dart';
import '../combate/widgets/camara_ejercicio.dart';

/// Entrenamiento libre: cuenta repeticiones de cualquier ejercicio del
/// catálogo, sin combate ni recompensas. Útil para practicar la postura
/// frente a la cámara antes de entrar a un nivel.
class PushUpCounterPage extends StatefulWidget {
  const PushUpCounterPage({super.key});

  @override
  State<PushUpCounterPage> createState() => _PushUpCounterPageState();
}

class _PushUpCounterPageState extends State<PushUpCounterPage> {
  late Ejercicio _ejercicio = CatalogoEjercicios.crearPorId('push_up')!;
  int _contador = 0;
  final _grabador = GrabadorPoses();

  Future<void> _alternarGrabacion() async {
    if (!_grabador.grabando) {
      setState(() {
        _contador = 0;
        _ejercicio.reset();
        _grabador.iniciar();
      });
      return;
    }
    setState(_grabador.detener);
    final contadas = _contador;
    final campo = TextEditingController();
    final reales = await showDialog<int>(
      context: context,
      barrierDismissible: false,
      builder: (dialogo) => AlertDialog(
        title: const Text('¿Cuántas hiciste de verdad?'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text('La app contó $contadas. Se guardan los puntos del cuerpo, '
                'no el vídeo.'),
            TextField(
              controller: campo,
              autofocus: true,
              keyboardType: TextInputType.number,
              decoration:
                  const InputDecoration(labelText: 'Repeticiones completas'),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(dialogo).pop(),
            child: const Text('Descartar'),
          ),
          FilledButton(
            onPressed: () {
              final n = int.tryParse(campo.text.trim());
              if (n != null) Navigator.of(dialogo).pop(n);
            },
            child: const Text('Guardar'),
          ),
        ],
      ),
    );
    if (reales == null) return;
    var mensaje = 'Muestra guardada';
    try {
      await _grabador.guardar(
        ejercicio: _ejercicio.id,
        repsReales: reales,
        repsContadas: contadas,
      );
    } catch (e) {
      mensaje = 'No se pudo guardar: $e';
    }
    if (!mounted) return;
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(mensaje)));
  }

  void _cambiarEjercicio(String id) {
    final nuevo = CatalogoEjercicios.crearPorId(id);
    if (nuevo == null) return;
    setState(() {
      _ejercicio = nuevo;
      _contador = 0;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      // Fondo oscuro de página: detrás de la cámara (mientras carga / errorBuilder)
      // para que el contador blanco siga siendo legible en tema claro.
      backgroundColor: Colors.black,
      appBar: AppBar(
        title: const Text("Entrenamiento libre"),
        actions: [
          IconButton(
            tooltip: _grabador.grabando
                ? 'Terminar muestra'
                : 'Grabar muestra para mejorar el conteo',
            icon: Icon(_grabador.grabando
                ? Icons.stop_circle
                : Icons.fiber_manual_record),
            color: AppTheme.peligro,
            onPressed: _alternarGrabacion,
          ),
          Padding(
            padding: const EdgeInsets.only(right: 12),
            child: IconButton(
              tooltip: 'Reiniciar contador',
              icon: const Icon(Icons.refresh),
              color: AppTheme.celadon,
              style: IconButton.styleFrom(
                backgroundColor: AppTheme.celadon.withValues(alpha: 0.15),
                shape: const CircleBorder(),
                padding: const EdgeInsets.all(10),
              ),
              onPressed: () => setState(() {
                _contador = 0;
                _ejercicio.reset();
              }),
            ),
          ),
        ],
      ),
      body: Stack(
        fit: StackFit.expand,
        children: [
          CamaraEjercicio(
            ejercicio: _ejercicio,
            onPose: _grabador.agregar,
            onResultado: (r) {
              // En entrenamiento libre solo se cuentan las reps completas.
              if (r != ResultadoRep.fallida) setState(() => _contador++);
            },
          ),
          Center(
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 32, vertical: 24),
              decoration: BoxDecoration(
                color: Colors.black.withValues(alpha: 0.30),
                borderRadius: BorderRadius.circular(AppTheme.radio),
                border: Border(
                  bottom: BorderSide(color: AppTheme.celadon, width: 2),
                ),
              ),
              child: AnimatedDefaultTextStyle(
                duration: const Duration(milliseconds: 220),
                style: TextStyle(
                  fontSize: 80,
                  color: _contador == 0 ? Colors.white : AppTheme.celadon,
                  fontWeight: FontWeight.bold,
                ),
                child: Text("$_contador"),
              ),
            ),
          ),
          Positioned(
            left: 24,
            right: 24,
            bottom: 32,
            child: Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const SizedBox(height: 20),
                  SegmentedButton<String>(
                    style: SegmentedButton.styleFrom(
                      backgroundColor: Colors.black.withValues(alpha: 0.45),
                      // Texto sobre panel translúcido OSCURO sobre la cámara: claro.
                      foregroundColor: Colors.white70,
                      selectedBackgroundColor: AppTheme.primario,
                      selectedForegroundColor: Colors.white,
                      side: BorderSide(
                        color: AppTheme.celadon.withValues(alpha: 0.30),
                        width: 1,
                      ),
                    ),
                    segments: [
                      for (final info in CatalogoEjercicios.info)
                        ButtonSegment(value: info.id, label: Text(info.nombre)),
                    ],
                    selected: {_ejercicio.id},
                    onSelectionChanged: _grabador.grabando
                        ? null
                        : (seleccion) => _cambiarEjercicio(seleccion.first),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}
