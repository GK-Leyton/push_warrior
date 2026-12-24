import 'dart:io';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';

import '../../models/bioma.dart';
import '../../models/enums.dart';
import '../../models/monstruo.dart';
import '../../models/musica.dart';
import '../../services/firestore_service.dart';
import '../../services/github_storage_service.dart';
import '../../utils/safe_picker.dart';

class AdminBiomaDetailPage extends StatefulWidget {
  final Bioma bioma;
  const AdminBiomaDetailPage({super.key, required this.bioma});

  @override
  State<AdminBiomaDetailPage> createState() => _AdminBiomaDetailPageState();
}

class _AdminBiomaDetailPageState extends State<AdminBiomaDetailPage> {

  List<Musica> musicas = [];
  List<Monstruo> monstruos = [];
  Musica? musicaSeleccionada;

  late BiomaTier _tier;
  late Set<String> _monstruosSugeridos;

  final nombreController = TextEditingController();
  final descripcionController = TextEditingController();
  final ordenController = TextEditingController();

  final picker = ImagePicker();
  File? gifSeleccionado;
  Color colorSeleccionado = Colors.green;

  bool cargando = true;
  bool guardando = false;

  @override
  void initState() {
    super.initState();
    _tier = widget.bioma.tier;
    _monstruosSugeridos = widget.bioma.monstruosSugeridosIds.toSet();
    inicializar();
  }

  Future<void> inicializar() async {
    musicas = await FirestoreService().obtenerMusicas();
    monstruos = await FirestoreService().obtenerMonstruos();

    final b = widget.bioma;
    nombreController.text = b.nombre;
    descripcionController.text = b.descripcion;
    ordenController.text = b.orden.toString();

    final hex = b.color.startsWith('#') ? b.color.substring(1) : b.color;
    colorSeleccionado = Color(int.parse('0xff$hex'));

    musicaSeleccionada = musicas.where((m) => m.id == b.musicaId).cast<Musica?>().firstOrNull;

    if (mounted) setState(() => cargando = false);
  }

  Future<void> seleccionarGif() async {
    final file = await SafePicker.run(
      () => picker.pickImage(source: ImageSource.gallery),
    );
    if (file != null) {
      setState(() => gifSeleccionado = File(file.path));
    }
  }

  Future<void> actualizarBioma() async {
    setState(() => guardando = true);
    try {
      String gifUrl = widget.bioma.gifUrl;
      if (gifSeleccionado != null) {
        final github = GithubStorageService();
        gifUrl = await github.subirArchivo(gifSeleccionado!, "biomas/${widget.bioma.id}.gif");
      }

      final actualizado = Bioma(
        id: widget.bioma.id,
        nombre: nombreController.text,
        descripcion: descripcionController.text,
        gifUrl: gifUrl,
        orden: int.tryParse(ordenController.text) ?? widget.bioma.orden,
        color: "#${colorSeleccionado.toARGB32().toRadixString(16).substring(2)}",
        musicaId: musicaSeleccionada?.id ?? widget.bioma.musicaId,
        tier: _tier,
        monstruosSugeridosIds: _monstruosSugeridos.toList(),
      );

      await FirestoreService().actualizarBioma(actualizado);

      if (!mounted) return;
      Navigator.pop(context);
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text("Error: $e")));
    } finally {
      if (mounted) setState(() => guardando = false);
    }
  }

  Future<void> eliminar() async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (_) => AlertDialog(
        title: const Text("Eliminar bioma"),
        content: const Text("¿Seguro? Niveles que lo referencien quedarán huérfanos."),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context, false), child: const Text("Cancelar")),
          TextButton(onPressed: () => Navigator.pop(context, true), child: const Text("Eliminar")),
        ],
      ),
    );
    if (ok != true) return;
    await FirestoreService().eliminarBioma(widget.bioma.id);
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
        title: const Text("Editar Bioma"),
        actions: [IconButton(icon: const Icon(Icons.delete), onPressed: eliminar)],
      ),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: ListView(
          children: [
            TextField(controller: nombreController, decoration: const InputDecoration(labelText: "Nombre")),
            const SizedBox(height: 8),
            TextField(controller: descripcionController, decoration: const InputDecoration(labelText: "Descripción")),
            const SizedBox(height: 8),
            TextField(
              controller: ordenController,
              keyboardType: TextInputType.number,
              decoration: const InputDecoration(labelText: "Orden"),
            ),

            const SizedBox(height: 16),
            DropdownButtonFormField<BiomaTier>(
              initialValue: _tier,
              decoration: const InputDecoration(labelText: "Tier"),
              items: BiomaTier.values.map((t) {
                return DropdownMenuItem(value: t, child: Text(t.etiqueta));
              }).toList(),
              onChanged: (v) {
                if (v != null) setState(() => _tier = v);
              },
            ),

            const SizedBox(height: 16),
            DropdownButtonFormField<Musica>(
              initialValue: musicaSeleccionada,
              decoration: const InputDecoration(labelText: "Música"),
              items: musicas.map((m) {
                return DropdownMenuItem(value: m, child: Text(m.nombre));
              }).toList(),
              onChanged: (v) => setState(() => musicaSeleccionada = v),
            ),

            const SizedBox(height: 24),
            const Text("Monstruos sugeridos del bioma", style: TextStyle(fontWeight: FontWeight.bold)),
            const SizedBox(height: 8),
            if (monstruos.isEmpty)
              const Text("(no hay monstruos creados)")
            else
              Wrap(
                spacing: 8,
                runSpacing: 4,
                children: monstruos.map((m) {
                  final sel = _monstruosSugeridos.contains(m.id);
                  return FilterChip(
                    label: Text("${m.nombre} · ${m.tier.etiqueta}"),
                    selected: sel,
                    onSelected: (v) {
                      setState(() {
                        if (v) {
                          _monstruosSugeridos.add(m.id);
                        } else {
                          _monstruosSugeridos.remove(m.id);
                        }
                      });
                    },
                  );
                }).toList(),
              ),

            const SizedBox(height: 24),
            ElevatedButton(onPressed: seleccionarGif, child: const Text("Cambiar GIF")),
            const SizedBox(height: 8),
            if (gifSeleccionado != null)
              Image.file(gifSeleccionado!, height: 150)
            else
              Image.network(widget.bioma.gifUrl, height: 150),

            const SizedBox(height: 24),
            ElevatedButton(
              onPressed: guardando ? null : actualizarBioma,
              child: guardando
                  ? const CircularProgressIndicator(color: Colors.white)
                  : const Text("Actualizar Bioma"),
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
    ordenController.dispose();
    super.dispose();
  }
}
