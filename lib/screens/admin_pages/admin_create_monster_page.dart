import 'dart:io';

import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:file_picker/file_picker.dart';
import 'package:uuid/uuid.dart';

import 'package:push_warrior/models/enums.dart';
import 'package:push_warrior/models/monstruo.dart';
import 'package:push_warrior/services/firestore_service.dart';
import 'package:push_warrior/services/github_storage_service.dart';
import 'package:push_warrior/utils/asset_defaults.dart';
import 'package:push_warrior/utils/safe_picker.dart';

class AdminCreateMonsterPage extends StatefulWidget {
  const AdminCreateMonsterPage({super.key});

  @override
  State<AdminCreateMonsterPage> createState() => _AdminCreateMonsterPageState();
}

class _AdminCreateMonsterPageState extends State<AdminCreateMonsterPage> {

  final _formKey = GlobalKey<FormState>();

  final _nombreController = TextEditingController();
  final _descripcionController = TextEditingController();

  // Stats base
  final _vidaController = TextEditingController(text: '100');
  final _ataqueController = TextEditingController(text: '10');
  final _velocidadAtaqueController = TextEditingController(text: '1.0');
  final _defensaController = TextEditingController(text: '0');
  final _esquiveController = TextEditingController(text: '0.0');
  final _regeneracionController = TextEditingController(text: '0.0');
  final _critProbController = TextEditingController(text: '0.0');
  final _critMultController = TextEditingController(text: '1.5');

  MonstruoTier _tier = MonstruoTier.general;

  final FirestoreService _firestoreService = FirestoreService();
  final GithubStorageService _storageService = GithubStorageService();

  final ImagePicker _picker = ImagePicker();

  File? portada;
  File? idleGif;
  File? attackGif;
  File? damageGif;
  File? deathGif;

  bool _guardando = false;

  Future<void> seleccionarPortada() async {
    final XFile? image = await SafePicker.run(
      () => _picker.pickImage(source: ImageSource.gallery),
    );
    if (image != null) {
      setState(() => portada = File(image.path));
    }
  }

  Future<void> seleccionarAnimacion(Function(File) onSelected) async {
    final result = await SafePicker.run(
      () => FilePicker.platform.pickFiles(allowMultiple: false),
    );
    if (result != null && result.files.single.path != null) {
      setState(() => onSelected(File(result.files.single.path!)));
    }
  }

