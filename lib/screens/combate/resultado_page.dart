import 'package:flutter/material.dart';

import '../../models/nivel.dart';
import '../../models/usuario.dart';
import '../../services/progresion_service.dart';
import '../../theme/app_theme.dart';
import '../jugador/home_jugador_page.dart';

/// Pantalla de fin de combate: registra el intento, aplica recompensas
/// (XP, monedas, racha) y muestra el resumen.
class ResultadoPage extends StatefulWidget {
  final Nivel nivel;
  final Usuario usuario;
  final bool victoria;
  final int reps;
  final int perfectos;
  final int desaciertos;
  final int duracionSegundos;

  /// Bonus de recompensa por eventos (ej. flaqueza: +0.2 si no se rindió).
  final double bonusRecompensa;

  /// Enemigos vencidos en este combate, aunque al final se haya perdido.
  final int enemigosDerrotados;

  const ResultadoPage({
    super.key,
    required this.nivel,
    required this.usuario,
    required this.victoria,
    required this.reps,
    this.perfectos = 0,
    this.desaciertos = 0,
    required this.duracionSegundos,
    this.bonusRecompensa = 0,
    this.enemigosDerrotados = 0,
  });

  @override
  State<ResultadoPage> createState() => _ResultadoPageState();
}

class _ResultadoPageState extends State<ResultadoPage> {
  final _progresion = ProgresionService();

  ResultadoProgresion? _resultado;
  String? _error;

  @override
  void initState() {
    super.initState();
    _aplicarProgresion();
  }

  Future<void> _aplicarProgresion() async {
    try {
      final resultado = await _progresion.registrarResultado(
        usuario: widget.usuario,
        nivel: widget.nivel,
        victoria: widget.victoria,
        reps: widget.reps,
        perfectos: widget.perfectos,
        desaciertos: widget.desaciertos,
        duracionSegundos: widget.duracionSegundos,
        bonusRecompensa: widget.bonusRecompensa,
        enemigosDerrotados: widget.enemigosDerrotados,
      );
      if (mounted) setState(() => _resultado = resultado);
    } catch (e) {
      if (mounted) {
        setState(() => _error = 'No se pudo guardar el progreso: $e');
      }
    }
  }

  void _volverAlMapa() {
    final usuario = _resultado?.usuario ?? widget.usuario;
    Navigator.of(context).pushAndRemoveUntil(
      MaterialPageRoute(builder: (_) => HomeJugadorPage(usuario: usuario)),
      (route) => false,
    );
  }

