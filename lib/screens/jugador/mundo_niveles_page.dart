import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../game/ejercicios/catalogo_ejercicios.dart';
import '../../models/nivel.dart';
import '../../models/usuario.dart';
import '../../theme/app_theme.dart';

/// Pantalla de un MUNDO (etapa): muestra sus niveles como nodos en un sendero
/// serpenteante, con candado por nivel mínimo y auto-scroll al nivel actual.
class MundoNivelesPage extends StatefulWidget {
  final String etapa;
  final List<Nivel> niveles; // niveles de este mundo, en orden de juego
  final Usuario usuario;
  final Future<void> Function(Nivel nivel) onJugar;
  final Color color; // acento del mundo (heredado de la tarjeta)

  const MundoNivelesPage({
    super.key,
    required this.etapa,
    required this.niveles,
    required this.usuario,
    required this.onJugar,
    this.color = AppTheme.primario,
  });

  @override
  State<MundoNivelesPage> createState() => _MundoNivelesPageState();
}

class _MundoNivelesPageState extends State<MundoNivelesPage> {
  final _scroll = ScrollController();

  static const double _espacioNodo = 132; // distancia vertical entre nodos
  static const double _radioNodo = 34; // radio del círculo del nodo
  static const double _padTop = 48;
  static const double _padBottom = 80;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _irAlNivelActual());
  }

  @override
  void dispose() {
    _scroll.dispose();
    super.dispose();
  }

  /// Índice del nivel en el que "está" el jugador: el último jugado si pertenece
  /// a este mundo, si no el primero desbloqueado, si no el primero.
  int get _indiceFoco {
    final idx = widget.niveles
        .indexWhere((n) => n.id == widget.usuario.nivelActualId);
    if (idx >= 0) return idx;
    final desbloq = widget.niveles
        .indexWhere((n) => widget.usuario.nivelJugador >= n.nivelMinimoJugador);
    return desbloq >= 0 ? desbloq : 0;
  }

  void _irAlNivelActual() {
    if (!_scroll.hasClients) return;
    final y = _padTop + _indiceFoco * _espacioNodo;
    final destino = (y - 220).clamp(0.0, _scroll.position.maxScrollExtent);
    _scroll.animateTo(destino,
        duration: const Duration(milliseconds: 600), curve: Curves.easeOutCubic);
  }

  @override
  Widget build(BuildContext context) {
    final n = widget.niveles.length;
    final alturaTotal = _padTop + (n - 1) * _espacioNodo + _padBottom;

    return Scaffold(
      appBar: AppBar(
        title: Text(widget.etapa.isEmpty ? 'Mundo' : widget.etapa),
      ),
      body: LayoutBuilder(
        builder: (context, constraints) {
          final ancho = constraints.maxWidth;
          final centroX = ancho / 2;
          final amplitud = (ancho / 2) - _radioNodo - 26;

          // Centro de cada nodo (serpenteante con seno).
          final centros = <Offset>[
            for (var i = 0; i < n; i++)
              Offset(
                centroX + amplitud * math.sin(i * math.pi / 2),
                _padTop + i * _espacioNodo,
              ),
          ];

          return SingleChildScrollView(
            controller: _scroll,
            child: SizedBox(
              width: ancho,
              height: alturaTotal.clamp(constraints.maxHeight, double.infinity),
              child: Stack(
                children: [
                  // El sendero que conecta los nodos.
                  Positioned.fill(
                    child: CustomPaint(
                      painter: _SenderoPainter(centros, widget.color),
                    ),
                  ),
                  // Los nodos.
                  for (var i = 0; i < n; i++)
                    _nodo(widget.niveles[i], centros[i]),
                ],
              ),
            ),
          );
        },
      ),
    );
  }

  Widget _nodo(Nivel nivel, Offset centro) {
    final bloqueado = widget.usuario.nivelJugador < nivel.nivelMinimoJugador;
    final esActual = nivel.id == widget.usuario.nivelActualId;
    const ancho = 116.0;

    return Positioned(
      left: centro.dx - ancho / 2,
      top: centro.dy - _radioNodo,
      width: ancho,
      child: Column(
        children: [
          GestureDetector(
            onTap: () => _mostrarDetalle(nivel),
            child: Container(
              width: _radioNodo * 2,
              height: _radioNodo * 2,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                gradient: bloqueado
                    ? null
                    : LinearGradient(
                        begin: Alignment.topLeft,
                        end: Alignment.bottomRight,
                        colors: [AppTheme.celadon, widget.color],
                      ),
                color: bloqueado ? AppTheme.superficieAlta : null,
                border: Border.all(
                  color: esActual
                      ? AppTheme.acento
                      : (bloqueado
                          ? AppTheme.jade.withValues(alpha: 0.25)
                          : Colors.white),
                  width: esActual ? 4 : 3,
                ),
                boxShadow: [
                  BoxShadow(
                    color: (bloqueado ? AppTheme.jade : widget.color)
                        .withValues(alpha: 0.30),
                    blurRadius: 10,
                    offset: const Offset(0, 4),
                  ),
                ],
              ),
              alignment: Alignment.center,
              child: bloqueado
                  ? Icon(Icons.lock, color: AppTheme.jade, size: 22)
                  : Text(
                      '${nivel.orden}',
                      style: const TextStyle(
                        color: Colors.white,
                        fontWeight: FontWeight.bold,
                        fontSize: 20,
                      ),
                    ),
            ),
          ),
          const SizedBox(height: 6),
          Text(
            nivel.nombre,
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
            textAlign: TextAlign.center,
            style: TextStyle(
              fontSize: 11.5,
              height: 1.1,
              fontWeight: esActual ? FontWeight.bold : FontWeight.w500,
              color: bloqueado ? AppTheme.jade : AppTheme.texto,
            ),
          ),
        ],
      ),
    );
  }

  void _mostrarDetalle(Nivel nivel) {
    final bloqueado = widget.usuario.nivelJugador < nivel.nivelMinimoJugador;
    showModalBottomSheet(
      context: context,
      showDragHandle: true,
      builder: (sheetContext) => Padding(
        padding: const EdgeInsets.fromLTRB(24, 0, 24, 24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                CircleAvatar(
                  backgroundColor: AppTheme.superficieAlta,
                  child: Text('${nivel.orden}',
                      style: const TextStyle(
                          fontWeight: FontWeight.bold, color: AppTheme.texto)),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    nivel.nombre,
                    style: const TextStyle(
                        fontSize: 22, fontWeight: FontWeight.bold),
                  ),
                ),
              ],
            ),
            if (nivel.etapa.isNotEmpty) ...[
              const SizedBox(height: 4),
              Text(nivel.etapa,
                  style: const TextStyle(
                      color: AppTheme.primario, fontWeight: FontWeight.w600)),
            ],
            const SizedBox(height: 12),
            Text(nivel.descripcion, style: const TextStyle(color: AppTheme.jade)),
            const SizedBox(height: 16),
            _filaInfo(Icons.fitness_center, _nombresEjercicios(nivel)),
            _filaInfo(Icons.sports_kabaddi, '${nivel.encuentros.length} enemigo(s)'),
            _filaInfo(Icons.star,
                '${nivel.experiencia} XP  ·  ${nivel.monedas} monedas'),
            if (nivel.eventos.isNotEmpty) ...[
              const SizedBox(height: 12),
              Wrap(
                spacing: 8,
                runSpacing: 4,
                children: [
                  for (final evento in nivel.eventos)
                    Tooltip(
                      message: evento.descripcion,
                      child: Chip(label: Text(evento.etiqueta)),
                    ),
                ],
              ),
            ],
            const SizedBox(height: 20),
            FilledButton(
              onPressed: bloqueado
                  ? null
                  : () {
                      Navigator.of(sheetContext).pop();
                      widget.onJugar(nivel);
                    },
              child: Text(
                bloqueado
                    ? 'Requiere nivel ${nivel.nivelMinimoJugador}'
                    : '¡Jugar!',
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _filaInfo(IconData icono, String texto) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        children: [
          Icon(icono, size: 18, color: AppTheme.primario),
          const SizedBox(width: 10),
          Expanded(child: Text(texto)),
        ],
      ),
    );
  }

  String _nombresEjercicios(Nivel nivel) {
    if (nivel.ejerciciosCodigo.isEmpty) return 'Flexión de pecho';
    return nivel.ejerciciosCodigo
        .map((id) => CatalogoEjercicios.infoPorId(id)?.nombre ?? id)
        .join(', ');
  }
}

