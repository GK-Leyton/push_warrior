import 'dart:math';

import 'package:flutter/material.dart';

import '../../services/objetivo_service.dart';
import '../../services/pasos_service.dart';
import '../../theme/app_theme.dart';
import '../../utils/esfuerzo.dart';
import '../../utils/periodo_pasos.dart';
import '../../utils/racha_pasos.dart';
import 'widgets/calendario_pasos.dart';
import 'widgets/cuerpo_dialog.dart';
import 'widgets/datos_pasos.dart';
import 'widgets/objetivo_dialog.dart';
import 'widgets/racha_card.dart';

/// Racha, calendario y resúmenes por día, semana, mes y año.
class ResumenPasosPage extends StatefulWidget {
  final PasosService pasos;
  final ObjetivoService objetivo;

  const ResumenPasosPage({
    super.key,
    required this.pasos,
    required this.objetivo,
  });

  @override
  State<ResumenPasosPage> createState() => _ResumenPasosPageState();
}

class _ResumenPasosPageState extends State<ResumenPasosPage> {
  EstadoPasos? _estado;
  Objetivos _objetivos = const Objetivos();
  TipoPeriodo _tipo = TipoPeriodo.semana;
  int _atras = 0;
  int? _elegido; // barra tocada
  final _lista = ScrollController();

  @override
  void dispose() {
    _lista.dispose();
    super.dispose();
  }

  @override
  void initState() {
    super.initState();
    _cargar();
  }

  Future<void> _cargar() async {
    final e = await widget.pasos.estado();
    final o = await widget.objetivo.leer();
    if (mounted) {
      setState(() {
        _estado = e;
        _objetivos = o;
      });
    }
  }

  Future<void> _editarCuerpo() async {
    final c = await pedirCuerpo(context, _estado?.cuerpo);
    if (c == null) return;
    await widget.pasos.guardarCuerpo(c);
    await _cargar();
  }

  Future<void> _cambiarObjetivo() async {
    final e = _estado!;
    final n = await pedirObjetivo(
      context,
      actual: _objetivos.para(e.fecha),
      sugerido: Objetivos.sugerido(e.porDia, e.fecha),
    );
    if (n == null) return;
    await widget.objetivo.guardar(_objetivos.cambiar(e.fecha, n));
    await _cargar();
  }

