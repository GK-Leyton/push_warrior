import 'package:flutter/material.dart';

import '../../../theme/app_theme.dart';
import '../../../utils/periodo_pasos.dart';
import '../../../utils/racha_pasos.dart';

/// Color, icono y nombre de cada estado. Ninguno se distingue solo por color.
({Color fondo, Color borde, Color tinta, IconData? icono, String nombre})
aspectoDia(EstadoDia e) => switch (e) {
  EstadoDia.cumplido => (
    fondo: AppTheme.primario,
    borde: AppTheme.primario,
    tinta: Colors.white,
    icono: Icons.check_rounded,
    nombre: 'Cumplido',
  ),
  EstadoDia.casi => (
    fondo: AppTheme.celadon.withValues(alpha: .45),
    borde: AppTheme.celadon,
    tinta: AppTheme.texto,
    icono: Icons.star_half_rounded,
    nombre: 'Más de la mitad',
  ),
  EstadoDia.descanso => (
    fondo: const Color(0xFFDCE6F7),
    borde: const Color(0xFF9DB4DD),
    tinta: const Color(0xFF34507F),
    icono: Icons.bedtime_rounded,
    nombre: 'Descanso usado',
  ),
  EstadoDia.noCumplido => (
    fondo: Colors.transparent,
    borde: AppTheme.jade.withValues(alpha: .55),
    tinta: AppTheme.jade,
    icono: Icons.remove_rounded,
    nombre: 'No cumplido',
  ),
  EstadoDia.enCurso => (
    fondo: Colors.transparent,
    borde: AppTheme.primario,
    tinta: AppTheme.primario,
    icono: Icons.directions_walk,
    nombre: 'Hoy, en curso',
  ),
  EstadoDia.sinRegistro => (
    fondo: AppTheme.superficieAlta,
    borde: Colors.transparent,
    tinta: AppTheme.jade,
    icono: null,
    nombre: 'Sin registro',
  ),
  EstadoDia.futuro => (
    fondo: Colors.transparent,
    borde: Colors.transparent,
    tinta: AppTheme.jade,
    icono: null,
    nombre: 'Aún no llega',
  ),
};

/// Un día: su número arriba y cómo quedó dentro del círculo.
class DiaPasos extends StatelessWidget {
  final String rotulo;
  final String descripcion;
  final EstadoDia estado;
  final bool elegido;
  final VoidCallback? alTocar;

  const DiaPasos({
    super.key,
    required this.rotulo,
    required this.descripcion,
    required this.estado,
    this.elegido = false,
    this.alTocar,
  });

