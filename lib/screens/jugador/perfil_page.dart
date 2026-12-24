import 'package:flutter/material.dart';

import '../../models/intento_nivel.dart';
import '../../models/usuario.dart';
import '../../services/auth_service.dart';
import '../../services/firestore_service.dart';
import '../../services/progresion_service.dart';
import '../../theme/app_theme.dart';
import '../../utils/avatar_partes.dart';
import '../../widgets/avatar_jugador.dart';
import '../../widgets/avatar_modular.dart';
import '../login/login_page.dart';
import '../push_in_game/pushCounterPage.dart';

/// Pestaña de perfil: avatar personalizable, progresión, stats, historial
/// de entrenamientos (intentos de nivel), entrenamiento libre y logout.
class PerfilTab extends StatefulWidget {
  final Usuario usuario;

  /// Avisar al padre (HomeJugadorPage) que el usuario cambió en Firestore.
  final Future<void> Function()? onActualizado;

  const PerfilTab({super.key, required this.usuario, this.onActualizado});

  @override
  State<PerfilTab> createState() => _PerfilTabState();
}

class _PerfilTabState extends State<PerfilTab> {
  final _firestore = FirestoreService();
  final _auth = AuthService();

  late Future<_DatosHistorial> _historial = _cargarHistorial();

  @override
  void didUpdateWidget(covariant PerfilTab oldWidget) {
    super.didUpdateWidget(oldWidget);
    // La XP cambia tras cada combate: recargar el historial.
    if (oldWidget.usuario.experiencia != widget.usuario.experiencia) {
      _historial = _cargarHistorial();
    }
  }

  Future<_DatosHistorial> _cargarHistorial() async {
    final intentos = await _firestore.obtenerIntentosNivel(widget.usuario.uid);
    final niveles = await _firestore.escucharNiveles().first;
    return _DatosHistorial(
      intentos: intentos.take(20).toList(),
      nombresNiveles: {for (final n in niveles) n.id: n.nombre},
    );
  }

  String _cap(String s) => s.isEmpty ? s : '${s[0].toUpperCase()}${s.substring(1)}';

