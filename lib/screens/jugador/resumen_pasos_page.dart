import 'dart:math';

import 'package:flutter/material.dart';

import '../../services/pasos_service.dart';
import '../../theme/app_theme.dart';
import '../../utils/esfuerzo.dart';
import '../../utils/periodo_pasos.dart';
import 'widgets/cuerpo_dialog.dart';
import 'widgets/datos_pasos.dart';

/// Pasos, distancia y calorías por día, semana y mes.
class ResumenPasosPage extends StatefulWidget {
  final PasosService pasos;

  const ResumenPasosPage({super.key, required this.pasos});

  @override
  State<ResumenPasosPage> createState() => _ResumenPasosPageState();
}

class _ResumenPasosPageState extends State<ResumenPasosPage> {
  EstadoPasos? _estado;
  TipoPeriodo _tipo = TipoPeriodo.semana;
  int _atras = 0;
  int? _elegido; // barra tocada

  @override
  void initState() {
    super.initState();
    _cargar();
  }

  Future<void> _cargar() async {
    final e = await widget.pasos.estado();
    if (mounted) setState(() => _estado = e);
  }

  Future<void> _editarCuerpo() async {
    final c = await pedirCuerpo(context, _estado?.cuerpo);
    if (c == null) return;
    await widget.pasos.guardarCuerpo(c);
    await _cargar();
  }

  void _mover(int n) => setState(() {
        _atras += n;
        _elegido = null;
      });

  @override
  Widget build(BuildContext context) {
    final e = _estado;
    return Scaffold(
      backgroundColor: AppTheme.fondo,
      appBar: AppBar(
        title: const Text('Mis pasos'),
        actions: [
          IconButton(
            tooltip: 'Altura y peso',
            icon: const Icon(Icons.accessibility_new),
            onPressed: e == null ? null : _editarCuerpo,
          ),
        ],
      ),
      body: SafeArea(
        child: e == null
            ? const Center(child: CircularProgressIndicator())
            : _contenido(e),
      ),
    );
  }

  Widget _contenido(EstadoPasos e) {
    final porDia = {...e.historial, e.fecha: e.pasos};
    final hoy = DateTime.parse(e.fecha);
    final p = PeriodoPasos(_tipo, hoy, _atras, porDia);
    final primero = porDia.keys.reduce((a, b) => a.compareTo(b) < 0 ? a : b);
    final hayAntes = primero.compareTo(PeriodoPasos.clave(p.inicio)) < 0;
    return ListView(
      padding: const EdgeInsets.all(20),
      children: [
        SegmentedButton<TipoPeriodo>(
          showSelectedIcon: false,
          segments: const [
            ButtonSegment(value: TipoPeriodo.dia, label: Text('Día')),
            ButtonSegment(value: TipoPeriodo.semana, label: Text('Semana')),
            ButtonSegment(value: TipoPeriodo.mes, label: Text('Mes')),
          ],
          selected: {_tipo},
          onSelectionChanged: (s) => setState(() {
            _tipo = s.first;
            _atras = 0;
            _elegido = null;
          }),
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            IconButton(
              tooltip: 'Anterior',
              onPressed: hayAntes ? () => _mover(1) : null,
              icon: const Icon(Icons.chevron_left),
            ),
            Expanded(
              child: Text(
                p.titulo(hoy),
                textAlign: TextAlign.center,
                style: const TextStyle(
                    color: AppTheme.texto,
                    fontSize: 18,
                    fontWeight: FontWeight.bold),
              ),
            ),
            IconButton(
              tooltip: 'Siguiente',
              onPressed: _atras > 0 ? () => _mover(-1) : null,
              icon: const Icon(Icons.chevron_right),
            ),
          ],
        ),
        const SizedBox(height: 12),
        DatosPasos(pasos: p.total, cuerpo: e.cuerpo, alPedirCuerpo: _editarCuerpo),
        if (_tipo != TipoPeriodo.dia) ...[
          const SizedBox(height: 20),
          _grafica(p),
          const SizedBox(height: 20),
          for (var i = p.dias.length - 1; i >= 0; i--)
            if (p.dias[i] != null) _fila(p.fecha(i), p.dias[i]!, e.cuerpo),
        ],
        const SizedBox(height: 16),
        const Text(
          'La distancia y las calorías son estimadas con tu altura y tu peso. '
          'Las calorías son las que añade caminar, sin las que gastas en reposo.',
          style: TextStyle(color: AppTheme.jade, fontSize: 12),
        ),
      ],
    );
  }

  Widget _grafica(PeriodoPasos p) {
    final i = _elegido;
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppTheme.superficie,
        borderRadius: BorderRadius.circular(AppTheme.radio),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            i == null
                ? 'Promedio: ${miles(p.promedio)} pasos por día'
                : '${PeriodoPasos.textoDia(p.fecha(i))}: '
                    '${p.dias[i] == null ? 'sin registro' : '${miles(p.dias[i]!)} pasos'}',
            style: const TextStyle(
                color: AppTheme.texto, fontWeight: FontWeight.w600),
          ),
          const SizedBox(height: 12),
          BarrasPasos(
            periodo: p,
            elegido: i,
            alElegir: (n) => setState(() => _elegido = _elegido == n ? null : n),
          ),
        ],
      ),
    );
  }

  Widget _fila(DateTime d, int pasos, Cuerpo? c) {
    return Container(
      padding: const EdgeInsets.symmetric(vertical: 10),
      decoration: BoxDecoration(
        border: Border(
            bottom: BorderSide(color: AppTheme.jade.withValues(alpha: 0.15))),
      ),
      child: Row(
        children: [
          Expanded(
            child: Text(PeriodoPasos.textoDia(d),
                style: const TextStyle(color: AppTheme.jade)),
          ),
          const SizedBox(width: 8),
          Column(
            crossAxisAlignment: CrossAxisAlignment.end,
            children: [
              Text('${miles(pasos)} pasos',
                  style: const TextStyle(
                      color: AppTheme.texto, fontWeight: FontWeight.w600)),
              if (c != null)
                Text(
                    '${textoKm(c.km(pasos))} km · ${miles(c.kcal(pasos).round())} kcal',
                    style: const TextStyle(color: AppTheme.jade, fontSize: 12)),
            ],
          ),
        ],
      ),
    );
  }
}

