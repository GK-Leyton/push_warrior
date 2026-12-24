import 'package:flutter/material.dart';

import '../../models/usuario.dart';
import '../../services/firestore_service.dart';
import '../../theme/app_theme.dart';
import '../../utils/avatar_partes.dart';
import '../../widgets/avatar_modular.dart';

/// Creador del guerrero o la guerrera. Devuelve true si se guardó.
class EditorGuerreroPage extends StatefulWidget {
  final Usuario usuario;

  const EditorGuerreroPage({super.key, required this.usuario});

  @override
  State<EditorGuerreroPage> createState() => _EditorGuerreroPageState();
}

class _EditorGuerreroPageState extends State<EditorGuerreroPage> {
  late final Map<String, String> _partes =
      AvatarPartes.completar(widget.usuario.avatarPartes);
  late final Map<String, String> _tintes = {
    ...AvatarPartes.tintesDefault,
    ...widget.usuario.avatarTintes,
  };
  String _slot = AvatarPartes.partes.keys.first;
  int _ataques = 0;
  bool _reflejo = false;

  void _elegir(String id) => setState(() {
        _partes[_slot] = id;
        if (_slot == 'genero') _partes.addAll(AvatarPartes.aspectoInicial(id));
        if (_slot == 'arma') _ataques++; // que se vea cómo pelea con ella
      });

  void _guardar() {
    final u = widget.usuario;
    u.avatarPartes = Map.of(_partes);
    u.avatarTintes = Map.of(_tintes);
    // Solo los campos del personaje, y sin esperar: sin conexión queda en cola.
    final mensajero = ScaffoldMessenger.of(context);
    FirestoreService().actualizarCamposUsuario(u.uid, {
      'avatar_partes': u.avatarPartes,
      'avatar_tintes': u.avatarTintes,
    }).catchError((Object e) {
      mensajero.showSnackBar(
        const SnackBar(content: Text('No se pudo guardar tu personaje.')),
      );
    });
    Navigator.of(context).pop(true);
  }

  @override
  Widget build(BuildContext context) {
    final slots = AvatarPartes.slotsDe(_partes);
    return Scaffold(
      backgroundColor: AppTheme.fondo,
      appBar: AppBar(
        title: Text(_partes['genero'] == 'guerrera'
            ? 'Crea tu guerrera'
            : 'Crea tu guerrero'),
      ),
      body: SafeArea(
        child: Column(
          children: [
            Expanded(flex: 5, child: _vista()),
            Expanded(
              flex: 5,
              child: ListView(
                padding: const EdgeInsets.fromLTRB(20, 12, 20, 16),
                children: [
                  SingleChildScrollView(
                    scrollDirection: Axis.horizontal,
                    child: Row(
                      children: [
                        for (final s in slots)
                          Padding(
                            padding: const EdgeInsets.only(right: 8),
                            child: ChoiceChip(
                              label: Text(AvatarPartes.etiquetaSlot[s] ?? s),
                              selected: _slot == s,
                              onSelected: (_) => setState(() => _slot = s),
                            ),
                          ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 12),
                  Wrap(
                    spacing: 8,
                    runSpacing: 4,
                    children: [
                      for (final id in AvatarPartes.partes[_slot]!)
                        ChoiceChip(
                          label: Text(AvatarPartes.etiquetaOpcion(id)),
                          selected: _partes[_slot] == id,
                          onSelected: (_) => _elegir(id),
                        ),
                    ],
                  ),
                  const SizedBox(height: 8),
                  for (final t in AvatarPartes.paleta.entries)
                    _colores(t.key, t.value),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 8, 20, 12),
              child: SizedBox(
                width: double.infinity,
                child: FilledButton(
                  onPressed: _guardar,
                  child: const Text('Guardar'),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _vista() {
    return Container(
      width: double.infinity,
      margin: const EdgeInsets.symmetric(horizontal: 20),
      clipBehavior: Clip.antiAlias,
      decoration: BoxDecoration(
        color: _reflejo ? const Color(0xFF1B1420) : AppTheme.celadon,
        borderRadius: BorderRadius.circular(AppTheme.radio),
      ),
      child: Stack(
        children: [
          Positioned.fill(
            child: AvatarModular(
              partes: _partes,
              tintes: _tintes,
              derrotados: widget.usuario.enemigosDerrotados ?? 0,
              reflejo: _reflejo,
              accion: _ataques == 0
                  ? AccionGuerrero.reposo
                  : AccionGuerrero.ataque,
              version: _ataques,
            ),
          ),
          Positioned(
            left: 8,
            bottom: 8,
            child: IconButton.filled(
              tooltip: 'Atacar',
              onPressed: () => setState(() => _ataques++),
              icon: const Icon(Icons.bolt),
            ),
          ),
          Positioned(
            right: 8,
            bottom: 8,
            child: IconButton.filled(
              tooltip: _reflejo ? 'Ver personaje' : 'Ver su Reflejo',
              onPressed: () => setState(() => _reflejo = !_reflejo),
              icon: Icon(_reflejo ? Icons.person : Icons.dark_mode),
            ),
          ),
        ],
      ),
    );
  }

  Widget _colores(String clave, List<String> opciones) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Padding(
          padding: const EdgeInsets.only(top: 12, bottom: 4),
          child: Text(
            AvatarPartes.etiquetaTinte[clave] ?? clave,
            style: const TextStyle(
                color: AppTheme.texto, fontWeight: FontWeight.w600),
          ),
        ),
        Wrap(
          children: [
            // El color guardado puede no estar en la paleta: se ofrece igual.
            for (final hex in {...opciones, _tintes[clave]!})
              Semantics(
                button: true,
                selected: _tintes[clave] == hex,
                label: '${AvatarPartes.etiquetaTinte[clave]} $hex',
                child: InkResponse(
                  radius: 22,
                  onTap: () => setState(() => _tintes[clave] = hex),
                  child: Padding(
                    padding: const EdgeInsets.all(5),
                    child: Container(
                      width: 34,
                      height: 34,
                      decoration: BoxDecoration(
                        color: AvatarPartes.color(hex),
                        shape: BoxShape.circle,
                        border: _tintes[clave] == hex
                            ? Border.all(color: AppTheme.primario, width: 4)
                            : Border.all(
                                color: AppTheme.jade.withValues(alpha: 0.4)),
                      ),
                    ),
                  ),
                ),
              ),
          ],
        ),
      ],
    );
  }
}
