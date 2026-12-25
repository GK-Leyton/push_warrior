import 'package:flutter/material.dart';

import '../../../theme/app_theme.dart';
import '../../../utils/esfuerzo.dart';
import '../../../utils/racha_pasos.dart';

/// Pide el objetivo diario. null si se cancela.
Future<int?> pedirObjetivo(
  BuildContext context, {
  required int? actual,
  required int sugerido,
}) => showDialog<int>(
  context: context,
  builder: (_) => _ObjetivoDialog(actual: actual, sugerido: sugerido),
);

class _ObjetivoDialog extends StatefulWidget {
  final int? actual;
  final int sugerido;
  const _ObjetivoDialog({required this.actual, required this.sugerido});

  @override
  State<_ObjetivoDialog> createState() => _ObjetivoDialogState();
}

class _ObjetivoDialogState extends State<_ObjetivoDialog> {
  late int _meta = widget.actual ?? widget.sugerido;

  void _sumar(int n) => setState(
    () => _meta = (_meta + n).clamp(Objetivos.minimo, Objetivos.maximo),
  );

  @override
  Widget build(BuildContext context) {
    final opciones = {widget.sugerido, 3000, 5000, 8000, 10000}.toList()..sort();
    return AlertDialog(
      title: const Text('Tu objetivo diario'),
      content: SingleChildScrollView(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              'Elige uno que puedas cumplir casi todos los días. Te sugerimos '
              '${miles(widget.sugerido)}.',
            ),
            const SizedBox(height: 16),
            Row(
              children: [
                IconButton.filledTonal(
                  tooltip: 'Menos',
                  onPressed: _meta > Objetivos.minimo
                      ? () => _sumar(-Objetivos.paso)
                      : null,
                  icon: const Icon(Icons.remove),
                ),
                Expanded(
                  child: Column(
                    children: [
                      FittedBox(
                        child: Text(
                          miles(_meta),
                          style: const TextStyle(
                            color: AppTheme.texto,
                            fontSize: 34,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ),
                      const Text(
                        'pasos',
                        style: TextStyle(color: AppTheme.jade),
                      ),
                    ],
                  ),
                ),
                IconButton.filledTonal(
                  tooltip: 'Más',
                  onPressed: _meta < Objetivos.maximo
                      ? () => _sumar(Objetivos.paso)
                      : null,
                  icon: const Icon(Icons.add),
                ),
              ],
            ),
            const SizedBox(height: 16),
            Wrap(
              spacing: 8,
              runSpacing: 4,
              alignment: WrapAlignment.center,
              children: [
                for (final n in opciones)
                  ChoiceChip(
                    showCheckmark: false,
                    label: Text(miles(n)),
                    selected: _meta == n,
                    onSelected: (_) => setState(() => _meta = n),
                  ),
              ],
            ),
            if (widget.actual != null && _meta > widget.actual!) ...[
              const SizedBox(height: 12),
              const Text(
                'Como lo subes, empieza mañana: hoy sigue valiendo el anterior.',
                textAlign: TextAlign.center,
                style: TextStyle(color: AppTheme.jade, fontSize: 13),
              ),
            ],
          ],
        ),
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: const Text('Cancelar'),
        ),
        FilledButton(
          onPressed: () => Navigator.pop(context, _meta),
          child: const Text('Guardar'),
        ),
      ],
    );
  }
}

/// Las reglas de la racha, en corto.
Future<void> explicarRacha(BuildContext context) => showDialog<void>(
  context: context,
  builder: (c) => AlertDialog(
    title: const Text('Cómo funciona tu racha'),
    content: const SingleChildScrollView(
      child: Text(
        '• Cada día que cumples el objetivo suma uno.\n\n'
        '• Si llegas al menos a la mitad, la racha se mantiene.\n\n'
        '• Si no llegas, se usa un día de descanso y la racha también se '
        'mantiene. Empiezas con uno y ganas otro cada '
        '${RachaPasos.cadaDescanso} días cumplidos, hasta '
        '${RachaPasos.maxDescansos}.\n\n'
        '• Sin descansos, la racha baja a la mitad. Nunca se borra de golpe, y '
        'tu mejor racha queda guardada.\n\n'
        '• Los días con el contador apagado no cuentan.',
      ),
    ),
    actions: [
      TextButton(onPressed: () => Navigator.pop(c), child: const Text('Entendido')),
    ],
  ),
);