/// Barras de pasos por día. Al tocar una se ve su valor.
class BarrasPasos extends StatelessWidget {
  final PeriodoPasos periodo;
  final int? elegido;
  final ValueChanged<int> alElegir;

  const BarrasPasos({
    super.key,
    required this.periodo,
    required this.elegido,
    required this.alElegir,
  });

  static const _alto = 150.0;

  /// Tope redondo del eje, algo por encima de la barra más alta.
  static int tope(int maximo) {
    if (maximo <= 1000) return 1000;
    final base = pow(10, maximo.toString().length - 1).toInt();
    for (final n in [1, 1.5, 2, 3, 4, 5, 6, 8]) {
      if (maximo <= n * base) return (n * base).round();
    }
    return 10 * base;
  }

  @override
  Widget build(BuildContext context) {
    final dias = periodo.dias;
    final techo = tope(dias.fold(0, (m, p) => max(m, p ?? 0)));
    const eje = TextStyle(color: AppTheme.jade, fontSize: 11);
    Widget linea(int v) => Row(
          children: [
            Expanded(
              child: Container(
                  height: 1, color: AppTheme.jade.withValues(alpha: 0.18)),
            ),
            SizedBox(
              width: 46,
              child: Text(miles(v), textAlign: TextAlign.right, style: eje),
            ),
          ],
        );
    return Column(
      children: [
        SizedBox(
          height: _alto + 14,
          child: Stack(
            children: [
              Positioned(top: 0, left: 0, right: 0, child: linea(techo)),
              Positioned(
                  top: _alto / 2, left: 0, right: 0, child: linea(techo ~/ 2)),
              Positioned(top: _alto, left: 0, right: 0, child: linea(0)),
              Positioned.fill(
                top: 7,
                bottom: 7,
                right: 46,
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    for (var i = 0; i < dias.length; i++)
                      Expanded(
                        child: Semantics(
                          button: true,
                          label: '${PeriodoPasos.textoDia(periodo.fecha(i))}: '
                              '${dias[i] ?? 'sin registro'}',
                          child: GestureDetector(
                            behavior: HitTestBehavior.opaque,
                            onTap: () => alElegir(i),
                            child: Align(
                              alignment: Alignment.bottomCenter,
                              child: _barra(i, dias[i] ?? 0, techo),
                            ),
                          ),
                        ),
                      ),
                  ],
                ),
              ),
            ],
          ),
        ),
        Padding(
          padding: const EdgeInsets.only(right: 46),
          child: Row(
            children: [
              for (var i = 0; i < dias.length; i++)
                Expanded(
                  child: Text(
                    periodo.tipo == TipoPeriodo.semana
                        ? 'LMXJVSD'[i]
                        : i % 7 == 0
                            ? '${i + 1}'
                            : '',
                    textAlign: TextAlign.center,
                    softWrap: false,
                    overflow: TextOverflow.visible,
                    style: eje,
                  ),
                ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _barra(int i, int pasos, int techo) {
    return Container(
      constraints: const BoxConstraints(maxWidth: 24),
      margin: const EdgeInsets.symmetric(horizontal: 1),
      height: pasos == 0 ? 0 : max(2, _alto * pasos / techo),
      decoration: BoxDecoration(
        color: AppTheme.primario
            .withValues(alpha: elegido == null || elegido == i ? 1 : 0.4),
        borderRadius: const BorderRadius.vertical(top: Radius.circular(4)),
      ),
    );
  }
}
