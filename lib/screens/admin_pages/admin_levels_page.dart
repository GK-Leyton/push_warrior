import 'package:flutter/material.dart';

import '../../models/nivel.dart';
import '../../services/firestore_service.dart';
import 'admin_create_level_page.dart';
import 'admin_level_detail_page.dart';


class AdminNivelesPage extends StatelessWidget {

  const AdminNivelesPage({super.key});

  @override
  Widget build(BuildContext context) {

    return Scaffold(

      appBar: AppBar(
        title: const Text("Niveles"),
      ),

      floatingActionButton: FloatingActionButton(

        child: const Icon(Icons.add),

        onPressed: () {

          Navigator.push(
            context,
            MaterialPageRoute(
              builder: (_) => const CrearNivelView(),
            ),
          );

        },

      ),

      body: StreamBuilder<List<Nivel>>(

        stream: FirestoreService().obtenerNiveles(),

        builder: (context, snapshot) {

          if (!snapshot.hasData) {

            return const Center(
              child: CircularProgressIndicator(),
            );

          }

          final niveles = snapshot.data!;

          if (niveles.isEmpty) {

            return const Center(
              child: Text("No hay niveles creados"),
            );

          }

          return ListView.builder(

            itemCount: niveles.length,

            itemBuilder: (context, index) {

              final nivel = niveles[index];

              return Card(

                margin: const EdgeInsets.all(10),

                child: ListTile(

                  title: Text(nivel.nombre),

                  subtitle: Text(
                    nivel.descripcion,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),

                  trailing: Row(

                    mainAxisSize: MainAxisSize.min,

                    children: [

                      IconButton(

                        icon: const Icon(Icons.edit),

                        onPressed: () {

                          Navigator.push(
                            context,
                            MaterialPageRoute(
                              builder: (_) =>
                                  AdminNivelDetailPage(
                                      nivel: nivel),
                            ),
                          );

                        },

                      ),

                      IconButton(

                        icon: const Icon(Icons.delete),

                        onPressed: () async {

                          await FirestoreService().eliminarNivel(nivel.id);

                        },

                      ),

                    ],

                  ),

                ),

              );

            },

          );

        },

      ),

    );

  }

}