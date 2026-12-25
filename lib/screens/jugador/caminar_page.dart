import 'dart:async';

import 'package:flutter/material.dart';

import '../../utils/imagen_guardada.dart';
import '../../models/monstruo.dart';
import '../../models/usuario.dart';
import '../../services/caminata_service.dart';
import '../../services/enemigos_service.dart';
import '../../services/objetivo_service.dart';
import '../../services/pasos_service.dart';
import '../../theme/app_theme.dart';
import '../../utils/esfuerzo.dart';
import '../../utils/racha_pasos.dart';
import '../combate/widgets/enemigo_animado.dart';
import 'album_caminata_page.dart';
import 'resumen_pasos_page.dart';
import 'widgets/cuerpo_dialog.dart';
import 'widgets/datos_pasos.dart';
import 'widgets/objetivo_dialog.dart';
import 'widgets/racha_card.dart';

/// Pestaña del rival diario: se derrota caminando.
class CaminarTab extends StatefulWidget {
  final Usuario usuario;

  /// Si la pestaña está a la vista: solo entonces se consulta el contador.
  final bool visible;
  final Future<void> Function()? onVictoria;

  const CaminarTab({
    super.key,
    required this.usuario,
    required this.visible,
    this.onVictoria,
  });

  @override
  State<CaminarTab> createState() => _CaminarTabState();
}

class _CaminarTabState extends State<CaminarTab> with WidgetsBindingObserver {
  late final _caminata = CaminataService(widget.usuario.uid);
  final _enemigos = EnemigosService();
  late final _objetivo = ObjetivoService(widget.usuario.uid);

