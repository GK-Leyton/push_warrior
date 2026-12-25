import 'package:flutter/material.dart';

import '../../models/nivel.dart';
import '../../models/usuario.dart';
import '../../services/sonidos_service.dart';
import '../../services/crecimiento_service.dart';
import '../../services/firestore_service.dart';
import '../../theme/app_theme.dart';
import '../combate/combate_page.dart';
import 'caminar_page.dart';
import 'mapa_niveles_page.dart';
import 'perfil_page.dart';
import 'tienda_page.dart';

/// Home del jugador: navegación inferior entre el mapa de niveles
/// y el perfil. Es el dueño del estado del usuario: lo recarga al
/// volver de un combate para reflejar XP/monedas/racha nuevas.
class HomeJugadorPage extends StatefulWidget {
  final Usuario usuario;

  const HomeJugadorPage({super.key, required this.usuario});

  @override
  State<HomeJugadorPage> createState() => _HomeJugadorPageState();
}

class _HomeJugadorPageState extends State<HomeJugadorPage> {
  final _firestore = FirestoreService();
  final _crecimiento = CrecimientoService();

  late Usuario _usuario = widget.usuario;
  int _indice = 0;

  @override
  void initState() {
    super.initState();
    SonidosService.instancia.preparar(); // listos antes del primer combate
    _recargarUsuario();
  }

  Future<void> _recargarUsuario() async {
    try {
      final usuario = await _firestore.obtenerUsuario(_usuario.uid);
      if (usuario == null) return;
      await _crecimiento.cargar(usuario);
      if (mounted) {
        setState(() => _usuario = usuario);
      }
    } catch (_) {
      // Sin conexión: se sigue con los datos que ya hay en memoria.
    }
  }

  Future<void> _jugarNivel(Nivel nivel) async {
    await Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => CombatePage(nivel: nivel, usuario: _usuario),
      ),
    );
    // Al volver (abandono o resultado) la progresión pudo cambiar.
    _recargarUsuario();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      // IndexedStack mantiene vivos los tabs (preserva scroll y evita que el
      // historial del Perfil re-consulte Firestore en cada cambio de pestaña).
      body: IndexedStack(
        index: _indice,
        children: [
          for (final (i, tab) in [
            MapaNivelesTab(usuario: _usuario, onJugar: _jugarNivel),
            CaminarTab(
              usuario: _usuario,
              visible: _indice == 1,
              onVictoria: _recargarUsuario,
            ),
            TiendaTab(usuario: _usuario, onActualizado: _recargarUsuario),
            PerfilTab(usuario: _usuario, onActualizado: _recargarUsuario),
          ].indexed)
            // Las animaciones de las pestañas ocultas no gastan batería.
            TickerMode(enabled: i == _indice, child: tab),
        ],
      ),
      bottomNavigationBar: Container(
        decoration: BoxDecoration(
          color: AppTheme.superficie,
          border: Border(
            top: BorderSide(
              color: AppTheme.celadon.withValues(alpha: 0.25),
              width: 1.5,
            ),
          ),
        ),
        child: NavigationBar(
          selectedIndex: _indice,
          onDestinationSelected: (i) => setState(() => _indice = i),
          backgroundColor: Colors.transparent,
          destinations: const [
            NavigationDestination(
              icon: Icon(Icons.map_outlined),
              selectedIcon: Icon(Icons.map),
              label: 'Niveles',
            ),
            NavigationDestination(
              icon: Icon(Icons.directions_walk_outlined),
              selectedIcon: Icon(Icons.directions_walk),
              label: 'Caminar',
            ),
            NavigationDestination(
              icon: Icon(Icons.storefront_outlined),
              selectedIcon: Icon(Icons.storefront),
              label: 'Tienda',
            ),
            NavigationDestination(
              icon: Icon(Icons.person_outline),
              selectedIcon: Icon(Icons.person),
              label: 'Perfil',
            ),
          ],
        ),
      ),
    );
  }
}
