import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter/material.dart';

import '../../models/usuario.dart';
import '../../services/firestore_service.dart';
import '../../theme/app_theme.dart';
import '../admin_pages/admin_main_page.dart';
import '../jugador/home_jugador_page.dart';
import 'login_page.dart';

/// Puerta de entrada de la app: si hay sesión de Firebase activa carga el
/// perfil y enruta por rol; si no, muestra el login. Evita pedir login
/// en cada arranque.
class AuthGate extends StatefulWidget {
  const AuthGate({super.key});

  @override
  State<AuthGate> createState() => _AuthGateState();
}

class _AuthGateState extends State<AuthGate> {
  final _user = FirebaseAuth.instance.currentUser;
  late Future<Usuario?> _perfil = _cargar();

  Future<Usuario?> _cargar() async {
    final user = _user;
    return user == null ? null : FirestoreService().obtenerUsuario(user.uid);
  }

  @override
  Widget build(BuildContext context) {
    if (_user == null) return const LoginPage();

    return FutureBuilder<Usuario?>(
      future: _perfil,
      builder: (context, snapshot) {
        if (snapshot.connectionState != ConnectionState.done) {
          return const _Splash();
        }
        if (snapshot.hasError) {
          // Fallo de red: la sesión sigue siendo válida, no mandar al login.
          return Scaffold(
            body: Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Text('No se pudo cargar tu perfil. Revisa tu conexión.'),
                  const SizedBox(height: 16),
                  FilledButton(
                    onPressed: () => setState(() => _perfil = _cargar()),
                    child: const Text('Reintentar'),
                  ),
                ],
              ),
            ),
          );
        }
        final usuario = snapshot.data;
        if (usuario == null) {
          // Sesión válida pero sin perfil (doc borrado): volver al login.
          return const LoginPage();
        }
        return usuario.rol == Rol.admin
            ? const AdminMainPage()
            : HomeJugadorPage(usuario: usuario);
      },
    );
  }
}

class _Splash extends StatelessWidget {
  const _Splash();

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: const BoxDecoration(gradient: AppTheme.gradienteFondo),
        child: Center(
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 24),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Container(
                  padding: const EdgeInsets.all(20),
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: AppTheme.celadon.withValues(alpha: 0.06),
                    border: Border.all(
                      color: AppTheme.jade.withValues(alpha: 0.35),
                      width: 2,
                    ),
                  ),
                  child: const Icon(
                    Icons.fitness_center,
                    size: 72,
                    color: AppTheme.primario,
                  ),
                ),
                const SizedBox(height: 24),
                const Text(
                  'PUSH WARRIOR',
                  style: TextStyle(
                    fontSize: 24,
                    fontWeight: FontWeight.bold,
                    letterSpacing: 4,
                    color: AppTheme.texto,
                  ),
                ),
                const SizedBox(height: 40),
                const SizedBox(
                  width: 48,
                  height: 48,
                  child: CircularProgressIndicator(
                    strokeWidth: 3,
                    valueColor: AlwaysStoppedAnimation<Color>(AppTheme.primario),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
