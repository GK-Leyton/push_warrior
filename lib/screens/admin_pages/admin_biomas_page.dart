import 'package:flutter/material.dart';

import '../../models/bioma.dart';
import '../../services/firestore_service.dart';
import 'admin_bioma_detail_page.dart';
import 'admin_create_bioma_page.dart';



class AdminBiomasPage extends StatefulWidget {
  const AdminBiomasPage({super.key});

  @override
  State<AdminBiomasPage> createState() =>
      _AdminBiomasPageState();
}

class _AdminBiomasPageState
    extends State<AdminBiomasPage> {

  List<Bioma> biomas = [];
  bool cargando = true;

  @override
  void initState() {
    super.initState();
    cargarBiomas();
  }

  Future cargarBiomas() async {

    biomas = await FirestoreService().obtenerBiomas();

    setState(() {
      cargando = false;
    });

  }

  @override
  Widget build(BuildContext context) {

    return Scaffold(

      appBar: AppBar(
        title: const Text("Biomas"),
      ),

      floatingActionButton: FloatingActionButton(

        child: const Icon(Icons.add),

        onPressed: () {

          Navigator.push(
            context,
            MaterialPageRoute(
              builder: (_) => const CrearBiomaView(),
            ),
          ).then((_) {
            cargarBiomas();
          });

        },

      ),

      body: cargando
          ? const Center(child: CircularProgressIndicator())
          : ListView.builder(

        itemCount: biomas.length,

        itemBuilder: (context, index) {

          final bioma = biomas[index];

          return Card(

            margin: const EdgeInsets.all(10),

            child: ListTile(

              leading: Image.network(
                bioma.gifUrl,
                width: 60,
                height: 60,
                fit: BoxFit.cover,
              ),

              title: Text(bioma.nombre),

              subtitle: Text(
                bioma.descripcion,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
              ),

              onTap: () {

                Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (_) =>
                        AdminBiomaDetailPage(
                            bioma: bioma),
                  ),
                ).then((_) {
                  cargarBiomas();
                });

              },

            ),

          );

        },

      ),

    );

  }

}