import 'dart:io';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:flutter_colorpicker/flutter_colorpicker.dart';
import 'package:uuid/uuid.dart';

import '../../models/bioma.dart';
import '../../models/enums.dart';
import '../../models/monstruo.dart';
import '../../models/musica.dart';
import '../../services/firestore_service.dart';
import '../../services/github_storage_service.dart';
import '../../utils/asset_defaults.dart';
import '../../utils/safe_picker.dart';

class CrearBiomaView extends StatefulWidget {
  const CrearBiomaView({super.key});

  @override
  State<CrearBiomaView> createState() => _CrearBiomaViewState();
}

class _CrearBiomaViewState extends State<CrearBiomaView> {

  List<Musica> musicas = [];
  List<Monstruo> monstruos = [];

  Musica? musicaSeleccionada;
  BiomaTier _tier = BiomaTier.inicial;
  final Set<String> _monstruosSugeridos = {};

  final nombreController = TextEditingController();
  final descripcionController = TextEditingController();
  final ordenController = TextEditingController(text: '0');

  final picker = ImagePicker();
  File? gifSeleccionado;
  Color colorSeleccionado = Colors.green;

  bool cargando = false;

  @override
  void initState() {
    super.initState();
    cargarDatos();
  }

  Future<void> cargarDatos() async {
    musicas = await FirestoreService().obtenerMusicas();
    monstruos = await FirestoreService().obtenerMonstruos();
    if (mounted) setState(() {});
  }

  Future<void> seleccionarGif() async {
    final XFile? file = await SafePicker.run(
      () => picker.pickImage(source: ImageSource.gallery),
    );
    if (file != null) {
      setState(() => gifSeleccionado = File(file.path));
    }
  }

  Future<void> seleccionarColor() async {
    showDialog(
      context: context,
      builder: (_) => AlertDialog(
        title: const Text("Seleccionar color"),
        content: BlockPicker(
          pickerColor: colorSeleccionado,
          onColorChanged: (color) {
            setState(() => colorSeleccionado = color);
            Navigator.pop(context);
          },
        ),
      ),
    );
  }

  Future<void> guardarBioma() async {
    if (musicaSeleccionada == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("Debes seleccionar una música")),
      );
      return;
    }

    setState(() => cargando = true);

    try {
      final id = const Uuid().v4();

      // Si no se subió GIF propio, usar el placeholder del repo de assets.
      String gifUrl = AssetDefaults.biomaGif;
      if (gifSeleccionado != null) {
        final github = GithubStorageService();
        gifUrl = await github.subirArchivo(gifSeleccionado!, "biomas/$id.gif");
      }

      final bioma = Bioma(
        id: id,
        nombre: nombreController.text,
        descripcion: descripcionController.text,
        gifUrl: gifUrl,
        orden: int.tryParse(ordenController.text) ?? 0,
        color: "#${colorSeleccionado.toARGB32().toRadixString(16).substring(2)}",
        musicaId: musicaSeleccionada!.id,
        tier: _tier,
        monstruosSugeridosIds: _monstruosSugeridos.toList(),
      );

      await FirestoreService().crearBioma(bioma);

      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("Bioma creado")),
      );
      Navigator.pop(context);
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Error: $e")),
      );
    } finally {
      if (mounted) setState(() => cargando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Crear Bioma")),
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
            const SizedBox(height: 4),
            const Text(
              "Etiqueta informativa para filtrar al armar niveles. No restringe nada.",
              style: TextStyle(fontSize: 12, color: Colors.grey),
            ),
            const SizedBox(height: 8),
            if (monstruos.isEmpty)
              const Text("(no hay monstruos creados)")
            else
              Wrap(
                spacing: 8,
                runSpacing: 4,
                children: monstruos.map((m) {
                  final selected = _monstruosSugeridos.contains(m.id);
                  return FilterChip(
                    label: Text("${m.nombre} · ${m.tier.etiqueta}"),
                    selected: selected,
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
            ElevatedButton(
              onPressed: seleccionarGif,
              child: const Text("Seleccionar GIF (opcional)"),
            ),
            const SizedBox(height: 8),
            if (gifSeleccionado != null)
              Image.file(gifSeleccionado!, height: 150)
            else
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    "Sin GIF: se usará el placeholder por defecto",
                    style: TextStyle(fontSize: 12, color: Colors.grey),
                  ),
                  const SizedBox(height: 4),
                  Image.network(
                    AssetDefaults.biomaGif,
                    height: 150,
                    errorBuilder: (_, _, _) => Container(
                      height: 150,
                      color: Colors.grey[300],
                      alignment: Alignment.center,
                      child: const Text("(placeholder no encontrado en repo)"),
                    ),
                  ),
                ],
              ),

            const SizedBox(height: 16),
            ElevatedButton(onPressed: seleccionarColor, child: const Text("Seleccionar color")),
            const SizedBox(height: 8),
            Container(
              height: 40,
              decoration: BoxDecoration(
                color: colorSeleccionado,
                borderRadius: BorderRadius.circular(5),
              ),
            ),

            const SizedBox(height: 24),
            ElevatedButton(
              onPressed: cargando ? null : guardarBioma,
              child: cargando
                  ? const CircularProgressIndicator(color: Colors.white)
                  : const Text("Crear Bioma"),
            ),
          ],
        ),
      ),
    );
  }
}