  void _tocar(int n) =>
      setState(() => _elegido = _elegido == n ? null : n);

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
            tooltip: 'Cómo funciona la racha',
            icon: const Icon(Icons.help_outline),
            onPressed: () => explicarRacha(context),
          ),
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
    final porDia = e.porDia;
    final hoy = DateTime.parse(e.fecha);
    final p = PeriodoPasos(_tipo, hoy, _atras, porDia);
    final primero = porDia.keys.fold(
      e.fecha,
      (a, b) => a.compareTo(b) < 0 ? a : b,
    );
    final hayAntes = primero.compareTo(PeriodoPasos.clave(p.inicio)) < 0;
    final racha = RachaPasos(porDia, e.fecha, _objetivos);
    EstadoDia estado(DateTime d) => racha.estado(PeriodoPasos.clave(d), e.fecha);
    return ListView(
      controller: _lista,
      padding: const EdgeInsets.all(20),
      children: [
        if (e.sensor || porDia.isNotEmpty) ...[
          RachaCard(
            estado: e,
            objetivos: _objetivos,
            alCambiarObjetivo: _cambiarObjetivo,
          ),
          const SizedBox(height: 16),
        ],
        SegmentedButton<TipoPeriodo>(
          showSelectedIcon: false,
          segments: const [
            ButtonSegment(value: TipoPeriodo.dia, label: Text('Día')),
            ButtonSegment(value: TipoPeriodo.semana, label: Text('Semana')),
            ButtonSegment(value: TipoPeriodo.mes, label: Text('Mes')),
            ButtonSegment(value: TipoPeriodo.anio, label: Text('Año')),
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
        if (_tipo != TipoPeriodo.dia && !_objetivos.vacio) ...[
          _calendario(p, estado, hoy),
          const SizedBox(height: 16),
        ],
        DatosPasos(pasos: p.total, cuerpo: e.cuerpo, alPedirCuerpo: _editarCuerpo),
        const SizedBox(height: 16),
        if (_tipo == TipoPeriodo.dia)
          _detalleDia(p, estado(p.inicio))
        else ...[
          _detalles(p, estado, hoy, porDia, hayAntes),
          const SizedBox(height: 16),
          _tipo == TipoPeriodo.anio ? _graficaMeses(p, porDia) : _grafica(p),
          const SizedBox(height: 16),
          if (_tipo == TipoPeriodo.anio)
            for (var m = 12; m >= 1; m--)
              _filaMes(PeriodoPasos(TipoPeriodo.mes, DateTime(p.inicio.year, m), 0, porDia),
                  estado, hoy, e.cuerpo)
          else
            for (var i = p.dias.length - 1; i >= 0; i--)
              if (p.dias[i] != null)
                _fila(PeriodoPasos.textoDia(p.fecha(i)), p.dias[i]!, e.cuerpo,
                    estado: _objetivos.vacio ? null : estado(p.fecha(i))),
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

  Widget _tarjeta({required Widget child}) => Container(
        width: double.infinity,
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: AppTheme.superficie,
          borderRadius: BorderRadius.circular(AppTheme.radio),
        ),
        child: child,
      );

  static const _titulo =
      TextStyle(color: AppTheme.texto, fontWeight: FontWeight.w600);

  /// Días cumplidos y días que ya se pueden juzgar (sin los no registrados).
  static (int, int) _cuenta(PeriodoPasos p, EstadoDia Function(DateTime) estado) {
    var si = 0, total = 0;
    for (var i = 0; i < p.dias.length; i++) {
      switch (estado(p.fecha(i))) {
        case EstadoDia.cumplido:
          si++;
          total++;
        case EstadoDia.casi || EstadoDia.descanso || EstadoDia.noCumplido:
          total++;
        case EstadoDia.sinRegistro || EstadoDia.enCurso || EstadoDia.futuro:
          break;
      }
    }
    return (si, total);
  }

  Widget _calendario(
      PeriodoPasos p, EstadoDia Function(DateTime) estado, DateTime hoy) {
    final anual = _tipo == TipoPeriodo.anio;
    final i = _elegido;
    return _tarjeta(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (anual)
            CalendarioAnual(
              anio: p.inicio.year,
              estado: estado,
              alElegirMes: (m) {
                final atras = (hoy.year - p.inicio.year) * 12 + hoy.month - m;
                if (atras < 0) return; // aún no llega
                setState(() {
                  _tipo = TipoPeriodo.mes;
                  _atras = atras;
                  _elegido = null;
                });
                _lista.jumpTo(0); // que se vea el mes que se abrió
              },
            )
          else
            CalendarioPasos(
              periodo: p,
              estado: estado,
              elegido: i,
              alElegir: _tocar,
            ),
          if (i != null && !anual) ...[
            const SizedBox(height: 10),
            Text(_describir(p, i, estado(p.fecha(i))), style: _titulo),
          ],
          const SizedBox(height: 12),
          LeyendaDias(cuadros: anual),
        ],
      ),
    );
  }

  String _describir(PeriodoPasos p, int i, EstadoDia e) {
    final d = p.fecha(i);
    final dia = PeriodoPasos.textoDia(d);
    final nombre = aspectoDia(e).nombre.toLowerCase();
    if (p.dias[i] == null) return '$dia: $nombre';
    final meta = _objetivos.para(PeriodoPasos.clave(d));
    return '$dia: ${miles(p.dias[i]!)}/${miles(meta!)}, $nombre';
  }

  Widget _detalleDia(PeriodoPasos p, EstadoDia estado) {
    final pasos = p.dias.first;
    if (_objetivos.vacio || pasos == null) return const SizedBox();
    final meta = _objetivos.para(PeriodoPasos.clave(p.inicio))!;
    return _tarjeta(
      child: Column(
        children: [
          _dato('Objetivo de ese día', '${miles(meta)} pasos'),
          _dato('Avance', '${(pasos * 100 / meta).floor()} %'),
          _dato('Resultado', aspectoDia(estado).nombre),
        ],
      ),
    );
  }

  /// Lo que se puede aprender del periodo.
  Widget _detalles(PeriodoPasos p, EstadoDia Function(DateTime) estado,
      DateTime hoy, Map<String, int> porDia, bool hayAntes) {
    final (si, total) = _cuenta(p, estado);
    final mejor = p.mejorDia;
    final antes = PeriodoPasos(_tipo, hoy, _atras + 1, porDia);
    final nombre = switch (_tipo) {
      TipoPeriodo.semana => 'Semana anterior',
      TipoPeriodo.mes => 'Mes anterior',
      _ => 'Año anterior',
    };
    PeriodoPasos? mes;
    if (_tipo == TipoPeriodo.anio) {
      for (var m = 1; m <= 12; m++) {
        final q = PeriodoPasos(
            TipoPeriodo.mes, DateTime(p.inicio.year, m), 0, porDia);
        if (q.total > (mes?.total ?? 0)) mes = q;
      }
    }
    // Mejor día de la semana: solo con registros suficientes para comparar.
    String? habitual;
    if (_tipo != TipoPeriodo.semana && p.conRegistro >= 14) {
      final suma = List.filled(7, 0), veces = List.filled(7, 0);
      for (var i = 0; i < p.dias.length; i++) {
        if (p.dias[i] == null) continue;
        final d = p.fecha(i).weekday - 1;
        suma[d] += p.dias[i]!;
        veces[d]++;
      }
      double media(int d) => veces[d] == 0 ? 0 : suma[d] / veces[d];
      final d = [for (var i = 0; i < 7; i++) i]
          .reduce((a, b) => media(b) > media(a) ? b : a);
      habitual = PeriodoPasos.diaSemana(d + 1);
      if (d > 4) habitual = '${habitual}s'; // sábados y domingos
    }
    final sube = p.promedio - antes.promedio;
    return _tarjeta(
      child: Column(
        children: [
          if (!_objetivos.vacio)
            _dato('Días cumplidos',
                total == 0 ? '—' : '$si de $total (${(si * 100 / total).round()} %)'),
          _dato('Promedio diario', '${miles(p.promedio)} pasos'),
          if (mejor != null)
            _dato('Mejor día',
                '${miles(p.dias[mejor]!)} pasos\n${PeriodoPasos.textoDia(p.fecha(mejor))}'),
          if (mes != null)
            _dato('Mejor mes',
                '${PeriodoPasos.nombreMes(mes.inicio.month)}\n${miles(mes.total)} pasos'),
          if (habitual != null) _dato('Caminas más los', habitual),
          _dato('Días con registro', '${p.conRegistro}'),
          if (hayAntes && antes.conRegistro > 0)
            _dato(
                nombre,
                '${miles(antes.promedio)} pasos al día'
                '${sube > 0 ? '\n↑ Ahora caminas ${miles(sube)} más' : ''}'),
        ],
      ),
    );
  }

  Widget _dato(String nombre, String valor) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 6),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              flex: 4,
              child: Text(nombre, style: const TextStyle(color: AppTheme.jade)),
            ),
            const SizedBox(width: 8),
            Expanded(
              flex: 5,
              child: Text(valor, textAlign: TextAlign.right, style: _titulo),
            ),
          ],
        ),
      );

  Widget _grafica(PeriodoPasos p) {
    final i = _elegido;
    return _tarjeta(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            i == null
                ? 'Pasos por día'
                : '${PeriodoPasos.textoDia(p.fecha(i))}: '
                    '${p.dias[i] == null ? 'sin registro' : '${miles(p.dias[i]!)} pasos'}',
            style: _titulo,
          ),
          const SizedBox(height: 12),
          BarrasPasos(
            valores: p.dias,
            rotulos: [
              for (var n = 0; n < p.dias.length; n++)
                _tipo == TipoPeriodo.semana
                    ? 'LMXJVSD'[n]
                    : n % 7 == 0
                        ? '${n + 1}'
                        : '',
            ],
            nombres: [
              for (var n = 0; n < p.dias.length; n++)
                PeriodoPasos.textoDia(p.fecha(n)),
            ],
            elegido: i,
            alElegir: _tocar,
          ),
        ],
      ),
    );
  }

  Widget _graficaMeses(PeriodoPasos p, Map<String, int> porDia) {
    final meses = [
      for (var m = 1; m <= 12; m++)
        PeriodoPasos(TipoPeriodo.mes, DateTime(p.inicio.year, m), 0, porDia),
    ];
    final i = _elegido;
    return _tarjeta(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            i == null
                ? 'Pasos por mes'
                : '${PeriodoPasos.nombreMes(i + 1)}: ${miles(meses[i].total)} pasos',
            style: _titulo,
          ),
          const SizedBox(height: 12),
          BarrasPasos(
            valores: [for (final m in meses) m.conRegistro == 0 ? null : m.total],
            rotulos: 'EFMAMJJASOND'.split(''),
            nombres: [for (var m = 1; m <= 12; m++) PeriodoPasos.nombreMes(m)],
            elegido: i,
            alElegir: _tocar,
          ),
        ],
      ),
    );
  }

  Widget _filaMes(PeriodoPasos mes, EstadoDia Function(DateTime) estado,
      DateTime hoy, Cuerpo? c) {
    if (mes.conRegistro == 0) return const SizedBox();
    final (si, total) = _cuenta(mes, estado);
    return _fila(PeriodoPasos.nombreMes(mes.inicio.month), mes.total, c,
        nota: _objetivos.vacio || total == 0 ? null : '$si de $total días cumplidos');
  }

  Widget _fila(String nombre, int pasos, Cuerpo? c,
      {EstadoDia? estado, String? nota}) {
    final a = estado == null ? null : aspectoDia(estado);
    return Container(
      padding: const EdgeInsets.symmetric(vertical: 10),
      decoration: BoxDecoration(
        border: Border(
            bottom: BorderSide(color: AppTheme.jade.withValues(alpha: 0.15))),
      ),
      child: Row(
        children: [
          if (a != null) ...[
            Icon(a.icono ?? Icons.circle_outlined,
                size: 18,
                color: estado == EstadoDia.casi ? AppTheme.primario
                    : estado == EstadoDia.cumplido ? a.fondo : a.tinta,
                semanticLabel: a.nombre),
            const SizedBox(width: 8),
          ],
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(nombre, style: const TextStyle(color: AppTheme.jade)),
                if (nota != null)
                  Text(nota,
                      style:
                          const TextStyle(color: AppTheme.primario, fontSize: 12)),
              ],
            ),
          ),
          const SizedBox(width: 8),
          Column(
            crossAxisAlignment: CrossAxisAlignment.end,
            children: [
              Text('${miles(pasos)} pasos', style: _titulo),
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

/// Barras de pasos por día o por mes. Al tocar una se ve su valor.
class BarrasPasos extends StatelessWidget {
  /// null donde no hay registro.
  final List<int?> valores;

  /// Letra o número bajo cada barra, y su nombre completo para accesibilidad.
  final List<String> rotulos, nombres;
  final int? elegido;
  final ValueChanged<int> alElegir;

  const BarrasPasos({
    super.key,
    required this.valores,
    required this.rotulos,
    required this.nombres,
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
    final dias = valores;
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
                          label: '${nombres[i]}: '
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
                    rotulos[i],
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
