import 'package:flutter/material.dart';
import 'package:uuid/uuid.dart';

import '../../game/ejercicios/catalogo_ejercicios.dart';
import '../../models/bioma.dart';
import '../../models/encuentro_monstruo.dart';
import '../../models/enums.dart';
import '../../models/monstruo.dart';
import '../../models/musica.dart';
import '../../models/nivel.dart';
import '../../services/firestore_service.dart';
import 'widgets/encuentro_editor.dart';

class CrearNivelView extends StatefulWidget {
  const CrearNivelView({super.key});

  @override
  State<CrearNivelView> createState() => _CrearNivelViewState();
}

class _CrearNivelViewState extends State<CrearNivelView> {

  // Datos cargados
  List<Bioma> biomas = [];
  List<Monstruo> monstruos = [];
  List<Musica> musicas = [];
  bool cargando = true;
  bool guardando = false;

  // Form
  final nombreController = TextEditingController();
  final descripcionController = TextEditingController();
  final etapaController = TextEditingController();
  final ordenController = TextEditingController(text: '0');
  final nivelMinimoController = TextEditingController(text: '0');

  final multVidaJugadorController = TextEditingController(text: '1.0');
  final multDanioJugadorController = TextEditingController(text: '1.0');
  final experienciaController = TextEditingController(text: '0');
  final monedasController = TextEditingController(text: '0');

  String? biomaSeleccionado;
  String? musicaOverride; // null = usa la del bioma
  final Set<String> _ejerciciosSeleccionados = {};
  final Set<EventoNivel> _eventosSeleccionados = {};
  final List<EncuentroMonstruo> _encuentros = [];
  final List<Key> _clavesEncuentro = []; // identidad estable al borrar del medio

  @override
  void initState() {
    super.initState();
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

  Future<void> guardarNivel() async {
    if (biomaSeleccionado == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("Selecciona un bioma")),
      );
      return;
    }
    if (_encuentros.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("Agrega al menos un encuentro")),
      );
      return;
    }
    if (_ejerciciosSeleccionados.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("Selecciona al menos un ejercicio")),
      );
      return;
    }

    setState(() => guardando = true);

    try {
      final nivel = Nivel(
        id: const Uuid().v4(),
        nombre: nombreController.text,
        descripcion: descripcionController.text,
        orden: int.tryParse(ordenController.text) ?? 0,
        etapa: etapaController.text,
        biomaId: biomaSeleccionado!,
        musicaIdOverride: musicaOverride,
        ejerciciosCodigo: _ejerciciosSeleccionados.toList(),
        encuentros: List<EncuentroMonstruo>.from(_encuentros),
        multVidaJugador: double.tryParse(multVidaJugadorController.text) ?? 1.0,
        multDanioJugador: double.tryParse(multDanioJugadorController.text) ?? 1.0,
        eventos: _eventosSeleccionados.toList(),
        experiencia: int.tryParse(experienciaController.text) ?? 0,
        monedas: int.tryParse(monedasController.text) ?? 0,
        nivelMinimoJugador: int.tryParse(nivelMinimoController.text) ?? 0,
      );

      await FirestoreService().crearNivel(nivel);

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

  @override
  Widget build(BuildContext context) {
    if (cargando) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }

    return Scaffold(
      appBar: AppBar(title: const Text("Crear Nivel")),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: ListView(
          children: [
            // ----- Identificación -----
            const _Titulo("Identificación"),
            TextField(controller: nombreController, decoration: const InputDecoration(labelText: "Nombre")),
            TextField(controller: descripcionController, decoration: const InputDecoration(labelText: "Descripción")),
            TextField(controller: etapaController, decoration: const InputDecoration(labelText: "Etapa (ej: Saga del Volcán)")),
            TextField(
              controller: ordenController,
              keyboardType: TextInputType.number,
              decoration: const InputDecoration(labelText: "Orden de progresión"),
            ),
            TextField(
              controller: nivelMinimoController,
              keyboardType: TextInputType.number,
              decoration: const InputDecoration(labelText: "Nivel mínimo del jugador"),
            ),

            // ----- Bioma + música -----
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
              decoration: const InputDecoration(labelText: "Música (opcional, sobrescribe la del bioma)"),
              items: [
                const DropdownMenuItem<String?>(value: null, child: Text("(usar la del bioma)")),
                ...musicas.map((m) => DropdownMenuItem<String?>(value: m.id, child: Text(m.nombre))),
              ],
              onChanged: (v) => setState(() => musicaOverride = v),
            ),

            // ----- Ejercicios -----
            const _Titulo("Ejercicios requeridos"),
            const Text("Vienen del catálogo en código. Para añadir más hay que escribir lógica de detección.",
                style: TextStyle(fontSize: 12, color: Colors.grey)),
            const SizedBox(height: 8),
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

            // ----- Encuentros -----
            const _Titulo("Monstruos del nivel"),
            ...List.generate(_encuentros.length, (i) {
              return EncuentroEditor(
                key: _clavesEncuentro[i],
                encuentro: _encuentros[i],
                monstruos: monstruos,
                indice: i + 1,
                onChange: (nuevo) {
                  setState(() => _encuentros[i] = nuevo);
                },
                onRemove: () {
                  setState(() {
                    _encuentros.removeAt(i);
                    _clavesEncuentro.removeAt(i);
                  });
                },
              );
            }),
            const SizedBox(height: 8),
            ElevatedButton.icon(
              onPressed: _agregarEncuentro,
              icon: const Icon(Icons.add),
              label: const Text("Agregar monstruo al encuentro"),
            ),

            // ----- Buffs jugador -----
            const _Titulo("Buffs del jugador en el nivel"),
            const Text("1.0 = sin cambio. >1 fortalece, <1 debilita.",
                style: TextStyle(fontSize: 12, color: Colors.grey)),
            const SizedBox(height: 8),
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

            // ----- Eventos del nivel -----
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

            // ----- Recompensas -----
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
              onPressed: guardando ? null : guardarNivel,
              child: guardando
                  ? const CircularProgressIndicator(color: Colors.white)
                  : const Text("Crear Nivel"),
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
