import 'package:flutter/material.dart';

import '../../game/ejercicios/catalogo_ejercicios.dart';
import '../../models/bioma.dart';
import '../../models/encuentro_monstruo.dart';
import '../../models/enums.dart';
import '../../models/monstruo.dart';
import '../../models/musica.dart';
import '../../models/nivel.dart';
import '../../services/firestore_service.dart';
import 'widgets/encuentro_editor.dart';

class AdminNivelDetailPage extends StatefulWidget {
  final Nivel nivel;
  const AdminNivelDetailPage({super.key, required this.nivel});

  @override
  State<AdminNivelDetailPage> createState() => _AdminNivelDetailPageState();
}

class _AdminNivelDetailPageState extends State<AdminNivelDetailPage> {

  List<Bioma> biomas = [];
  List<Monstruo> monstruos = [];
  List<Musica> musicas = [];
  bool cargando = true;
  bool guardando = false;

  late TextEditingController nombreController;
  late TextEditingController descripcionController;
  late TextEditingController etapaController;
  late TextEditingController ordenController;
  late TextEditingController nivelMinimoController;
  late TextEditingController multVidaJugadorController;
  late TextEditingController multDanioJugadorController;
  late TextEditingController experienciaController;
  late TextEditingController monedasController;

  late String? biomaSeleccionado;
  late String? musicaOverride;
  late Set<String> _ejerciciosSeleccionados;
  late Set<EventoNivel> _eventosSeleccionados;
  late List<EncuentroMonstruo> _encuentros;
  late List<Key> _clavesEncuentro; // identidad estable al borrar del medio

  @override
  void initState() {
    super.initState();
    final n = widget.nivel;
    nombreController = TextEditingController(text: n.nombre);
    descripcionController = TextEditingController(text: n.descripcion);
    etapaController = TextEditingController(text: n.etapa);
    ordenController = TextEditingController(text: n.orden.toString());
    nivelMinimoController = TextEditingController(text: n.nivelMinimoJugador.toString());
    multVidaJugadorController = TextEditingController(text: n.multVidaJugador.toString());
    multDanioJugadorController = TextEditingController(text: n.multDanioJugador.toString());
    experienciaController = TextEditingController(text: n.experiencia.toString());
    monedasController = TextEditingController(text: n.monedas.toString());

    biomaSeleccionado = n.biomaId.isEmpty ? null : n.biomaId;
    musicaOverride = n.musicaIdOverride;
    _ejerciciosSeleccionados = n.ejerciciosCodigo.toSet();
    _eventosSeleccionados = n.eventos.toSet();
    _encuentros = List<EncuentroMonstruo>.from(n.encuentros);
    _clavesEncuentro = [for (final _ in _encuentros) UniqueKey()];

    cargarDatos();
  }

  Future<void> cargarDatos() async {
    final datos = await FirestoreService().obtenerDatosParaCrearNivel();
    if (!mounted) return;
    setState(() {
      biomas = datos['biomas'];
      monstruos = datos['monstruos'];
      musicas = datos['musicas'];
      cargando = false;
    });
  }

