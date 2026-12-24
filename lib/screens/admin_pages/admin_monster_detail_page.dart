import 'dart:io';

import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';

import 'package:push_warrior/models/enums.dart';
import 'package:push_warrior/models/monstruo.dart';
import 'package:push_warrior/screens/combate/widgets/enemigo_animado.dart';
import 'package:push_warrior/services/enemigos_service.dart';
import 'package:push_warrior/services/firestore_service.dart';
import 'package:push_warrior/services/github_storage_service.dart';
import 'package:push_warrior/utils/image_utils.dart';
import 'package:push_warrior/utils/safe_picker.dart';

class AdminMonsterDetailPage extends StatefulWidget {
  final Monstruo monstruo;

  const AdminMonsterDetailPage({super.key, required this.monstruo});

  @override
  State<AdminMonsterDetailPage> createState() => _AdminMonsterDetailPageState();
}

class _AdminMonsterDetailPageState extends State<AdminMonsterDetailPage> {

  final FirestoreService _firestoreService = FirestoreService();
  final GithubStorageService _storageService = GithubStorageService();

  late TextEditingController _nombreController;
  late TextEditingController _descripcionController;
  late TextEditingController _vidaController;
  late TextEditingController _ataqueController;
  late TextEditingController _velocidadAtaqueController;
  late TextEditingController _defensaController;
  late TextEditingController _esquiveController;
  late TextEditingController _regeneracionController;
  late TextEditingController _critProbController;
  late TextEditingController _critMultController;

  late MonstruoTier _tier;

  File? nuevaPortada;
  File? idleGif;
  File? attackGif;
  File? damageGif;
  File? deathGif;

  bool _guardando = false;

  /// El panel mostraba los GIF viejos aunque el juego ya usara el diseño nuevo.
  final _enemigosService = EnemigosService();
  EnemigoRedisenado? _redisenado;

  @override
  void initState() {
    super.initState();
    final m = widget.monstruo;
    _nombreController = TextEditingController(text: m.nombre);
    _descripcionController = TextEditingController(text: m.descripcion);
    _vidaController = TextEditingController(text: m.vida.toString());
    _ataqueController = TextEditingController(text: m.ataque.toString());
    _velocidadAtaqueController = TextEditingController(text: m.velocidadAtaque.toString());
    _defensaController = TextEditingController(text: m.defensa.toString());
    _esquiveController = TextEditingController(text: m.esquive.toString());
    _regeneracionController = TextEditingController(text: m.regeneracion.toString());
    _critProbController = TextEditingController(text: m.critProb.toString());
    _critMultController = TextEditingController(text: m.critMult.toString());
    _tier = m.tier;
    _enemigosService.cargar(m).then((e) {
      if (mounted && e != null) setState(() => _redisenado = e);
    });
  }

  Future<void> seleccionarArchivo(Function(File) onSelected) async {
    final result = await SafePicker.run(
      () => FilePicker.platform.pickFiles(allowMultiple: false),
    );
    if (result != null && result.files.single.path != null) {
      setState(() => onSelected(File(result.files.single.path!)));
    }
  }

  Future<void> guardarCambios() async {
    setState(() => _guardando = true);

    try {
      final carpeta = _nombreController.text
          .toLowerCase()
          .replaceAll(' ', '_')
          .replaceAll(RegExp(r'[^a-z0-9_]'), '');

      String portadaUrl = widget.monstruo.imagenPortada;
      if (nuevaPortada != null) {
        portadaUrl = await _storageService.subirArchivo(
          nuevaPortada!, 'monstruos/$carpeta/portada.png',
        );
      }

      String idleUrl = widget.monstruo.animaciones['idle'] ?? '';
      String attackUrl = widget.monstruo.animaciones['attack'] ?? '';
      String damageUrl = widget.monstruo.animaciones['damage'] ?? '';
      String deathUrl = widget.monstruo.animaciones['death'] ?? '';

      if (idleGif != null) {
        idleUrl = await _storageService.subirArchivo(
          idleGif!, 'monstruos/$carpeta/animaciones/idle.gif',
        );
      }
      if (attackGif != null) {
        attackUrl = await _storageService.subirArchivo(
          attackGif!, 'monstruos/$carpeta/animaciones/attack.gif',
        );
      }
      if (damageGif != null) {
        damageUrl = await _storageService.subirArchivo(
          damageGif!, 'monstruos/$carpeta/animaciones/damage.gif',
        );
      }
      if (deathGif != null) {
        deathUrl = await _storageService.subirArchivo(
          deathGif!, 'monstruos/$carpeta/animaciones/death.gif',
        );
      }

      final actualizado = Monstruo(
        id: widget.monstruo.id,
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

      await _firestoreService.actualizarMonstruo(actualizado);

      if (!mounted) return;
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

  Future<void> eliminar() async {
    final confirmar = await showDialog<bool>(
      context: context,
      builder: (_) => AlertDialog(
        title: const Text("Eliminar monstruo"),
        content: const Text("¿Seguro? Esto no afecta a niveles que ya lo referencian."),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context, false), child: const Text("Cancelar")),
          TextButton(onPressed: () => Navigator.pop(context, true), child: const Text("Eliminar")),
        ],
      ),
    );
    if (confirmar != true) return;
    await _firestoreService.eliminarMonstruo(widget.monstruo.id);
    if (!mounted) return;
    Navigator.pop(context);
  }