  Future<void> _crearMonstruo() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() => _guardando = true);

    try {
      final monstruoId = const Uuid().v4();

      final nombreCarpeta = _nombreController.text
          .toLowerCase()
          .replaceAll(' ', '_')
          .replaceAll(RegExp(r'[^a-z0-9_]'), '');

      // Cada asset es opcional: si no se subió uno, se usa el placeholder.
      final portadaUrl = portada != null
          ? await _storageService.subirArchivo(portada!, "monstruos/$nombreCarpeta/portada.png")
          : AssetDefaults.monstruoPortada;
      final idleUrl = idleGif != null
          ? await _storageService.subirArchivo(idleGif!, "monstruos/$nombreCarpeta/animaciones/idle.gif")
          : AssetDefaults.monstruoIdle;
      final attackUrl = attackGif != null
          ? await _storageService.subirArchivo(attackGif!, "monstruos/$nombreCarpeta/animaciones/attack.gif")
          : AssetDefaults.monstruoAttack;
      final damageUrl = damageGif != null
          ? await _storageService.subirArchivo(damageGif!, "monstruos/$nombreCarpeta/animaciones/damage.gif")
          : AssetDefaults.monstruoDamage;
      final deathUrl = deathGif != null
          ? await _storageService.subirArchivo(deathGif!, "monstruos/$nombreCarpeta/animaciones/death.gif")
          : AssetDefaults.monstruoDeath;

      final monstruo = Monstruo(
        id: monstruoId,
        nombre: _nombreController.text,
        descripcion: _descripcionController.text,
        tier: _tier,
        vida: int.parse(_vidaController.text),
        ataque: int.parse(_ataqueController.text),
        velocidadAtaque: double.parse(_velocidadAtaqueController.text),
        defensa: int.parse(_defensaController.text),
        esquive: double.parse(_esquiveController.text),
        regeneracion: double.parse(_regeneracionController.text),
        critProb: double.parse(_critProbController.text),
        critMult: double.parse(_critMultController.text),
        imagenPortada: portadaUrl,
        animaciones: {
          'idle': idleUrl,
          'attack': attackUrl,
          'damage': damageUrl,
          'death': deathUrl,
        },
      );

      await _firestoreService.crearMonstruo(monstruo);

      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("Monstruo creado")),
      );
      Navigator.pop(context);
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Error: $e")),
      );
    } finally {
      if (mounted) setState(() => _guardando = false);
    }
  }

  Widget _selectorAnimacion({
    required String titulo,
    required File? archivo,
    required String urlDefault,
    required VoidCallback onTap,
  }) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(titulo, style: const TextStyle(fontWeight: FontWeight.bold)),
        const SizedBox(height: 8),
        archivo != null
            ? Image(image: FileImage(archivo), height: 100, gaplessPlayback: true)
            : Image.network(
                urlDefault,
                height: 100,
                errorBuilder: (_, _, _) => Container(
                  height: 100,
                  color: Colors.grey[300],
                  alignment: Alignment.center,
                  child: const Text("(placeholder por defecto)"),
                ),
              ),
        const SizedBox(height: 8),
        ElevatedButton(onPressed: onTap, child: const Text("Seleccionar archivo (opcional)")),
        const SizedBox(height: 16),
      ],
    );
  }

  @override
  void dispose() {
    _nombreController.dispose();
    _descripcionController.dispose();
    _vidaController.dispose();
    _ataqueController.dispose();
    _velocidadAtaqueController.dispose();
    _defensaController.dispose();
    _esquiveController.dispose();
    _regeneracionController.dispose();
    _critProbController.dispose();
    _critMultController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Crear Monstruo")),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: Form(
          key: _formKey,
          child: ListView(
            children: [
              TextFormField(
                controller: _nombreController,
                decoration: const InputDecoration(labelText: "Nombre"),
                validator: (v) => (v == null || v.isEmpty) ? "Requerido" : null,
              ),
              TextFormField(
                controller: _descripcionController,
                decoration: const InputDecoration(labelText: "Descripción"),
              ),

              const SizedBox(height: 16),

              DropdownButtonFormField<MonstruoTier>(
                initialValue: _tier,
                decoration: const InputDecoration(labelText: "Tier"),
                items: MonstruoTier.values.map((t) {
                  return DropdownMenuItem(value: t, child: Text(t.etiqueta));
                }).toList(),
                onChanged: (v) {
                  if (v != null) setState(() => _tier = v);
                },
              ),

              const SizedBox(height: 24),

              const Text("Stats base", style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
              const SizedBox(height: 8),

              _statRow("Vida", _vidaController, isInt: true),
              _statRow("Ataque", _ataqueController, isInt: true),
              _statRow("Velocidad ataque (ataques/seg)", _velocidadAtaqueController),
              _statRow("Defensa", _defensaController, isInt: true),
              _statRow("Esquive (0.0–1.0)", _esquiveController),
              _statRow("Regeneración (HP/seg)", _regeneracionController),
              _statRow("Prob. crítico (0.0–1.0)", _critProbController),
              _statRow("Mult. crítico", _critMultController),

              const SizedBox(height: 24),

              const Text("Portada", style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
              const SizedBox(height: 8),
              if (portada != null)
                Image.file(portada!, height: 120)
              else
                Image.network(
                  AssetDefaults.monstruoPortada,
                  height: 120,
                  errorBuilder: (_, _, _) => Container(
                    height: 120,
                    color: Colors.grey[300],
                    alignment: Alignment.center,
                    child: const Text("(placeholder por defecto)"),
                  ),
                ),
              const SizedBox(height: 8),
              ElevatedButton(onPressed: seleccionarPortada, child: const Text("Seleccionar portada (opcional)")),

              const SizedBox(height: 24),

              const Text("Animaciones", style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
              const SizedBox(height: 8),
              _selectorAnimacion(titulo: "Idle", archivo: idleGif, urlDefault: AssetDefaults.monstruoIdle, onTap: () => seleccionarAnimacion((f) => idleGif = f)),
              _selectorAnimacion(titulo: "Attack", archivo: attackGif, urlDefault: AssetDefaults.monstruoAttack, onTap: () => seleccionarAnimacion((f) => attackGif = f)),
              _selectorAnimacion(titulo: "Damage", archivo: damageGif, urlDefault: AssetDefaults.monstruoDamage, onTap: () => seleccionarAnimacion((f) => damageGif = f)),
              _selectorAnimacion(titulo: "Death", archivo: deathGif, urlDefault: AssetDefaults.monstruoDeath, onTap: () => seleccionarAnimacion((f) => deathGif = f)),

              ElevatedButton(
                onPressed: _guardando ? null : _crearMonstruo,
                child: _guardando
                    ? const CircularProgressIndicator(color: Colors.white)
                    : const Text("Crear Monstruo"),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _statRow(String label, TextEditingController controller, {bool isInt = false}) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: TextFormField(
        controller: controller,
        keyboardType: const TextInputType.numberWithOptions(decimal: true),
        decoration: InputDecoration(labelText: label),
        validator: (v) {
          if (v == null || v.isEmpty) return "Requerido";
          if (isInt && int.tryParse(v) == null) return "Debe ser entero";
          if (!isInt && double.tryParse(v) == null) return "Debe ser numérico";
          return null;
        },
      ),
    );
  }
}