  @override
  Widget build(BuildContext context) {
    final victoria = widget.victoria;
    final color = victoria ? AppTheme.exito : AppTheme.peligro;

    return PopScope(
      canPop: false, // el combate ya terminó: solo se sale por "Volver al mapa"
      child: Scaffold(
        backgroundColor: AppTheme.fondo,
        body: SafeArea(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(24),
            child: ConstrainedBox(
              constraints: BoxConstraints(
                minHeight: MediaQuery.of(context).size.height -
                    MediaQuery.of(context).padding.vertical,
              ),
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Container(
                    padding: const EdgeInsets.symmetric(
                        horizontal: 24, vertical: 28),
                    decoration: BoxDecoration(
                      gradient: LinearGradient(
                        begin: Alignment.topLeft,
                        end: Alignment.bottomRight,
                        colors: [
                          AppTheme.primario.withValues(alpha: 0.10),
                          AppTheme.celadon.withValues(alpha: 0.04),
                        ],
                      ),
                      borderRadius:
                          BorderRadius.circular(AppTheme.radioGrande),
                      border: Border.all(
                        color: AppTheme.celadon.withValues(alpha: 0.30),
                        width: 1.2,
                      ),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Icon(
                          victoria ? Icons.emoji_events : Icons.heart_broken,
                          size: 96,
                          color: color,
                        ),
                        const SizedBox(height: 16),
                        Text(
                          victoria ? '¡VICTORIA!' : 'DERROTA',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontSize: 36,
                            fontWeight: FontWeight.bold,
                            color: color,
                          ),
                        ),
                        const SizedBox(height: 12),
                        Text(
                          widget.nivel.nombre,
                          textAlign: TextAlign.center,
                          style: const TextStyle(
                              color: AppTheme.jade, fontSize: 16),
                        ),
                        const SizedBox(height: 28),
                        _filaStat(Icons.fitness_center, 'Repeticiones',
                            '${widget.reps}'),
                        _filaStat(
                          Icons.schedule,
                          'Duración',
                          '${(widget.duracionSegundos ~/ 60).toString().padLeft(2, '0')}:${(widget.duracionSegundos % 60).toString().padLeft(2, '0')}',
                        ),
                        Container(
                          height: 1.5,
                          margin:
                              const EdgeInsets.symmetric(vertical: 20),
                          decoration: BoxDecoration(
                            borderRadius: BorderRadius.circular(2),
                            gradient: LinearGradient(
                              colors: [
                                AppTheme.celadon.withValues(alpha: 0.0),
                                AppTheme.celadon.withValues(alpha: 0.45),
                                AppTheme.celadon.withValues(alpha: 0.0),
                              ],
                            ),
                          ),
                        ),
                        if (_error != null) ...[
                          Text(_error!,
                              textAlign: TextAlign.center,
                              style: const TextStyle(color: AppTheme.peligro)),
                          TextButton(
                            onPressed: () {
                              setState(() => _error = null);
                              _aplicarProgresion();
                            },
                            child: const Text('Reintentar'),
                          ),
                        ] else if (_resultado == null)
                          const Center(child: CircularProgressIndicator())
                        else ...[
                          _filaStat(Icons.auto_awesome, 'Experiencia',
                              '+${_resultado!.xpGanada} XP'),
                          _filaStat(Icons.monetization_on, 'Monedas',
                              '+${_resultado!.monedasGanadas}'),
                          _filaStat(Icons.local_fire_department, 'Racha',
                              '${_resultado!.racha} día(s)'),
                          if (widget.victoria && widget.bonusRecompensa > 0)
                            _filaStat(Icons.psychology, 'Bonus de aguante',
                                '+${(widget.bonusRecompensa * 100).round()}%'),
                          if (widget.enemigosDerrotados > 0)
                            _filaStat(Icons.sports_mma, 'Enemigos derrotados',
                                '+${widget.enemigosDerrotados}'),
                          if (_resultado!.subioDeNivel) ...[
                            const SizedBox(height: 20),
                            Container(
                              padding: const EdgeInsets.all(16),
                              decoration: BoxDecoration(
                                color:
                                    AppTheme.acento.withValues(alpha: 0.15),
                                borderRadius:
                                    BorderRadius.circular(AppTheme.radio),
                                border: Border.all(
                                    color: AppTheme.acento, width: 1.2),
                              ),
                              child: Text(
                                '⬆ ¡Subiste al nivel ${_resultado!.nivelNuevo}!',
                                textAlign: TextAlign.center,
                                style: const TextStyle(
                                  color: AppTheme.acento,
                                  fontSize: 18,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                            ),
                          ],
                        ],
                      ],
                    ),
                  ),
                  const SizedBox(height: 32),
                  FilledButton(
                    style: FilledButton.styleFrom(
                      padding: const EdgeInsets.symmetric(vertical: 16),
                    ),
                    // No salir hasta que el progreso esté guardado (o haya fallado).
                    onPressed: (_resultado != null || _error != null)
                        ? _volverAlMapa
                        : null,
                    child: const Text('Volver al mapa',
                        style: TextStyle(fontSize: 18)),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _filaStat(IconData icono, String etiqueta, String valor) {
    // Las ganancias (valores con '+') se resaltan en primario (legible sobre claro).
    final esGanancia = valor.startsWith('+');
    final colorValor = esGanancia ? AppTheme.primario : AppTheme.texto;
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 12),
      child: Row(
        children: [
          Icon(icono,
              color: esGanancia ? AppTheme.primario : AppTheme.jade, size: 22),
          const SizedBox(width: 14),
          Expanded(
            child: Text(etiqueta,
                style: const TextStyle(color: AppTheme.jade, fontSize: 16)),
          ),
          Text(valor,
              style: TextStyle(
                  color: colorValor,
                  fontSize: 16,
                  fontWeight: FontWeight.bold)),
        ],
      ),
    );
  }
}
