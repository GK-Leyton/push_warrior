import 'package:flutter/material.dart';
import 'package:push_warrior/models/monstruo.dart';
import 'package:push_warrior/services/firestore_service.dart';

import 'admin_monster_detail_page.dart';

class AdminMonstersPage extends StatefulWidget {
  const AdminMonstersPage({super.key});

  @override
  State<AdminMonstersPage> createState() => _AdminMonstersPageState();
}

class _AdminMonstersPageState extends State<AdminMonstersPage> {

  final FirestoreService _firestoreService = FirestoreService();

  late Future<List<Monstruo>> _monstruosFuture;

  @override
  void initState() {
    super.initState();
    _monstruosFuture = _firestoreService.obtenerMonstruos();
  }

  @override
  Widget build(BuildContext context) {

    return Scaffold(

      appBar: AppBar(
        title: const Text("Monstruos"),
      ),

      body: FutureBuilder<List<Monstruo>>(

        future: _monstruosFuture,

        builder: (context, snapshot) {

          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(
              child: CircularProgressIndicator(),
            );
          }

          if (!snapshot.hasData || snapshot.data!.isEmpty) {
            return const Center(
              child: Text("No hay monstruos registrados"),
            );
          }

          final monstruos = snapshot.data!;

          return ListView.builder(

            itemCount: monstruos.length,

            itemBuilder: (context, index) {

              final monstruo = monstruos[index];

              return Card(
                margin: const EdgeInsets.all(10),

                child: ListTile(

                  leading: Image.network(
                    monstruo.imagenPortada,
                    width: 50,
                    height: 50,
                    fit: BoxFit.cover,
                  ),

                  title: Text(monstruo.nombre),

                  subtitle: Text(
                    "Vida: ${monstruo.vida} | Ataque: ${monstruo.ataque}",
                  ),

                  trailing: const Icon(Icons.arrow_forward),

                  onTap: () async {
                    await Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (_) => AdminMonsterDetailPage(
                          monstruo: monstruo,
                        ),
                      ),
                    );

                    setState(() {
                      _monstruosFuture = _firestoreService.obtenerMonstruos();
                    });

                  },

                ),
              );

            },
          );
        },
      ),
    );
  }
}