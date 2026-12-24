import 'package:flutter/material.dart';

import '../../services/auth_service.dart';
import '../../theme/app_theme.dart';
import '../login/login_page.dart';
import 'admin_biomas_page.dart';
import 'admin_create_bioma_page.dart';
import 'admin_create_level_page.dart';
import 'admin_create_monster_page.dart';
import 'admin_create_music_page.dart';
import 'admin_levels_page.dart';
import 'admin_monsters_page.dart';
import 'admin_musics_page.dart';

class AdminMainPage extends StatelessWidget {
  const AdminMainPage({super.key});

  Future<void> _logout(BuildContext context) async {
    await AuthService().logout();
    if (!context.mounted) return;
    Navigator.of(context).pushAndRemoveUntil(
      MaterialPageRoute(builder: (_) => const LoginPage()),
      (route) => false,
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("PANEL DE ADMINISTRACIÓN"),
        actions: [
          IconButton(
            tooltip: 'Cerrar sesión',
            icon: const Icon(Icons.logout),
            onPressed: () => _logout(context),
          ),
        ],
      ),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Container(
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                gradient: AppTheme.gradienteHeroe,
                borderRadius: BorderRadius.circular(18),
              ),
              child: const Row(
                children: [
                  Icon(Icons.shield, color: Colors.white, size: 40),
                  SizedBox(width: 14),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Modo Administrador',
                          style: TextStyle(
                              color: Colors.white,
                              fontSize: 18,
                              fontWeight: FontWeight.bold),
                        ),
                        Text(
                          'Gestiona el contenido del juego',
                          style:
                              TextStyle(color: Colors.white70, fontSize: 13),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 8),
            _seccion(context, 'Niveles', Icons.videogame_asset, Colors.blue,
                crear: const CrearNivelView(), lista: const AdminNivelesPage(),
                descripcion: 'Bioma + monstruos + ejercicios + eventos'),
            _seccion(context, 'Monstruos', Icons.bug_report, AppTheme.peligro,
                crear: const AdminCreateMonsterPage(),
                lista: const AdminMonstersPage(),
                descripcion: 'Stats base, tier y animaciones'),
            _seccion(context, 'Biomas', Icons.terrain, AppTheme.exito,
                crear: const CrearBiomaView(), lista: const AdminBiomasPage(),
                descripcion: 'Entorno + música + tier'),
            _seccion(context, 'Música', Icons.library_music, AppTheme.primario,
                crear: const CrearMusicaView(),
                lista: const AdminMusicListPage(),
                descripcion: 'Soundtracks del juego (mp3)'),
          ],
        ),
      ),
    );
  }

  Widget _seccion(
    BuildContext context,
    String titulo,
    IconData icono,
    Color color, {
    required Widget crear,
    required Widget lista,
    required String descripcion,
  }) {
    return Card(
      margin: const EdgeInsets.symmetric(vertical: 8),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(10),
                  decoration: BoxDecoration(
                    color: color.withValues(alpha: 0.18),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Icon(icono, color: color, size: 26),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(titulo,
                          style: const TextStyle(
                              fontSize: 17, fontWeight: FontWeight.bold)),
                      Text(descripcion,
                          style: TextStyle(
                              fontSize: 12, color: Colors.grey[400])),
                    ],
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(
                  child: FilledButton.tonalIcon(
                    onPressed: () => Navigator.push(context,
                        MaterialPageRoute(builder: (_) => crear)),
                    icon: const Icon(Icons.add, size: 18),
                    label: const Text('Crear'),
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: () => Navigator.push(context,
                        MaterialPageRoute(builder: (_) => lista)),
                    icon: const Icon(Icons.list, size: 18),
                    label: const Text('Ver todos'),
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
