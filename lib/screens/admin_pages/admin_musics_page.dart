import 'package:flutter/material.dart';
import 'package:just_audio/just_audio.dart';

import '../../models/musica.dart';
import '../../services/firestore_service.dart';
import 'admin_create_music_page.dart';
import 'admin_music_detail_page.dart';


class AdminMusicListPage extends StatefulWidget {
  const AdminMusicListPage({super.key});

  @override
  State<AdminMusicListPage> createState() => _AdminMusicListPageState();
}

class _AdminMusicListPageState extends State<AdminMusicListPage> {

  // El reproductor puede avisar cuando la página ya se cerró.
  @override
  void setState(VoidCallback fn) {
    if (mounted) super.setState(fn);
  }

  List<Musica> musicas = [];

  bool cargando = true;

  final AudioPlayer player = AudioPlayer();
  String? musicaReproduciendoId;

  @override
  void initState() {
    super.initState();
    cargarMusicas();

    player.playerStateStream.listen((state) {
      setState(() {});
    });
  }

  @override
  void dispose() {
    player.dispose();
    super.dispose();
  }

  Future cargarMusicas() async {

    musicas = await FirestoreService().obtenerMusicas();

    setState(() {
      cargando = false;
    });

  }

  Future reproducirMusica(Musica musica) async {

    try {

      if (musicaReproduciendoId == musica.id && player.playing) {

        await player.stop();
        musicaReproduciendoId = null;

      } else {

        await player.setUrl(musica.url);
        player.play();

        musicaReproduciendoId = musica.id;

      }

      setState(() {});

    } catch (e) {

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Error reproduciendo música: $e")),
      );

    }

  }

  void abrirDetalle(Musica musica) async {

    await Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => AdminMusicDetailPage(
          musica: musica,
        ),
      ),
    );

    cargarMusicas();

  }

  void abrirCrearMusica() async {

    await Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => const CrearMusicaView(),
      ),
    );

    cargarMusicas();

  }

  @override
  Widget build(BuildContext context) {

    return Scaffold(

      appBar: AppBar(
        title: const Text("Músicas"),
      ),

      floatingActionButton: FloatingActionButton(
        onPressed: abrirCrearMusica,
        child: const Icon(Icons.add),
      ),

      body: cargando
          ? const Center(child: CircularProgressIndicator())
          : ListView.builder(
        itemCount: musicas.length,
        itemBuilder: (context, index) {

          final musica = musicas[index];

          final reproduciendo =
              musicaReproduciendoId == musica.id &&
                  player.playing;

          return ListTile(

            leading: const Icon(Icons.music_note),

            title: Text(musica.nombre),

            trailing: IconButton(
              icon: Icon(
                reproduciendo
                    ? Icons.stop
                    : Icons.play_arrow,
              ),
              onPressed: () => reproducirMusica(musica),
            ),

            onTap: () => abrirDetalle(musica),

          );

        },
      ),

    );
  }
}