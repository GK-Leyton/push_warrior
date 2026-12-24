import 'dart:io';

import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:uuid/uuid.dart';
import 'package:just_audio/just_audio.dart';

import '../../models/musica.dart';
import '../../services/firestore_service.dart';
import '../../services/github_storage_service.dart';
import '../../utils/safe_picker.dart';

class CrearMusicaView extends StatefulWidget {
  const CrearMusicaView({super.key});

  @override
  State<CrearMusicaView> createState() => _CrearMusicaViewState();


}


class _CrearMusicaViewState extends State<CrearMusicaView> {

  // El reproductor puede avisar cuando la página ya se cerró.
  @override
  void setState(VoidCallback fn) {
    if (mounted) super.setState(fn);
  }

  @override
  void initState() {
    super.initState();

    player.playerStateStream.listen((state) {

      final playing = state.playing;
      final completed = state.processingState == ProcessingState.completed;

      if (completed) {
        player.seek(Duration.zero);
        player.stop();
      }

      setState(() {
        reproduciendo = playing;
      });

    });
  }

  final AudioPlayer player = AudioPlayer();

  bool reproduciendo = false;
  bool cargando = false;

  final nombreController = TextEditingController();

  File? musicaSeleccionada;

  @override
  void dispose() {

    player.dispose();
    nombreController.dispose();

    super.dispose();

  }

  /// Seleccionar archivo MP3
  Future seleccionarMusica() async {

    final result = await SafePicker.run(
      () => FilePicker.platform.pickFiles(
        type: FileType.custom,
        allowedExtensions: ['mp3'],
      ),
    );

    if (result != null) {

      /// detener música anterior
      await player.stop();

      setState(() {

        reproduciendo = false;
        musicaSeleccionada = File(result.files.single.path!);

      });

    }

  }

  /// Reproducir o detener música
  Future reproducirMusica() async {

    if (musicaSeleccionada == null) return;

    try {

      if (reproduciendo) {

        await player.stop();

        setState(() {
          reproduciendo = false;
        });

      } else {

        await player.setFilePath(musicaSeleccionada!.path);

        player.play();

        setState(() {
          reproduciendo = true;
        });

      }

    } catch (e) {

      print("ERROR AUDIO: $e");

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Error reproduciendo audio: $e")),
      );

    }

  }

  /// Guardar música
  Future guardarMusica() async {

    if (musicaSeleccionada == null || nombreController.text.isEmpty) {

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text("Debes ingresar nombre y seleccionar un MP3"),
        ),
      );

      return;

    }

    setState(() {
      cargando = true;
    });

    try {

      final id = const Uuid().v4();

      final github = GithubStorageService();

      /// subir música al repositorio
      final url = await github.subirArchivo(
        musicaSeleccionada!,
        "musica/${nombreController.text}.mp3",
      );

      final musica = Musica(
        id: id,
        nombre: nombreController.text,
        url: url,
      );

      await FirestoreService().crearMusica(musica);

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text("Música registrada correctamente"),
        ),
      );

      Navigator.pop(context);

    } catch (e) {

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Error: $e")),
      );

    }

    setState(() {
      cargando = false;
    });

  }

  @override
  Widget build(BuildContext context) {

    return Scaffold(
      appBar: AppBar(
        title: const Text("Registrar Música"),
      ),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [

            /// Nombre de la música
            TextField(
              controller: nombreController,
              decoration: const InputDecoration(
                labelText: "Nombre de la música",
                border: OutlineInputBorder(),
              ),
            ),

            const SizedBox(height: 20),

            /// Seleccionar archivo
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: seleccionarMusica,
                child: const Text("Seleccionar MP3"),
              ),
            ),

            const SizedBox(height: 15),

            /// Mostrar archivo seleccionado
            if (musicaSeleccionada != null)
              Text(
                "Archivo: ${musicaSeleccionada!.path.split('/').last}",
                style: const TextStyle(
                  color: Colors.green,
                  fontWeight: FontWeight.bold,
                ),
              ),

            /// Botón escuchar
            if (musicaSeleccionada != null) ...[

              const SizedBox(height: 15),

              ElevatedButton.icon(
                onPressed: reproducirMusica,
                icon: Icon(
                  reproduciendo
                      ? Icons.stop
                      : Icons.play_arrow,
                ),
                label: Text(
                  reproduciendo
                      ? "Detener"
                      : "Escuchar",
                ),
              ),

            ],

            const Spacer(),

            /// Botón guardar
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: cargando ? null : guardarMusica,
                child: cargando
                    ? const CircularProgressIndicator(color: Colors.white)
                    : const Text("Guardar Música"),
              ),
            ),

          ],
        ),
      ),
    );
  }
}