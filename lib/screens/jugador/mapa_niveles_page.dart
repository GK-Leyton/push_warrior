import 'package:flutter/material.dart';

import '../../models/nivel.dart';
import '../../models/usuario.dart';
import '../../services/firestore_service.dart';
import '../../services/progresion_service.dart';
import '../../theme/app_theme.dart';
import '../../widgets/avatar_jugador.dart';
import 'mundo_niveles_page.dart';

/// Pestaña del mapa: cabecera con la progresión del jugador y los niveles
/// agrupados en MUNDOS (por etapa). Cada mundo abre un sendero de niveles.
class MapaNivelesTab extends StatefulWidget {
  final Usuario usuario;
  final Future<void> Function(Nivel nivel) onJugar;

  const MapaNivelesTab({
    super.key,
    required this.usuario,
    required this.onJugar,
  });

  @override
  State<MapaNivelesTab> createState() => _MapaNivelesTabState();
}

/// Un mundo: la etapa y sus niveles en orden.
class _Mundo {
  final String etapa;
  final List<Nivel> niveles;
  _Mundo(this.etapa, this.niveles);
}

class _MapaNivelesTabState extends State<MapaNivelesTab> {
  final _firestore = FirestoreService();

  // Acentos rotativos e íconos para dar variedad a los mundos.
  static const _coloresMundo = [
    AppTheme.primario,
    AppTheme.teal,
    AppTheme.exito,
    Color(0xFF45C29C),
    Color(0xFF3DA0C2),
    Color(0xFF8E7CDB),
  ];
  static const _iconosMundo = [
    Icons.grass,
    Icons.park,
    Icons.terrain,
    Icons.castle,
    Icons.local_fire_department,
    Icons.ac_unit,
    Icons.auto_awesome,
  ];

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: Column(
        children: [
          _buildHeaderJugador(),
          Expanded(child: _buildMundos()),
        ],
      ),
    );
  }

  Widget _buildHeaderJugador() {
    final usuario = widget.usuario;
    final xpDentro = ProgresionService.xpDentroDelNivel(usuario.experiencia);
    final xpParaSubir = ProgresionService.xpParaSubir(usuario.nivelJugador);

    return Container(
      margin: const EdgeInsets.fromLTRB(16, 16, 16, 8),
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        gradient: AppTheme.gradienteHeroe,
        borderRadius: BorderRadius.circular(AppTheme.radioGrande),
        boxShadow: [
          BoxShadow(
            color: AppTheme.primario.withValues(alpha: 0.25),
            blurRadius: 16,
            offset: const Offset(0, 6),
          ),
        ],
      ),
      child: Column(
        children: [
          Row(
            children: [
              AvatarJugador(usuario: usuario, radio: 24),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      usuario.nombre,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(
                          color: Colors.white,
                          fontSize: 18,
                          fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 2),
                    Text(
                      'Nivel ${usuario.nivelJugador}',
                      style: TextStyle(
                          color: Colors.white.withValues(alpha: 0.85),
                          fontSize: 13),
                    ),
                  ],
                ),
              ),
              _chipStat(Icons.monetization_on, '${usuario.monedas}',
                  AppTheme.acento),
              const SizedBox(width: 8),
              _chipStat(Icons.local_fire_department, '${usuario.racha}',
                  AppTheme.peligro),
            ],
          ),
          const SizedBox(height: 16),
          ClipRRect(
            borderRadius: BorderRadius.circular(8),
            child: LinearProgressIndicator(
              value: xpParaSubir == 0 ? 0 : xpDentro / xpParaSubir,
              minHeight: 10,
              backgroundColor: Colors.white.withValues(alpha: 0.30),
              valueColor: const AlwaysStoppedAnimation(Colors.white),
            ),
          ),
          const SizedBox(height: 8),
          Align(
            alignment: Alignment.centerRight,
            child: Text(
              '$xpDentro / $xpParaSubir XP',
              style: TextStyle(
                  color: Colors.white.withValues(alpha: 0.85), fontSize: 13),
            ),
          ),
        ],
      ),
    );
  }

  Widget _chipStat(IconData icono, String valor, Color color) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icono, color: color, size: 16),
          const SizedBox(width: 6),
          Text(valor,
              style: const TextStyle(
                  color: AppTheme.texto, fontWeight: FontWeight.bold)),
        ],
      ),
    );
  }

  Widget _buildMundos() {
    return StreamBuilder<List<Nivel>>(
      stream: _firestore.escucharNiveles(),
      builder: (context, snapshot) {
        if (snapshot.hasError) {
          return Center(
              child: Text('Error al cargar niveles: ${snapshot.error}'));
        }
        if (!snapshot.hasData) {
          return const Center(child: CircularProgressIndicator());
        }
        final niveles = snapshot.data!;
        if (niveles.isEmpty) {
          return const Center(
            child: Text('Aún no hay niveles disponibles.\n¡Vuelve pronto!',
                textAlign: TextAlign.center),
          );
        }

        // Agrupar por etapa preservando el orden de juego.
        final mundos = <_Mundo>[];
        for (final nivel in niveles) {
          if (mundos.isEmpty || mundos.last.etapa != nivel.etapa) {
            mundos.add(_Mundo(nivel.etapa, [nivel]));
          } else {
            mundos.last.niveles.add(nivel);
          }
        }

        return GridView.builder(
          padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
          gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: 2,
            mainAxisSpacing: 14,
            crossAxisSpacing: 14,
            childAspectRatio: 0.92,
          ),
          itemCount: mundos.length,
          itemBuilder: (context, i) => _tarjetaMundo(
            mundos[i],
            _coloresMundo[i % _coloresMundo.length],
            _iconosMundo[i % _iconosMundo.length],
          ),
        );
      },
    );
  }

  Widget _tarjetaMundo(_Mundo mundo, Color color, IconData icono) {
    final total = mundo.niveles.length;
    final desbloqueados = mundo.niveles
        .where((n) => widget.usuario.nivelJugador >= n.nivelMinimoJugador)
        .length;
    final bloqueado = desbloqueados == 0;
    final minReq = mundo.niveles
        .map((n) => n.nivelMinimoJugador)
        .reduce((a, b) => a < b ? a : b);
    final progreso = total == 0 ? 0.0 : desbloqueados / total;

    return GestureDetector(
      onTap: () => Navigator.of(context).push(
        MaterialPageRoute(
          builder: (_) => MundoNivelesPage(
            etapa: mundo.etapa,
            niveles: mundo.niveles,
            usuario: widget.usuario,
            onJugar: widget.onJugar,
            color: color,
          ),
        ),
      ),
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: AppTheme.superficie,
          borderRadius: BorderRadius.circular(AppTheme.radioGrande),
          border: Border.all(color: color.withValues(alpha: 0.35), width: 1.4),
          boxShadow: [
            BoxShadow(
              color: color.withValues(alpha: 0.14),
              blurRadius: 12,
              offset: const Offset(0, 5),
            ),
          ],
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  width: 46,
                  height: 46,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    gradient: LinearGradient(
                      begin: Alignment.topLeft,
                      end: Alignment.bottomRight,
                      colors: [AppTheme.celadon, color],
                    ),
                  ),
                  child: Icon(
                    bloqueado ? Icons.lock : icono,
                    color: Colors.white,
                    size: 24,
                  ),
                ),
                const Spacer(),
                if (!bloqueado && desbloqueados == total)
                  const Icon(Icons.verified, color: AppTheme.exito, size: 22),
              ],
            ),
            const SizedBox(height: 12),
            Text(
              mundo.etapa.isEmpty ? 'Niveles' : mundo.etapa,
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.bold,
                color: AppTheme.texto,
                height: 1.15,
              ),
            ),
            const SizedBox(height: 4),
            Text(
              bloqueado ? 'Requiere nivel $minReq' : '$total niveles',
              style: TextStyle(color: AppTheme.jade, fontSize: 12.5),
            ),
            const Spacer(),
            ClipRRect(
              borderRadius: BorderRadius.circular(6),
              child: LinearProgressIndicator(
                value: progreso,
                minHeight: 7,
                backgroundColor: AppTheme.superficieAlta,
                valueColor: AlwaysStoppedAnimation(color),
              ),
            ),
            const SizedBox(height: 6),
            Text(
              bloqueado ? 'Bloqueado' : '$desbloqueados / $total desbloqueados',
              style: TextStyle(color: AppTheme.jade, fontSize: 11.5),
            ),
          ],
        ),
      ),
    );
  }
}
