import 'package:flutter/material.dart';

import '../../../theme/app_theme.dart';
import '../../../utils/esfuerzo.dart';

/// Pasos, kilómetros y calorías, lado a lado.
class DatosPasos extends StatelessWidget {
  final int pasos;

  /// null si aún no se conocen la altura y el peso.
  final Cuerpo? cuerpo;
  final VoidCallback alPedirCuerpo;

  const DatosPasos({
    super.key,
    required this.pasos,
    required this.cuerpo,
    required this.alPedirCuerpo,
  });

  @override
  Widget build(BuildContext context) {
    final c = cuerpo;
    return Column(
      children: [
        Row(
          children: [
            _dato(Icons.directions_walk, miles(pasos), 'pasos'),
            const SizedBox(width: 8),
            _dato(Icons.route, c == null ? '—' : textoKm(c.km(pasos)), 'km'),
            const SizedBox(width: 8),
            _dato(Icons.local_fire_department,
                c == null ? '—' : miles(c.kcal(pasos).round()), 'kcal'),
          ],
        ),
        if (c == null)
          TextButton(
            onPressed: alPedirCuerpo,
            child: const Text('Pon tu altura y peso para ver km y calorías'),
          ),
      ],
    );
  }

  Widget _dato(IconData icono, String valor, String unidad) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 6),
        decoration: BoxDecoration(
          color: AppTheme.superficie,
          borderRadius: BorderRadius.circular(AppTheme.radio),
        ),
        child: Column(
          children: [
            Icon(icono, color: AppTheme.primario, size: 22),
            const SizedBox(height: 4),
            FittedBox(
              child: Text(valor,
                  style: const TextStyle(
                      color: AppTheme.texto,
                      fontSize: 22,
                      fontWeight: FontWeight.bold)),
            ),
            Text(unidad, style: const TextStyle(color: AppTheme.jade)),
          ],
        ),
      ),
    );
  }
}
