import 'package:flutter/material.dart';

import '../../../models/encuentro_monstruo.dart';
import '../../../models/enums.dart';
import '../../../models/monstruo.dart';

/// Editor de un único [EncuentroMonstruo] dentro de la pantalla de crear/editar nivel.
/// Mantiene su propio estado para los multiplicadores numéricos (controllers de texto)
/// y notifica al padre vía [onChange] con el encuentro actualizado.
class EncuentroEditor extends StatefulWidget {
  final EncuentroMonstruo encuentro;
  final List<Monstruo> monstruos;
  final int indice;
  final ValueChanged<EncuentroMonstruo> onChange;
  final VoidCallback onRemove;

  const EncuentroEditor({
    super.key,
    required this.encuentro,
    required this.monstruos,
    required this.indice,
    required this.onChange,
    required this.onRemove,
  });

  @override
  State<EncuentroEditor> createState() => _EncuentroEditorState();
}

class _EncuentroEditorState extends State<EncuentroEditor> {
  late TextEditingController _multVida;
  late TextEditingController _multAtaque;
  late TextEditingController _multVel;
  late TextEditingController _multDef;
  late TextEditingController _bonusEsq;
  late TextEditingController _bonusReg;

  @override
  void initState() {
    super.initState();
    final e = widget.encuentro;
    _multVida = TextEditingController(text: e.multVida.toString());
    _multAtaque = TextEditingController(text: e.multAtaque.toString());
    _multVel = TextEditingController(text: e.multVelocidadAtaque.toString());
    _multDef = TextEditingController(text: e.multDefensa.toString());
    _bonusEsq = TextEditingController(text: e.bonusEsquive.toString());
    _bonusReg = TextEditingController(text: e.bonusRegeneracion.toString());
  }

  void _emitir({String? monstruoId, List<EventoMonstruo>? eventos}) {
    widget.onChange(widget.encuentro.copyWith(
      monstruoId: monstruoId,
      multVida: double.tryParse(_multVida.text),
      multAtaque: double.tryParse(_multAtaque.text),
      multVelocidadAtaque: double.tryParse(_multVel.text),
      multDefensa: double.tryParse(_multDef.text),
      bonusEsquive: double.tryParse(_bonusEsq.text),
      bonusRegeneracion: double.tryParse(_bonusReg.text),
      eventos: eventos,
    ));
  }

  @override
  Widget build(BuildContext context) {
    final encuentro = widget.encuentro;

    return Card(
      margin: const EdgeInsets.symmetric(vertical: 8),
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Text("Encuentro ${widget.indice}",
                    style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 15)),
                const Spacer(),
                IconButton(
                  icon: const Icon(Icons.delete, color: Colors.red),
                  onPressed: widget.onRemove,
                ),
              ],
            ),

            DropdownButtonFormField<String>(
              initialValue: encuentro.monstruoId.isEmpty ? null : encuentro.monstruoId,
              decoration: const InputDecoration(labelText: "Monstruo"),
              items: widget.monstruos.map((m) {
                return DropdownMenuItem(
                  value: m.id,
                  child: Text("${m.nombre} · ${m.tier.etiqueta}"),
                );
              }).toList(),
              onChanged: (v) {
                if (v != null) _emitir(monstruoId: v);
              },
            ),

            const SizedBox(height: 12),
            const Text("Multiplicadores (1.0 = sin cambio)",
                style: TextStyle(fontSize: 12, color: Colors.grey)),
            _campoNumerico("Mult. vida", _multVida),
            _campoNumerico("Mult. ataque", _multAtaque),
            _campoNumerico("Mult. velocidad ataque", _multVel),
            _campoNumerico("Mult. defensa", _multDef),

            const SizedBox(height: 8),
            const Text("Bonus aditivos sobre stats base",
                style: TextStyle(fontSize: 12, color: Colors.grey)),
            _campoNumerico("Bonus esquive (+)", _bonusEsq),
            _campoNumerico("Bonus regeneración (+)", _bonusReg),

            const SizedBox(height: 12),
            const Text("Eventos del monstruo en este encuentro",
                style: TextStyle(fontSize: 12, color: Colors.grey)),
            Wrap(
              spacing: 6,
              runSpacing: 4,
              children: EventoMonstruo.values.map((ev) {
                final sel = encuentro.eventos.contains(ev);
                return FilterChip(
                  label: Text(ev.etiqueta),
                  selected: sel,
                  tooltip: ev.descripcion,
                  onSelected: (v) {
                    final nuevos = List<EventoMonstruo>.from(encuentro.eventos);
                    if (v) {
                      if (!nuevos.contains(ev)) nuevos.add(ev);
                    } else {
                      nuevos.remove(ev);
                    }
                    _emitir(eventos: nuevos);
                  },
                );
              }).toList(),
            ),
          ],
        ),
      ),
    );
  }

  Widget _campoNumerico(String label, TextEditingController controller) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: TextField(
        controller: controller,
        keyboardType: const TextInputType.numberWithOptions(decimal: true),
        decoration: InputDecoration(labelText: label, isDense: true),
        onChanged: (_) => _emitir(),
      ),
    );
  }

  @override
  void dispose() {
    _multVida.dispose();
    _multAtaque.dispose();
    _multVel.dispose();
    _multDef.dispose();
    _bonusEsq.dispose();
    _bonusReg.dispose();
    super.dispose();
  }
}