  @override
  Widget build(BuildContext context) {
    final a = aspectoDia(estado);
    return Semantics(
      button: alTocar != null,
      label: '$descripcion: ${a.nombre}',
      excludeSemantics: true,
      child: InkWell(
        onTap: alTocar,
        borderRadius: BorderRadius.circular(10),
        child: Container(
          padding: const EdgeInsets.symmetric(vertical: 4),
          decoration: BoxDecoration(
            color: elegido ? AppTheme.superficieAlta : null,
            borderRadius: BorderRadius.circular(10),
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(
                rotulo,
                style: TextStyle(
                  color: estado == EstadoDia.enCurso
                      ? AppTheme.primario
                      : AppTheme.jade,
                  fontSize: 12,
                  fontWeight: estado == EstadoDia.enCurso || elegido
                      ? FontWeight.bold
                      : null,
                ),
              ),
              const SizedBox(height: 3),
              Container(
                width: 28,
                height: 28,
                decoration: BoxDecoration(
                  color: a.fondo,
                  shape: BoxShape.circle,
                  border: Border.all(color: a.borde, width: 1.6),
                ),
                child: a.icono == null
                    ? null
                    : Icon(a.icono, size: 17, color: a.tinta),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

/// Calendario de una semana o un mes, de lunes a domingo.
class CalendarioPasos extends StatelessWidget {
  final PeriodoPasos periodo;
  final EstadoDia Function(DateTime) estado;
  final int? elegido;
  final ValueChanged<int> alElegir;

  const CalendarioPasos({
    super.key,
    required this.periodo,
    required this.estado,
    required this.elegido,
    required this.alElegir,
  });

  @override
  Widget build(BuildContext context) {
    final hueco = periodo.inicio.weekday - 1;
    final semanas = ((hueco + periodo.dias.length) / 7).ceil();
    return Column(
      children: [
        Row(
          children: [
            for (final d in 'LMXJVSD'.split(''))
              Expanded(
                child: Text(
                  d,
                  textAlign: TextAlign.center,
                  style: const TextStyle(
                    color: AppTheme.texto,
                    fontSize: 12,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
          ],
        ),
        for (var s = 0; s < semanas; s++)
          Row(
            children: [
              for (var c = 0; c < 7; c++)
                Expanded(child: _celda(s * 7 + c - hueco)),
            ],
          ),
      ],
    );
  }

  Widget _celda(int i) {
    if (i < 0 || i >= periodo.dias.length) return const SizedBox();
    final d = periodo.fecha(i);
    return DiaPasos(
      rotulo: '${d.day}',
      descripcion: PeriodoPasos.textoDia(d),
      estado: estado(d),
      elegido: elegido == i,
      alTocar: () => alElegir(i),
    );
  }
}

/// Los doce meses de un año, un cuadrito por día. Al tocar uno se abre.
class CalendarioAnual extends StatelessWidget {
  final int anio;
  final EstadoDia Function(DateTime) estado;
  final ValueChanged<int> alElegirMes;

  const CalendarioAnual({
    super.key,
    required this.anio,
    required this.estado,
    required this.alElegirMes,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        for (var f = 0; f < 4; f++)
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              for (var c = 1; c <= 3; c++) Expanded(child: _mes(f * 3 + c)),
            ],
          ),
      ],
    );
  }

  Widget _mes(int mes) {
    final dias = [
      for (var d = DateTime(anio, mes); d.month == mes; d = DateTime(anio, mes, d.day + 1))
        estado(d),
    ];
    final cumplidos = dias.where((e) => e == EstadoDia.cumplido).length;
    final nombre = PeriodoPasos.nombreMes(mes);
    return Semantics(
      button: true,
      label: '$nombre: $cumplidos días cumplidos',
      excludeSemantics: true,
      child: InkWell(
        onTap: () => alElegirMes(mes),
        borderRadius: BorderRadius.circular(8),
        child: Padding(
          padding: const EdgeInsets.fromLTRB(5, 6, 5, 8),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Expanded(
                    child: Text(
                      nombre.substring(0, 3),
                      style: const TextStyle(
                        color: AppTheme.texto,
                        fontSize: 13,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                  if (cumplidos > 0) ...[
                    const Icon(
                      Icons.check_rounded,
                      size: 13,
                      color: AppTheme.primario,
                    ),
                    Text(
                      '$cumplidos',
                      style: const TextStyle(
                        color: AppTheme.primario,
                        fontSize: 11,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ],
                ],
              ),
              const SizedBox(height: 4),
              AspectRatio(
                aspectRatio: 7 / 6,
                child: CustomPaint(
                  painter: _PintorMes(dias, DateTime(anio, mes).weekday - 1),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _PintorMes extends CustomPainter {
  final List<EstadoDia> dias;
  final int hueco;
  _PintorMes(this.dias, this.hueco);

  @override
  void paint(Canvas canvas, Size size) {
    final l = size.width / 7;
    for (var i = 0; i < dias.length; i++) {
      final n = i + hueco;
      final r = RRect.fromRectAndRadius(
        Rect.fromLTWH(n % 7 * l + 1, n ~/ 7 * l + 1, l - 2, l - 2),
        const Radius.circular(2.5),
      );
      final a = aspectoDia(dias[i]);
      canvas.drawRRect(r, Paint()..color = a.fondo);
      final futuro = dias[i] == EstadoDia.futuro;
      canvas.drawRRect(
        r.deflate(.6),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.2
          ..color = futuro ? AppTheme.jade.withValues(alpha: .15) : a.borde,
      );
    }
  }

  @override
  bool shouldRepaint(_PintorMes v) => v.dias != dias || v.hueco != hueco;
}

/// Qué significa cada marca.
class LeyendaDias extends StatelessWidget {
  final bool cuadros;
  const LeyendaDias({super.key, this.cuadros = false});

  @override
  Widget build(BuildContext context) {
    return Wrap(
      spacing: 14,
      runSpacing: 6,
      children: [
        for (final e in const [
          EstadoDia.cumplido,
          EstadoDia.casi,
          EstadoDia.descanso,
          EstadoDia.noCumplido,
          EstadoDia.sinRegistro,
        ])
          _marca(aspectoDia(e)),
      ],
    );
  }

  Widget _marca(
    ({Color fondo, Color borde, Color tinta, IconData? icono, String nombre}) a,
  ) => Row(
    mainAxisSize: MainAxisSize.min,
    children: [
      Container(
        width: 16,
        height: 16,
        decoration: BoxDecoration(
          color: a.fondo,
          border: Border.all(color: a.borde, width: 1.2),
          borderRadius: BorderRadius.circular(cuadros ? 3 : 8),
        ),
        child: a.icono == null || cuadros
            ? null
            : Icon(a.icono, size: 11, color: a.tinta),
      ),
      const SizedBox(width: 5),
      Text(a.nombre, style: const TextStyle(color: AppTheme.jade, fontSize: 12)),
    ],
  );
}