  void _agregarEncuentro() {
    if (monstruos.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("Crea al menos un monstruo primero")),
      );
      return;
    }
    setState(() {
      _encuentros.add(EncuentroMonstruo(monstruoId: monstruos.first.id));
      _clavesEncuentro.add(UniqueKey());
    });
  }

  Future<void> guardarCambios() async {
    setState(() => guardando = true);
    try {
      final actualizado = Nivel(
        id: widget.nivel.id,
        nombre: nombreController.text,
        descripcion: descripcionController.text,
        orden: int.tryParse(ordenController.text) ?? 0,
        etapa: etapaController.text,
        biomaId: biomaSeleccionado ?? widget.nivel.biomaId,
        musicaIdOverride: musicaOverride,
        ejerciciosCodigo: _ejerciciosSeleccionados.toList(),
        encuentros: List<EncuentroMonstruo>.from(_encuentros),
        multVidaJugador: double.tryParse(multVidaJugadorController.text) ?? 1.0,
        multDanioJugador: double.tryParse(multDanioJugadorController.text) ?? 1.0,
        eventos: _eventosSeleccionados.toList(),
        // Esta pantalla no edita las intensidades: conservarlas al guardar.
        eventosConfig: widget.nivel.eventosConfig,
        experiencia: int.tryParse(experienciaController.text) ?? 0,
        monedas: int.tryParse(monedasController.text) ?? 0,
        nivelMinimoJugador: int.tryParse(nivelMinimoController.text) ?? 0,
      );

      await FirestoreService().actualizarNivel(actualizado);

      if (!mounted) return;
      Navigator.pop(context);
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Error: $e")),
      );
    } finally {
      if (mounted) setState(() => guardando = false);
    }
  }

  Future<void> eliminar() async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (_) => AlertDialog(
        title: const Text("Eliminar nivel"),
        content: const Text("¿Seguro?"),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context, false), child: const Text("Cancelar")),
          TextButton(onPressed: () => Navigator.pop(context, true), child: const Text("Eliminar")),
        ],
      ),
    );
    if (ok != true) return;
    await FirestoreService().eliminarNivel(widget.nivel.id);
    if (!mounted) return;
    Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    if (cargando) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }

    return Scaffold(
      appBar: AppBar(
        title: const Text("Editar Nivel"),
        actions: [IconButton(icon: const Icon(Icons.delete), onPressed: eliminar)],
      ),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: ListView(
          children: [
            const _Titulo("Identificación"),
            TextField(controller: nombreController, decoration: const InputDecoration(labelText: "Nombre")),
            TextField(controller: descripcionController, decoration: const InputDecoration(labelText: "Descripción")),
            TextField(controller: etapaController, decoration: const InputDecoration(labelText: "Etapa")),
            TextField(
              controller: ordenController,
              keyboardType: TextInputType.number,
              decoration: const InputDecoration(labelText: "Orden"),
            ),
            TextField(
              controller: nivelMinimoController,
              keyboardType: TextInputType.number,
              decoration: const InputDecoration(labelText: "Nivel mínimo del jugador"),
            ),

            const _Titulo("Escenario"),
            DropdownButtonFormField<String>(
              initialValue: biomaSeleccionado,
              decoration: const InputDecoration(labelText: "Bioma"),
              items: biomas.map((b) {
                return DropdownMenuItem(value: b.id, child: Text("${b.nombre} · ${b.tier.etiqueta}"));
              }).toList(),
              onChanged: (v) => setState(() => biomaSeleccionado = v),
            ),
            const SizedBox(height: 8),
            DropdownButtonFormField<String?>(
              initialValue: musicaOverride,
              decoration: const InputDecoration(labelText: "Música (opcional)"),
              items: [
                const DropdownMenuItem<String?>(value: null, child: Text("(usar la del bioma)")),
                ...musicas.map((m) => DropdownMenuItem<String?>(value: m.id, child: Text(m.nombre))),
              ],
              onChanged: (v) => setState(() => musicaOverride = v),
            ),

            const _Titulo("Ejercicios requeridos"),
            Wrap(
              spacing: 8,
              children: CatalogoEjercicios.info.map((e) {
                final sel = _ejerciciosSeleccionados.contains(e.id);
                return FilterChip(
                  label: Text(e.nombre),
                  selected: sel,
                  onSelected: (v) {
                    setState(() {
                      if (v) {
                        _ejerciciosSeleccionados.add(e.id);
                      } else {
                        _ejerciciosSeleccionados.remove(e.id);
                      }
                    });
                  },
                );
              }).toList(),
            ),

            const _Titulo("Monstruos del nivel"),
            ...List.generate(_encuentros.length, (i) {
              return EncuentroEditor(
                key: _clavesEncuentro[i],
                encuentro: _encuentros[i],
                monstruos: monstruos,
                indice: i + 1,
                onChange: (nuevo) => setState(() => _encuentros[i] = nuevo),
                onRemove: () => setState(() {
                  _encuentros.removeAt(i);
                  _clavesEncuentro.removeAt(i);
                }),
              );
            }),
            const SizedBox(height: 8),
            ElevatedButton.icon(
              onPressed: _agregarEncuentro,
              icon: const Icon(Icons.add),
              label: const Text("Agregar monstruo al encuentro"),
            ),

            const _Titulo("Buffs del jugador"),
            TextField(
              controller: multVidaJugadorController,
              keyboardType: const TextInputType.numberWithOptions(decimal: true),
              decoration: const InputDecoration(labelText: "Mult. vida jugador"),
            ),
            TextField(
              controller: multDanioJugadorController,
              keyboardType: const TextInputType.numberWithOptions(decimal: true),
              decoration: const InputDecoration(labelText: "Mult. daño jugador"),
            ),

            const _Titulo("Eventos del escenario"),
            Column(
              children: EventoNivel.values.map((e) {
                final sel = _eventosSeleccionados.contains(e);
                return CheckboxListTile(
                  dense: true,
                  title: Text(e.etiqueta),
                  subtitle: Text(e.descripcion, style: const TextStyle(fontSize: 12)),
                  value: sel,
                  onChanged: (v) {
                    setState(() {
                      if (v == true) {
                        _eventosSeleccionados.add(e);
                      } else {
                        _eventosSeleccionados.remove(e);
                      }
                    });
                  },
                );
              }).toList(),
            ),

            const _Titulo("Recompensas"),
            TextField(
              controller: experienciaController,
              keyboardType: TextInputType.number,
              decoration: const InputDecoration(labelText: "Experiencia"),
            ),
            TextField(
              controller: monedasController,
              keyboardType: TextInputType.number,
              decoration: const InputDecoration(labelText: "Monedas"),
            ),

            const SizedBox(height: 30),
            ElevatedButton(
              onPressed: guardando ? null : guardarCambios,
              child: guardando
                  ? const CircularProgressIndicator(color: Colors.white)
                  : const Text("Guardar cambios"),
            ),
          ],
        ),
      ),
    );
  }

  @override
  void dispose() {
    nombreController.dispose();
    descripcionController.dispose();
    etapaController.dispose();
    ordenController.dispose();
    nivelMinimoController.dispose();
    multVidaJugadorController.dispose();
    multDanioJugadorController.dispose();
    experienciaController.dispose();
    monedasController.dispose();
    super.dispose();
  }
}

class _Titulo extends StatelessWidget {
  final String texto;
  const _Titulo(this.texto);

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(top: 24, bottom: 8),
      child: Text(texto, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
    );
  }
}