  Future<void> _editarAvatar() async {
    // Estado local del editor: parte por slot + tintes (con defaults si faltan).
    final partes = {
      ...AvatarPartes.partesDefault(),
      ...widget.usuario.avatarPartes,
    };
    final tintes = {
      ...AvatarPartes.tintesDefault,
      ...widget.usuario.avatarTintes,
    };
    var slotSel = AvatarPartes.ordenZ.first;

    final guardado = await showModalBottomSheet<bool>(
      context: context,
      showDragHandle: true,
      isScrollControlled: true,
      backgroundColor: AppTheme.fondo,
      builder: (sheetContext) => StatefulBuilder(
        builder: (context, setSheetState) => DraggableScrollableSheet(
          expand: false,
          initialChildSize: 0.85,
          maxChildSize: 0.95,
          builder: (context, scroll) => SingleChildScrollView(
            controller: scroll,
            padding: const EdgeInsets.fromLTRB(20, 0, 20, 24),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const Text('Crea tu guerrero',
                    textAlign: TextAlign.center,
                    style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                        color: AppTheme.texto)),
                const SizedBox(height: 12),
                // Preview en vivo.
                Center(
                  child: Container(
                    width: 170,
                    height: 170,
                    decoration: BoxDecoration(
                      color: Colors.black.withValues(alpha: 0.25),
                      borderRadius: BorderRadius.circular(AppTheme.radio),
                      border: Border.all(
                          color: AppTheme.celadon.withValues(alpha: 0.4)),
                    ),
                    child: AvatarModular(partes: partes, tintes: tintes, tamano: 170),
                  ),
                ),
                const SizedBox(height: 16),
                // Selector de slot.
                SingleChildScrollView(
                  scrollDirection: Axis.horizontal,
                  child: Row(
                    children: [
                      for (final slot in AvatarPartes.ordenZ)
                        Padding(
                          padding: const EdgeInsets.only(right: 8),
                          child: ChoiceChip(
                            label: Text(AvatarPartes.etiquetaSlot[slot] ?? slot),
                            selected: slotSel == slot,
                            onSelected: (_) => setSheetState(() => slotSel = slot),
                          ),
                        ),
                    ],
                  ),
                ),
                const SizedBox(height: 12),
                // Opciones de la parte del slot seleccionado.
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    for (final id in AvatarPartes.partes[slotSel]!)
                      ChoiceChip(
                        label: Text(_cap(id)),
                        selected: partes[slotSel] == id,
                        onSelected: (_) => setSheetState(() => partes[slotSel] = id),
                      ),
                  ],
                ),
                const SizedBox(height: 20),
                const Text('Colores',
                    style: TextStyle(
                        fontWeight: FontWeight.bold, color: AppTheme.texto)),
                const SizedBox(height: 8),
                for (final tinteKey in AvatarPartes.tintesDefault.keys) ...[
                  Padding(
                    padding: const EdgeInsets.only(top: 8, bottom: 4),
                    child: Text(AvatarPartes.etiquetaTinte[tinteKey] ?? tinteKey,
                        style: const TextStyle(color: AppTheme.jade, fontSize: 13)),
                  ),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      for (final hex in AvatarPartes.paleta)
                        GestureDetector(
                          onTap: () => setSheetState(() => tintes[tinteKey] = hex),
                          child: Container(
                            width: 30,
                            height: 30,
                            decoration: BoxDecoration(
                              color: AvatarPartes.color(hex),
                              shape: BoxShape.circle,
                              border: tintes[tinteKey] == hex
                                  ? Border.all(color: AppTheme.celadon, width: 3)
                                  : Border.all(
                                      color: AppTheme.jade.withValues(alpha: 0.4)),
                            ),
                          ),
                        ),
                    ],
                  ),
                ],
                const SizedBox(height: 24),
                FilledButton(
                  onPressed: () => Navigator.of(sheetContext).pop(true),
                  child: const Text('Guardar guerrero'),
                ),
              ],
            ),
          ),
        ),
      ),
    );

    if (guardado != true || !mounted) return;

    widget.usuario.avatarPartes = partes;
    widget.usuario.avatarTintes = tintes;
    // Máscara: solo campos de avatar (los económicos los controla el servidor).
    await _firestore.actualizarCamposUsuario(widget.usuario.uid, {
      'avatar_partes': partes,
      'avatar_tintes': tintes,
    });
    await widget.onActualizado?.call();
    if (mounted) setState(() {});
  }

  Future<void> _logout() async {
    await _auth.logout();
    if (!mounted) return;
    Navigator.of(context).pushAndRemoveUntil(
      MaterialPageRoute(builder: (_) => const LoginPage()),
      (route) => false,
    );
  }

  @override
  Widget build(BuildContext context) {
    final usuario = widget.usuario;
    return SafeArea(
      child: ListView(
        padding: const EdgeInsets.fromLTRB(20, 16, 20, 32),
        children: [
          _buildHeader(usuario),
          const SizedBox(height: 20),
          _buildStats(usuario),
          const SizedBox(height: 20),
          Row(
            children: [
              Expanded(
                child: FilledButton.icon(
                  onPressed: () => Navigator.of(context).push(
                    MaterialPageRoute(
                        builder: (_) => const PushUpCounterPage()),
                  ),
                  icon: const Icon(Icons.fitness_center),
                  label: const Text('Entrenamiento libre'),
                ),
              ),
              const SizedBox(width: 12),
              IconButton.outlined(
                tooltip: 'Cerrar sesión',
                onPressed: _logout,
                icon: const Icon(Icons.logout),
              ),
            ],
          ),
          const SizedBox(height: 28),
          const Text(
            'HISTORIAL DE ENTRENAMIENTOS',
            style: TextStyle(
              fontWeight: FontWeight.bold,
              letterSpacing: 1.2,
              color: AppTheme.primario,
            ),
          ),
          const SizedBox(height: 12),
          _buildHistorial(),
        ],
      ),
    );
  }

  Widget _buildHeader(Usuario usuario) {
    final xpDentro = ProgresionService.xpDentroDelNivel(usuario.experiencia);
    final xpParaSubir = ProgresionService.xpParaSubir(usuario.nivelJugador);

    return Container(
      padding: const EdgeInsets.all(24),
      decoration: BoxDecoration(
        gradient: AppTheme.gradienteHeroe,
        borderRadius: BorderRadius.circular(AppTheme.radioGrande),
        border: Border.all(
          color: AppTheme.celadon.withValues(alpha: 0.15),
          width: 1,
        ),
        boxShadow: [
          BoxShadow(
            color: AppTheme.celadon.withValues(alpha: 0.18),
            blurRadius: 20,
            offset: const Offset(0, 8),
          ),
        ],
      ),
      child: Column(
        children: [
          GestureDetector(
            onTap: _editarAvatar,
            child: Stack(
              children: [
                AvatarJugador(usuario: usuario, radio: 36),
                Positioned(
                  right: 0,
                  bottom: 0,
                  child: Container(
                    padding: const EdgeInsets.all(4),
                    decoration: const BoxDecoration(
                      color: Colors.black54,
                      shape: BoxShape.circle,
                    ),
                    child: const Icon(Icons.edit, size: 14, color: Colors.white),
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 12),
          Text(
            usuario.nombre,
            style: const TextStyle(
                fontSize: 20, fontWeight: FontWeight.bold, color: Colors.white),
          ),
          const SizedBox(height: 2),
          Text(
            usuario.correo,
            style: TextStyle(
                color: Colors.white.withValues(alpha: 0.75), fontSize: 12),
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              Text(
                'Nv ${usuario.nivelJugador}',
                style: const TextStyle(
                    color: Colors.white, fontWeight: FontWeight.bold),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(8),
                  child: LinearProgressIndicator(
                    value: xpParaSubir == 0 ? 0 : xpDentro / xpParaSubir,
                    minHeight: 10,
                    backgroundColor: Colors.white24,
                    valueColor:
                        const AlwaysStoppedAnimation(AppTheme.acento),
                  ),
                ),
              ),
              const SizedBox(width: 12),
              Text(
                '$xpDentro/$xpParaSubir',
                style: TextStyle(
                    color: Colors.white.withValues(alpha: 0.75), fontSize: 12),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildStats(Usuario usuario) {
    return Row(
      children: [
        _statCard(Icons.monetization_on, '${usuario.monedas}', 'Monedas',
            AppTheme.acento),
        const SizedBox(width: 16),
        _statCard(Icons.local_fire_department, '${usuario.racha}', 'Racha',
            AppTheme.primario),
        const SizedBox(width: 16),
        _statCard(Icons.auto_awesome, '${usuario.experiencia}', 'XP total',
            AppTheme.teal),
      ],
    );
  }

  Widget _statCard(IconData icono, String valor, String etiqueta, Color color) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: AppTheme.superficie,
          borderRadius: BorderRadius.circular(18),
          border: Border.all(
            color: AppTheme.celadon.withValues(alpha: 0.12),
            width: 1,
          ),
        ),
        child: Column(
          children: [
            Icon(icono, color: color, size: 26),
            const SizedBox(height: 8),
            Text(valor,
                style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                    color: AppTheme.texto)),
            const SizedBox(height: 2),
            Text(etiqueta,
                style: const TextStyle(fontSize: 11, color: AppTheme.jade)),
          ],
        ),
      ),
    );
  }

  Widget _buildHistorial() {
    return FutureBuilder<_DatosHistorial>(
      future: _historial,
      builder: (context, snapshot) {
        if (snapshot.hasError) {
          return Text('No se pudo cargar el historial: ${snapshot.error}');
        }
        if (!snapshot.hasData) {
          return const Padding(
            padding: EdgeInsets.all(32),
            child: Center(child: CircularProgressIndicator()),
          );
        }
        final datos = snapshot.data!;
        if (datos.intentos.isEmpty) {
          return Container(
            padding: const EdgeInsets.all(32),
            decoration: BoxDecoration(
              color: AppTheme.superficieAlta,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(
                color: AppTheme.celadon.withValues(alpha: 0.18),
                width: 1,
              ),
            ),
            child: const Center(
              child: Text('Todavía no has entrenado.\n¡Juega tu primer nivel!',
                  textAlign: TextAlign.center,
                  style: TextStyle(color: AppTheme.jade)),
            ),
          );
        }

        return Column(
          children: [for (final intento in datos.intentos) _cardIntento(intento, datos)],
        );
      },
    );
  }

  Widget _cardIntento(IntentoNivel intento, _DatosHistorial datos) {
    final fecha = intento.fecha.toDate();
    final fechaTexto =
        '${fecha.day.toString().padLeft(2, '0')}/${fecha.month.toString().padLeft(2, '0')}/${fecha.year}';
    final minutos = intento.duracionSegundos ~/ 60;
    final segundos = intento.duracionSegundos % 60;

    return Card(
      margin: const EdgeInsets.symmetric(vertical: 8),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(AppTheme.radio),
        side: BorderSide(
          color: AppTheme.celadon.withValues(alpha: 0.12),
          width: 1,
        ),
      ),
      child: ListTile(
        leading: Icon(
          intento.victoria ? Icons.emoji_events : Icons.heart_broken,
          color: intento.victoria ? AppTheme.exito : AppTheme.peligro,
        ),
        title: Text(datos.nombresNiveles[intento.nivelId] ?? intento.nivelId),
        subtitle: Text(
            '$fechaTexto · ${intento.aciertos} reps · ${minutos}m ${segundos}s',
            style: const TextStyle(color: AppTheme.jade)),
        trailing: Text(
          intento.victoria ? 'Victoria' : 'Derrota',
          style: TextStyle(
            color: intento.victoria ? AppTheme.exito : AppTheme.peligro,
            fontWeight: FontWeight.bold,
          ),
        ),
      ),
    );
  }
}

class _DatosHistorial {
  final List<IntentoNivel> intentos;
  final Map<String, String> nombresNiveles;

  _DatosHistorial({required this.intentos, required this.nombresNiveles});
}
