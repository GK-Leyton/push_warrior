import 'package:flutter/material.dart';
import 'package:push_warrior/screens/admin_pages/admin_main_page.dart';
import 'package:push_warrior/screens/jugador/home_jugador_page.dart';
import 'package:push_warrior/services/auth_service.dart';
import 'package:push_warrior/widgets/status_message_modal.dart';
import 'package:push_warrior/services/firestore_service.dart';
import 'package:push_warrior/models/usuario.dart';
import 'package:push_warrior/theme/app_theme.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:shared_preferences/shared_preferences.dart';

class LoginPage extends StatefulWidget {
  const LoginPage({super.key});

  @override
  State<LoginPage> createState() => _LoginPageState();
}

class _LoginPageState extends State<LoginPage> {
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  final _authService = AuthService();
  final _firestoreService = FirestoreService();

  static const _prefCorreo = 'login_correo_recordado';

  bool _cargando = false;
  bool _ocultarPassword = true;
  bool _recordarCorreo = false;

  @override
  void initState() {
    super.initState();
    _cargarCorreoRecordado();
  }

  Future<void> _cargarCorreoRecordado() async {
    final prefs = await SharedPreferences.getInstance();
    final correo = prefs.getString(_prefCorreo);
    if (correo != null && correo.isNotEmpty && mounted) {
      setState(() {
        _emailController.text = correo;
        _recordarCorreo = true;
      });
    }
  }

  /// La sesión ya persiste sola (AuthGate); aquí solo se recuerda el correo.
  /// La contraseña no se guarda nunca en el dispositivo.
  Future<void> _guardarCorreoSiCorresponde() async {
    final prefs = await SharedPreferences.getInstance();
    if (_recordarCorreo) {
      await prefs.setString(_prefCorreo, _emailController.text.trim());
    } else {
      await prefs.remove(_prefCorreo);
    }
  }

