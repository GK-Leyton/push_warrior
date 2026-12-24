import 'package:flutter/material.dart';
import 'package:just_audio/just_audio.dart';

import '../../models/musica.dart';
import '../../services/firestore_service.dart';

class AdminMusicDetailPage extends StatefulWidget {

  final Musica musica;

  const AdminMusicDetailPage({
    super.key,
    required this.musica,
  });

  @override
  State<AdminMusicDetailPage> createState() => _AdminMusicDetailPageState();

}

class _AdminMusicDetailPageState extends State<AdminMusicDetailPage> {

  // El reproductor puede avisar cuando la página ya se cerró.
  @override
  void setState(VoidCallback fn) {
    if (mounted) super.setState(fn);
  }

  final AudioPlayer player = AudioPlayer();

  bool reproduciendo = false;
  bool guardando = false;

  late TextEditingController nombreController;

  @override
  void initState() {

    super.initState();

    nombreController = TextEditingController(
      text: widget.musica.nombre,
    );

    /// escuchar estado del reproductor
    player.playerStateStream.listen((state) {

      setState(() {
        reproduciendo = state.playing;
      });

    });

  }

  @override
  void dispose() {

    player.dispose();
    nombreController.dispose();

    super.dispose();

  }

  /// reproducir música
  Future reproducirMusica() async {

    try {

      if (player.playing) {

        await player.stop();

      } else {

        await player.setUrl(widget.musica.url);
        player.play();

      }

    } catch (e) {

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Error reproduciendo música: $e")),
      );

    }

  }

  /// guardar cambios
  Future guardarCambios() async {

    setState(() {
      guardando = true;
    });

    try {

      final musicaActualizada = Musica(
        id: widget.musica.id,
        nombre: nombreController.text,
        url: widget.musica.url,
      );

      await FirestoreService().actualizarMusica(musicaActualizada);

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("Música actualizada")),
      );

    } catch (e) {

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Error: $e")),
      );

    }

    setState(() {
      guardando = false;
    });

  }

  /// eliminar música
  Future eliminarMusica() async {

    final confirmar = await showDialog<bool>(
      context: context,
      builder: (_) => AlertDialog(
        title: const Text("Eliminar música"),
        content: const Text("¿Seguro que deseas eliminar esta música?"),
        actions: [

          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text("Cancelar"),
          ),

          ElevatedButton(
            onPressed: () => Navigator.pop(context, true),
            child: const Text("Eliminar"),
          )

        ],
      ),
    );

    if (confirmar != true) return;

    try {

      await FirestoreService().eliminarMusica(widget.musica.id);

      Navigator.pop(context);

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("Música eliminada")),
      );

    } catch (e) {

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Error eliminando música: $e")),
      );

    }

  }

  @override
  Widget build(BuildContext context) {

    return Scaffold(

      appBar: AppBar(
        title: const Text("Detalle de música"),
      ),

      body: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(

          crossAxisAlignment: CrossAxisAlignment.start,

          children: [

            /// nombre
            TextField(
              controller: nombreController,
              decoration: const InputDecoration(
                labelText: "Nombre de la música",
                border: OutlineInputBorder(),
              ),
            ),

            const SizedBox(height: 20),

            /// botón escuchar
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

            const Spacer(),

            /// guardar
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: guardando ? null : guardarCambios,
                child: guardando
                    ? const CircularProgressIndicator(color: Colors.white)
                    : const Text("Guardar cambios"),
              ),
            ),

            const SizedBox(height: 10),

            /// eliminar
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.red,
                ),
                onPressed: eliminarMusica,
                child: const Text("Eliminar música"),
              ),
            ),

          ],

        ),
      ),

    );

  }

}