/// Dibuja el sendero suave que une los centros de los nodos.
class _SenderoPainter extends CustomPainter {
  final List<Offset> centros;
  final Color color;

  _SenderoPainter(this.centros, this.color);

  @override
  void paint(Canvas canvas, Size size) {
    if (centros.length < 2) return;

    final path = Path()..moveTo(centros.first.dx, centros.first.dy);
    for (var i = 0; i < centros.length - 1; i++) {
      final p0 = centros[i];
      final p1 = centros[i + 1];
      final medioY = (p0.dy + p1.dy) / 2;
      // Curva suave: dos controles en la mitad vertical del tramo.
      path.cubicTo(p0.dx, medioY, p1.dx, medioY, p1.dx, p1.dy);
    }

    // Base ancha (carretera) + línea punteada encima.
    final base = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 14
      ..strokeCap = StrokeCap.round
      ..color = color.withValues(alpha: 0.18);
    canvas.drawPath(path, base);

    final guia = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 4
      ..strokeCap = StrokeCap.round
      ..color = color.withValues(alpha: 0.55);
    canvas.drawPath(_punteado(path), guia);
  }

  /// Convierte un path continuo en segmentos punteados.
  Path _punteado(Path origen) {
    final destino = Path();
    for (final metrica in origen.computeMetrics()) {
      var d = 0.0;
      const trazo = 12.0, hueco = 10.0;
      while (d < metrica.length) {
        final fin = math.min(d + trazo, metrica.length);
        destino.addPath(metrica.extractPath(d, fin), Offset.zero);
        d = fin + hueco;
      }
    }
    return destino;
  }

  @override
  bool shouldRepaint(covariant _SenderoPainter old) =>
      old.centros != centros || old.color != color;
}