  @override
  void dispose() {
    _emailController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  void _navegarSegunRol(Usuario usuario) {
    if (!mounted) return;
    // pushReplacement: el botón atrás no debe volver al login con sesión abierta.
    if (usuario.rol == Rol.admin) {
      Navigator.pushReplacement(
        context,
        MaterialPageRoute(builder: (context) => const AdminMainPage()),
      );
    } else {
      Navigator.pushReplacement(
        context,
        MaterialPageRoute(
            builder: (context) => HomeJugadorPage(usuario: usuario)),
      );
    }
  }

  void _mostrarError(String mensaje) {
    if (!mounted) return;
    showDialog(
      context: context,
      builder: (context) => StatusMessageModal(
        message: mensaje,
        type: ModalType.error,
      ),
    );
  }

  Future<void> _conCarga(Future<void> Function() accion) async {
    if (_cargando) return;
    setState(() => _cargando = true);
    try {
      await accion();
    } finally {
      if (mounted) setState(() => _cargando = false);
    }
  }

  Future<void> _loginConEmail() => _conCarga(() async {
        if (_emailController.text.trim().isEmpty ||
            _passwordController.text.isEmpty) {
          _mostrarError("Escribe tu correo y contraseña");
          return;
        }

        final user = await _authService.loginWithEmail(
          _emailController.text.trim(),
          _passwordController.text,
        );
        if (!mounted) return;

        if (user == null) {
          _mostrarError("Correo o contraseña incorrectos");
          return;
        }

        await _guardarCorreoSiCorresponde();

        final usuario = await _firestoreService.obtenerUsuario(user.uid);
        if (!mounted) return;

        if (usuario != null) {
          _navegarSegunRol(usuario);
        } else {
          _mostrarError("No se encontró el perfil del usuario");
        }
      });

  Future<void> _registrarConEmail() => _conCarga(() async {
        final correo = _emailController.text.trim();
        if (correo.isEmpty || !correo.contains('@')) {
          _mostrarError("Escribe un correo válido");
          return;
        }
        if (_passwordController.text.length < 6) {
          _mostrarError("La contraseña debe tener al menos 6 caracteres");
          return;
        }

        final user = await _authService.registerWithEmail(
          correo,
          _passwordController.text,
        );
        if (!mounted) return;

        if (user == null) {
          _mostrarError("No se pudo crear la cuenta. ¿Ya existe ese correo?");
          return;
        }

        final nuevoUsuario = Usuario(
          uid: user.uid,
          nombre: correo.split('@')[0],
          correo: correo,
          fechaCreacion: Timestamp.now(),
          nivelActualId: '',
          rol: Rol.jugador,
        );

        await _guardarCorreoSiCorresponde();

        await _firestoreService.crearUsuario(nuevoUsuario);
        if (!mounted) return;

        _navegarSegunRol(nuevoUsuario);
      });

  Future<void> _loginConGoogle() => _conCarga(() async {
        final user = await _authService.signInWithGoogle();
        if (!mounted) return;

        if (user == null) {
          _mostrarError("Ocurrió un problema durante el inicio con Google");
          return;
        }

        var usuario = await _firestoreService.obtenerUsuario(user.uid);
        if (!mounted) return;

        if (usuario == null) {
          usuario = Usuario(
            uid: user.uid,
            nombre: user.displayName ?? user.email?.split('@')[0] ?? 'Jugador',
            correo: user.email ?? '',
            fechaCreacion: Timestamp.now(),
            nivelActualId: '',
            rol: Rol.jugador,
          );
          await _firestoreService.crearUsuario(usuario);
        }

        if (!mounted) return;
        _navegarSegunRol(usuario);
      });

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: const BoxDecoration(gradient: AppTheme.gradienteFondo),
        child: SafeArea(
          child: Center(
            child: SingleChildScrollView(
              padding: const EdgeInsets.symmetric(horizontal: 28, vertical: 36),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  // ---- Logo ----
                  Container(
                    width: 96,
                    height: 96,
                    alignment: Alignment.center,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      gradient: AppTheme.gradienteHeroe,
                      boxShadow: [
                        BoxShadow(
                          color: AppTheme.celadon.withValues(alpha: 0.22),
                          blurRadius: 28,
                          spreadRadius: 2,
                        ),
                      ],
                    ),
                    child: const Icon(Icons.fitness_center,
                        size: 48, color: Colors.white),
                  ),
                  const SizedBox(height: 20),
                  Text(
                    "PUSH WARRIOR",
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      fontSize: 30,
                      fontWeight: FontWeight.w900,
                      letterSpacing: 4,
                      color: AppTheme.texto,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    "Derrota monstruos con tu sudor",
                    textAlign: TextAlign.center,
                    style: TextStyle(color: AppTheme.jade, fontSize: 14),
                  ),
                  const SizedBox(height: 32),

                  // ---- Formulario ----
                  Container(
                    padding: const EdgeInsets.all(20),
                    decoration: BoxDecoration(
                      color: AppTheme.superficie,
                      borderRadius: BorderRadius.circular(AppTheme.radio),
                      border: Border.all(
                        color: AppTheme.celadon.withValues(alpha: 0.18),
                        width: 1,
                      ),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        TextField(
                          controller: _emailController,
                          keyboardType: TextInputType.emailAddress,
                          enabled: !_cargando,
                          decoration: const InputDecoration(
                            labelText: "Correo electrónico",
                            prefixIcon: Icon(Icons.mail_outline),
                          ),
                        ),
                        const SizedBox(height: 16),
                        TextField(
                          controller: _passwordController,
                          obscureText: _ocultarPassword,
                          enabled: !_cargando,
                          onSubmitted: (_) => _loginConEmail(),
                          decoration: InputDecoration(
                            labelText: "Contraseña",
                            prefixIcon: const Icon(Icons.lock_outline),
                            suffixIcon: IconButton(
                              icon: Icon(_ocultarPassword
                                  ? Icons.visibility_off
                                  : Icons.visibility),
                              onPressed: () => setState(
                                  () => _ocultarPassword = !_ocultarPassword),
                            ),
                          ),
                        ),
                        const SizedBox(height: 12),
                        CheckboxListTile(
                          value: _recordarCorreo,
                          onChanged: _cargando
                              ? null
                              : (v) =>
                                  setState(() => _recordarCorreo = v ?? false),
                          title: const Text('Recordar mi correo',
                              style: TextStyle(fontSize: 14)),
                          controlAffinity: ListTileControlAffinity.leading,
                          contentPadding: EdgeInsets.zero,
                          dense: true,
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 20),

                  FilledButton(
                    onPressed: _cargando ? null : _loginConEmail,
                    child: _cargando
                        ? const SizedBox(
                            width: 22,
                            height: 22,
                            child: CircularProgressIndicator(strokeWidth: 2.5),
                          )
                        : const Text("Iniciar sesión"),
                  ),
                  const SizedBox(height: 16),
                  OutlinedButton(
                    style: OutlinedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(vertical: 15),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(AppTheme.radio),
                      ),
                    ),
                    onPressed: _cargando ? null : _registrarConEmail,
                    child: const Text("Crear cuenta"),
                  ),

                  const SizedBox(height: 28),
                  Row(
                    children: [
                      Expanded(
                        child: Divider(
                          color: AppTheme.jade.withValues(alpha: 0.18),
                        ),
                      ),
                      Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 16),
                        child: Text(
                          "o",
                          style: TextStyle(
                            color: AppTheme.jade,
                            fontSize: 13,
                            letterSpacing: 1,
                          ),
                        ),
                      ),
                      Expanded(
                        child: Divider(
                          color: AppTheme.jade.withValues(alpha: 0.18),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 28),

                  Container(
                    decoration: BoxDecoration(
                      color: AppTheme.celadon.withValues(alpha: 0.08),
                      borderRadius: BorderRadius.circular(AppTheme.radio),
                      border: Border.all(
                        color: AppTheme.celadon.withValues(alpha: 0.18),
                        width: 1,
                      ),
                    ),
                    child: OutlinedButton.icon(
                      style: OutlinedButton.styleFrom(
                        foregroundColor: AppTheme.texto,
                        padding: const EdgeInsets.symmetric(vertical: 15),
                        side: BorderSide.none,
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(AppTheme.radio),
                        ),
                      ),
                      onPressed: _cargando ? null : _loginConGoogle,
                      icon: const Icon(Icons.g_mobiledata, size: 28),
                      label: const Text("Continuar con Google"),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