  Widget _animacion({
    required String titulo,
    required String accion,
    required String urlActual,
    required File? archivoNuevo,
    required VoidCallback onTap,
  }) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(titulo, style: const TextStyle(fontWeight: FontWeight.bold)),
        const SizedBox(height: 8),
        archivoNuevo != null
            ? Image.file(archivoNuevo, height: 100)
            : _redisenado != null
            ? SizedBox(
                height: 160,
                width: 160,
                child: EnemigoAnimado(
                  enemigo: _redisenado!,
                  accion: accion,
                  repetir: true,
                ),
              )
            : Image.network(ImageUtils.noCache(urlActual), height: 100),
        const SizedBox(height: 8),
        ElevatedButton(onPressed: onTap, child: const Text("Cambiar animación")),
        const SizedBox(height: 16),
      ],
    );
  }

  Widget _statRow(String label, TextEditingController controller) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: TextField(
        controller: controller,
        keyboardType: const TextInputType.numberWithOptions(decimal: true),
        decoration: InputDecoration(labelText: label),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("Editar Monstruo"),
        actions: [IconButton(icon: const Icon(Icons.delete), onPressed: eliminar)],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            TextField(controller: _nombreController, decoration: const InputDecoration(labelText: "Nombre")),
            TextField(controller: _descripcionController, decoration: const InputDecoration(labelText: "Descripción")),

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
            _statRow("Vida", _vidaController),
            _statRow("Ataque", _ataqueController),
            _statRow("Velocidad ataque", _velocidadAtaqueController),
            _statRow("Defensa", _defensaController),
            _statRow("Esquive (0–1)", _esquiveController),
            _statRow("Regeneración HP/s", _regeneracionController),
            _statRow("Prob. crítico (0–1)", _critProbController),
            _statRow("Mult. crítico", _critMultController),

            const SizedBox(height: 24),
            const Text("Portada", style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            const SizedBox(height: 8),
            nuevaPortada != null
                ? Image.file(nuevaPortada!, height: 120)
                : Image.network(widget.monstruo.imagenPortada, height: 120),
            const SizedBox(height: 8),
            ElevatedButton(
              onPressed: () => seleccionarArchivo((f) => nuevaPortada = f),
              child: const Text("Cambiar portada"),
            ),

            const SizedBox(height: 24),
            const Text("Animaciones", style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            if (_redisenado != null)
              const Padding(
                padding: EdgeInsets.only(top: 4),
                child: Text(
                  "Diseño nuevo. Si subes un GIF aquí, solo lo verán las versiones anteriores de la app.",
                ),
              ),
            const SizedBox(height: 8),
            _animacion(
              titulo: "Idle",
              accion: 'idle',
              urlActual: widget.monstruo.animaciones['idle'] ?? '',
              archivoNuevo: idleGif,
              onTap: () => seleccionarArchivo((f) => idleGif = f),
            ),
            _animacion(
              titulo: "Attack",
              accion: 'attack',
              urlActual: widget.monstruo.animaciones['attack'] ?? '',
              archivoNuevo: attackGif,
              onTap: () => seleccionarArchivo((f) => attackGif = f),
            ),
            _animacion(
              titulo: "Damage",
              accion: 'damage',
              urlActual: widget.monstruo.animaciones['damage'] ?? '',
              archivoNuevo: damageGif,
              onTap: () => seleccionarArchivo((f) => damageGif = f),
            ),
            _animacion(
              titulo: "Death",
              accion: 'death',
              urlActual: widget.monstruo.animaciones['death'] ?? '',
              archivoNuevo: deathGif,
              onTap: () => seleccionarArchivo((f) => deathGif = f),
            ),

            const SizedBox(height: 24),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: _guardando ? null : guardarCambios,
                child: _guardando
                    ? const CircularProgressIndicator(color: Colors.white)
                    : const Text("Guardar cambios"),
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  void dispose() {
    _enemigosService.cerrar();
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
}
