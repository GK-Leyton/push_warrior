import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../../utils/esfuerzo.dart';

/// Pide altura y peso. null si se cancela.
Future<Cuerpo?> pedirCuerpo(BuildContext context, Cuerpo? actual) =>
    showDialog<Cuerpo>(
        context: context, builder: (_) => _CuerpoDialog(actual: actual));

class _CuerpoDialog extends StatefulWidget {
  final Cuerpo? actual;

  const _CuerpoDialog({this.actual});

  @override
  State<_CuerpoDialog> createState() => _CuerpoDialogState();
}

class _CuerpoDialogState extends State<_CuerpoDialog> {
  final _form = GlobalKey<FormState>();
  late final _altura =
      TextEditingController(text: widget.actual?.alturaCm.toString());
  late final _peso = TextEditingController(
      text: widget.actual?.pesoKg
          .toString()
          .replaceFirst(RegExp(r'\.0$'), '')
          .replaceAll('.', ','));

  @override
  void dispose() {
    _altura.dispose();
    _peso.dispose();
    super.dispose();
  }

  static double? _numero(String? s) =>
      double.tryParse((s ?? '').trim().replaceAll(',', '.'));

  String? _revisar(String? s, int min, int max, String unidad) {
    final n = _numero(s);
    return n == null || n < min || n > max ? 'Entre $min y $max $unidad' : null;
  }

  void _guardar() {
    if (!_form.currentState!.validate()) return;
    Navigator.pop(context,
        Cuerpo(_numero(_altura.text)!.round(), _numero(_peso.text)!));
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('Tu altura y peso'),
      content: SingleChildScrollView(
        child: Form(
          key: _form,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text('Sirven para estimar la distancia y las calorías. '
                  'Se guardan solo en este teléfono.'),
              const SizedBox(height: 16),
              TextFormField(
                controller: _altura,
                autofocus: true,
                keyboardType: TextInputType.number,
                inputFormatters: [FilteringTextInputFormatter.digitsOnly],
                textInputAction: TextInputAction.next,
                decoration: const InputDecoration(
                    labelText: 'Altura', suffixText: 'cm', hintText: '170'),
                validator: (s) =>
                    _revisar(s, Cuerpo.alturaMin, Cuerpo.alturaMax, 'cm'),
              ),
              const SizedBox(height: 12),
              TextFormField(
                controller: _peso,
                keyboardType:
                    const TextInputType.numberWithOptions(decimal: true),
                inputFormatters: [
                  FilteringTextInputFormatter.allow(RegExp(r'[0-9.,]')),
                ],
                onFieldSubmitted: (_) => _guardar(),
                decoration: const InputDecoration(
                    labelText: 'Peso', suffixText: 'kg', hintText: '70'),
                validator: (s) =>
                    _revisar(s, Cuerpo.pesoMin, Cuerpo.pesoMax, 'kg'),
              ),
            ],
          ),
        ),
      ),
      actions: [
        TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Cancelar')),
        FilledButton(onPressed: _guardar, child: const Text('Guardar')),
      ],
    );
  }
}
