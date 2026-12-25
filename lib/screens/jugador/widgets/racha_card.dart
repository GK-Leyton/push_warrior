import 'package:flutter/material.dart';

import '../../../services/pasos_service.dart';
import '../../../theme/app_theme.dart';
import '../../../utils/esfuerzo.dart';
import '../../../utils/periodo_pasos.dart';
import '../../../utils/racha_pasos.dart';
import 'calendario_pasos.dart';

/// Racha, avance del objetivo de hoy y la semana.
class RachaCard extends StatelessWidget {
  final EstadoPasos estado;
  final Objetivos objetivos;
  final VoidCallback alCambiarObjetivo;

  /// Si se indica, la semana aparece y la tarjeta abre el calendario.
  final VoidCallback? alAbrir;

  const RachaCard({
    super.key,
    required this.estado,
    required this.objetivos,
    required this.alCambiarObjetivo,
    this.alAbrir,
  });

  @override
  Widget build(BuildContext context) {
    final hoy = estado.fecha;
    final meta = objetivos.para(hoy);
    return Material(
      color: AppTheme.superficie,
      borderRadius: BorderRadius.circular(AppTheme.radio),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: meta == null ? alCambiarObjetivo : alAbrir,
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: meta == null ? _invitacion() : _racha(meta, hoy),
        ),
      ),
    );
  }

  Widget _invitacion() => Column(
    children: [
      const Icon(Icons.flag_rounded, color: AppTheme.primario, size: 36),
      const SizedBox(height: 8),
      const Text(
        'Ponte un objetivo diario y empieza tu racha',
        textAlign: TextAlign.center,
        style: TextStyle(
          color: AppTheme.texto,
          fontSize: 16,
          fontWeight: FontWeight.bold,
        ),
      ),
      const SizedBox(height: 4),
      const Text(
        'Un mal día no la borra: tendrás días de descanso.',
        textAlign: TextAlign.center,
        style: TextStyle(color: AppTheme.jade),
      ),
      const SizedBox(height: 12),
      FilledButton(
        onPressed: alCambiarObjetivo,
        child: const Text('Elegir objetivo'),
      ),
    ],
  );

  Widget _racha(int meta, String hoy) {
    final r = RachaPasos(estado.porDia, hoy, objetivos);
    final d = DateTime.parse(hoy);
    final semana = PeriodoPasos(TipoPeriodo.semana, d, 0, const {});
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Icon(
              Icons.local_fire_department,
              size: 44,
              color: r.actual > 0 ? AppTheme.acento : AppTheme.jade,
            ),
            const SizedBox(width: 8),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    r.actual == 0
                        ? 'Empieza tu racha'
                        : 'Racha de ${RachaPasos.texto(r.actual)}',
                    style: const TextStyle(
                      color: AppTheme.texto,
                      fontSize: 19,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  if (r.mejor > 0)
                    Text(
                      'Mejor: ${RachaPasos.texto(r.mejor)}',
                      style: const TextStyle(color: AppTheme.jade),
                    ),
                ],
              ),
            ),
            Semantics(
              label: 'Días de descanso: ${r.descansos}',
              excludeSemantics: true,
              child: Column(
                children: [
                  Row(
                    children: [
                      for (var i = 0; i < RachaPasos.maxDescansos; i++)
                        Icon(
                          i < r.descansos
                              ? Icons.bedtime_rounded
                              : Icons.bedtime_outlined,
                          size: 18,
                          color: i < r.descansos
                              ? const Color(0xFF5B7DB8)
                              : AppTheme.jade.withValues(alpha: .4),
                        ),
                    ],
                  ),
                  const Text(
                    'descansos',
                    style: TextStyle(color: AppTheme.jade, fontSize: 12),
                  ),
                ],
              ),
            ),
          ],
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            Expanded(
              child: Text.rich(
                TextSpan(
                  text: 'Hoy ',
                  style: const TextStyle(color: AppTheme.jade),
                  children: [
                    TextSpan(
                      text: '${miles(estado.pasos)}/${miles(meta)}',
                      style: const TextStyle(
                        color: AppTheme.texto,
                        fontSize: 16,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            IconButton(
              tooltip: 'Cambiar objetivo',
              visualDensity: VisualDensity.compact,
              onPressed: alCambiarObjetivo,
              icon: const Icon(Icons.edit_outlined, size: 20, color: AppTheme.jade),
            ),
          ],
        ),
        ClipRRect(
          borderRadius: BorderRadius.circular(6),
          child: LinearProgressIndicator(
            value: (estado.pasos / meta).clamp(0, 1),
            minHeight: 10,
            color: estado.pasos >= meta ? AppTheme.exito : AppTheme.primario,
            backgroundColor: AppTheme.superficieAlta,
            semanticsLabel: 'Objetivo de hoy',
          ),
        ),
        const SizedBox(height: 8),
        Text(
          r.animo(estado.pasos, meta),
          style: const TextStyle(color: AppTheme.jade),
        ),
        if (objetivos.elegido! > meta)
          Text(
            'Desde mañana: ${miles(objetivos.elegido!)} pasos.',
            style: const TextStyle(color: AppTheme.jade),
          ),
        if (alAbrir != null) ...[
          const SizedBox(height: 8),
          Row(
            children: [
              for (var i = 0; i < 7; i++)
                Expanded(
                  child: DiaPasos(
                    rotulo: 'LMXJVSD'[i],
                    descripcion: PeriodoPasos.textoDia(semana.fecha(i)),
                    estado: r.estado(PeriodoPasos.clave(semana.fecha(i)), hoy),
                  ),
                ),
            ],
          ),
        ],
      ],
    );
  }
}