  DiaCaminata? _dia;
  Objetivos? _objetivos;
  EnemigoRedisenado? _dibujo;
  String? _dibujoDe;
  Timer? _reloj;
  bool _ocupado = false;
  bool _fallo = false;
  int _golpes = 0;
  Timer? _finGolpe;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _actualizar(alAbrir: true);
    _programar();
  }

  @override
  void didUpdateWidget(CaminarTab old) {
    super.didUpdateWidget(old);
    if (old.visible != widget.visible) {
      _programar();
      if (widget.visible) _actualizar();
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState estado) {
    if (estado == AppLifecycleState.resumed) {
      _actualizar(alAbrir: true);
      _programar();
    } else {
      _reloj?.cancel();
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _reloj?.cancel();
    _finGolpe?.cancel();
    super.dispose();
  }

  void _programar() {
    _reloj?.cancel();
    if (widget.visible) {
      _reloj = Timer.periodic(const Duration(seconds: 2), (_) => _actualizar());
    }
  }

  Future<void> _actualizar({bool alAbrir = false}) async {
    if (_ocupado) return;
    _ocupado = true;
    try {
      final antes = _dia;
      final dia = await _caminata.actualizar(widget.usuario);
      final objetivos = _objetivos ?? await _objetivo.leer();
      // Android pudo cerrar el contador: al abrir la app se vuelve a levantar.
      if (alAbrir && dia.pasos.contando) await _caminata.pasos.iniciar();
      if (!mounted) return;
      setState(() {
        _dia = dia;
        _objetivos = objetivos;
        _fallo = false;
        if (antes != null && dia.pasos.pasos > antes.pasos.pasos) _golpear();
      });
      _cargarDibujo(dia.rival?.monstruo);
      if (dia.derrotado != null) {
        widget.onVictoria?.call();
        _celebrar(dia);
      } else if (dia.escapado != null && dia.pasos.contando) {
        _avisar('${dia.escapado!.nombre} escapó. Volverá otro día.');
      } else if (antes != null && antes.pasos.fecha == dia.pasos.fecha) {
        final meta = objetivos.para(dia.pasos.fecha);
        if (meta != null &&
            antes.pasos.pasos < meta &&
            dia.pasos.pasos >= meta) {
          final r = RachaPasos(dia.pasos.porDia, dia.pasos.fecha, objetivos);
          _avisar('¡Objetivo cumplido! Racha de ${RachaPasos.texto(r.actual)}.');
        }
      }
    } catch (e) {
      debugPrint('Caminata: $e');
      if (mounted) setState(() => _fallo = true);
    } finally {
      _ocupado = false;
    }
  }

  /// El rival acusa los pasos nuevos y vuelve a su postura.
  void _golpear() {
    _golpes++;
    _finGolpe?.cancel();
    _finGolpe = Timer(
      _dibujo?.animaciones['damage']?.duracion ?? Duration.zero,
      () => mounted ? setState(() => _finGolpe = null) : null,
    );
  }

  Future<void> _cargarDibujo(Monstruo? m) async {
    if (m == null || _dibujoDe == m.id) return;
    _dibujoDe = m.id;
    setState(() => _dibujo = null);
    final e = await _enemigos.cargar(m);
    if (mounted && _dibujoDe == m.id) setState(() => _dibujo = e);
  }

  void _avisar(String texto) {
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(texto)));
  }

  void _celebrar(DiaCaminata dia) {
    showDialog<void>(
      context: context,
      builder: (c) => AlertDialog(
        icon: const Icon(Icons.emoji_events, size: 56, color: AppTheme.acento),
        title: Text(
          '¡Venciste a ${dia.derrotado!.nombre}!',
          textAlign: TextAlign.center,
        ),
        content: Text(
          [
            'Lo derrotaste caminando. Ya está en tu álbum y suma un enemigo '
                'derrotado para tu personaje.',
            for (final t in dia.rangos)
              '¡Logro especial! Venciste a todos los del rango ${t.etiqueta}.',
          ].join('\n\n'),
          textAlign: TextAlign.center,
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(c),
            child: const Text('Seguir'),
          ),
        ],
      ),
    );
  }

  Future<void> _empezar() async {
    final permitido = await _caminata.pasos.pedirPermiso();
    if (!mounted) return;
    if (!permitido) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: const Text(
            'Para contar tus pasos, permite "Actividad física" en los ajustes.',
          ),
          action: SnackBarAction(
            label: 'Ajustes',
            onPressed: _caminata.pasos.abrirAjustes,
          ),
        ),
      );
      return;
    }
    final ok = await _caminata.pasos.iniciar();
    if (!mounted) return;
    if (!ok) _avisar('No se pudo encender el contador de pasos.');
    await _actualizar();
  }

  Future<void> _detener() async {
    await _caminata.pasos.detener();
    await _actualizar();
  }

  Future<void> _editarCuerpo() async {
    final c = await pedirCuerpo(context, _dia?.pasos.cuerpo);
    if (c == null) return;
    await _caminata.pasos.guardarCuerpo(c);
    await _actualizar();
  }

  Future<void> _cambiarObjetivo() async {
    final e = _dia!.pasos;
    final n = await pedirObjetivo(
      context,
      actual: _objetivos!.para(e.fecha),
      sugerido: Objetivos.sugerido(e.porDia, e.fecha),
    );
    if (n == null) return;
    final nuevos = _objetivos!.cambiar(e.fecha, n);
    await _objetivo.guardar(nuevos);
    if (mounted) setState(() => _objetivos = nuevos);
  }

  Future<void> _verResumen() async {
    await Navigator.of(context).push(
      MaterialPageRoute<void>(
        builder: (_) =>
            ResumenPasosPage(pasos: _caminata.pasos, objetivo: _objetivo),
      ),
    );
    // Allí también se puede cambiar el objetivo.
    final o = await _objetivo.leer();
    if (mounted) setState(() => _objetivos = o);
  }

  @override
  Widget build(BuildContext context) {
    final dia = _dia;
    return Scaffold(
      backgroundColor: AppTheme.fondo,
      appBar: AppBar(
        title: const Text('Rival del día'),
        actions: [
          IconButton(
            tooltip: 'Calendario y resúmenes',
            icon: const Icon(Icons.calendar_month),
            onPressed: _verResumen,
          ),
          IconButton(
            tooltip: 'Álbum de vencidos',
            icon: const Icon(Icons.collections_bookmark_outlined),
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute(
                builder: (_) => AlbumCaminataPage(caminata: _caminata),
              ),
            ),
          ),
          if (dia?.pasos.encendido ?? false)
            PopupMenuButton<void>(
              itemBuilder: (_) => [
                PopupMenuItem(
                  onTap: _detener,
                  child: const Text('Apagar el contador de pasos'),
                ),
              ],
            ),
        ],
      ),
      body: SafeArea(
        child: dia == null
            ? Center(
                child: _fallo
                    ? const Text('No se pudo cargar el rival.')
                    : const CircularProgressIndicator(),
              )
            : ListView(
                padding: const EdgeInsets.all(20),
                children: [
                  if (dia.rival != null)
                    _rival(dia.rival!, dia.pasos)
                  else
                    const Padding(
                      padding: EdgeInsets.symmetric(vertical: 60),
                      child: Text(
                        'Conéctate a internet para conocer a tu rival de hoy.',
                        textAlign: TextAlign.center,
                      ),
                    ),
                  const SizedBox(height: 20),
                  _contador(dia.pasos),
                ],
              ),
      ),
    );
  }

  Widget _rival(Rival r, EstadoPasos e) {
    final faltan = (r.meta - e.pasos).clamp(0, r.meta);
    final m = r.monstruo;
    return Column(
      children: [
        Container(
          height: 300,
          width: double.infinity,
          clipBehavior: Clip.antiAlias,
          decoration: BoxDecoration(
            color: const Color(0xFF26343B),
            borderRadius: BorderRadius.circular(AppTheme.radioGrande),
          ),
          child: Stack(
            alignment: Alignment.center,
            children: [
              // Al morir se desvanece: queda el trofeo.
              if (r.vencido)
                const Icon(
                  Icons.emoji_events,
                  color: AppTheme.acento,
                  size: 120,
                ),
              Positioned.fill(
                child: _dibujo != null
                    ? EnemigoAnimado(
                        enemigo: _dibujo!,
                        accion: r.vencido
                            ? 'death'
                            : _finGolpe != null
                            ? 'damage'
                            : 'idle',
                        version: r.vencido ? 0 : _golpes,
                      )
                    : r.vencido
                    ? const SizedBox.shrink()
                    : Image(
                        image: ImagenGuardada(m.imagenPortada),
                        fit: BoxFit.contain,
                        errorBuilder: (_, _, _) => const Icon(
                          Icons.bug_report,
                          color: AppTheme.jade,
                          size: 64,
                        ),
                      ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 16),
        Text(
          m.nombre,
          textAlign: TextAlign.center,
          style: const TextStyle(
            color: AppTheme.texto,
            fontSize: 24,
            fontWeight: FontWeight.bold,
          ),
        ),
        Text(m.tier.etiqueta, style: const TextStyle(color: AppTheme.jade)),
        const SizedBox(height: 16),
        ClipRRect(
          borderRadius: BorderRadius.circular(8),
          child: LinearProgressIndicator(
            value: faltan / r.meta,
            minHeight: 16,
            color: AppTheme.peligro,
            backgroundColor: AppTheme.peligro.withValues(alpha: 0.15),
            semanticsLabel: 'Vida del rival',
          ),
        ),
        const SizedBox(height: 8),
        Text(
          r.vencido
              ? '¡Derrotado! Mañana llega otro rival.'
              : 'Llevas ${miles(e.pasos)} de ${miles(r.meta)} pasos. '
                    'Le quedan ${miles(faltan)} de vida.',
          textAlign: TextAlign.center,
          style: const TextStyle(color: AppTheme.texto, fontSize: 16),
        ),
      ],
    );
  }

  Widget _contador(EstadoPasos e) {
    if (!e.sensor) {
      return const Text(
        'Este teléfono no tiene sensor de pasos.',
        textAlign: TextAlign.center,
        style: TextStyle(color: AppTheme.jade),
      );
    }
    if (!e.contando) {
      return Column(
        children: [
          const Text(
            'Enciende el contador y tus pasos golpearán al rival, aunque la '
            'app esté cerrada. Verás el avance en una notificación. Si no lo '
            'derrotas hoy, escapa.',
            textAlign: TextAlign.center,
            style: TextStyle(color: AppTheme.jade),
          ),
          const SizedBox(height: 16),
          FilledButton.icon(
            onPressed: _empezar,
            icon: const Icon(Icons.directions_walk),
            label: const Text('Empezar a caminar'),
          ),
        ],
      );
    }
    return Column(
      children: [
        RachaCard(
          estado: e,
          objetivos: _objetivos!,
          alCambiarObjetivo: _cambiarObjetivo,
          alAbrir: _verResumen,
        ),
        const SizedBox(height: 12),
        DatosPasos(
          pasos: e.pasos,
          cuerpo: e.cuerpo,
          alPedirCuerpo: _editarCuerpo,
        ),
        const SizedBox(height: 12),
        OutlinedButton.icon(
          onPressed: _verResumen,
          icon: const Icon(Icons.calendar_month),
          label: const Text('Ver calendario y resúmenes'),
        ),
      ],
    );
  }
}
