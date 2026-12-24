import 'dart:async';

import 'package:flutter/material.dart';

import '../../game/combate/combate_controller.dart';
import '../../game/combate/musica_combate.dart';
import '../../game/combate/reflejo_jugador.dart';
import '../../game/ejercicios/catalogo_ejercicios.dart';
import '../../game/ejercicios/ejercicio.dart';
import '../../models/bioma.dart';
import '../../models/enums.dart';
import '../../models/monstruo.dart';
import '../../models/nivel.dart';
import '../../models/usuario.dart';
import '../../services/enemigos_service.dart';
import '../../services/firestore_service.dart';
import '../../utils/avatares.dart';
import '../../widgets/avatar_modular.dart';
import '../../theme/app_theme.dart';
import 'resultado_page.dart';
import 'widgets/camara_ejercicio.dart';
import 'widgets/enemigo_animado.dart';

/// Pantalla del loop de combate: arena con el monstruo arriba,
/// cámara con detección de ejercicio abajo. Cada rep válida golpea
/// al monstruo a través del [CombateController].
class CombatePage extends StatefulWidget {
  final Nivel nivel;
  final Usuario usuario;

  const CombatePage({super.key, required this.nivel, required this.usuario});

  @override
  State<CombatePage> createState() => _CombatePageState();
}

class _CombatePageState extends State<CombatePage> with WidgetsBindingObserver {
  final _firestore = FirestoreService();
  final _musicaCtrl = MusicaCombateController();
  final _enemigosService = EnemigosService();

  /// Enemigos del formato nuevo, por id. Los demás siguen con sus GIF.
  final Map<String, EnemigoRedisenado> _redisenados = {};

  CombateController? _controller;
  Bioma? _bioma;
  String? _errorCarga;

  /// Instancias con estado de los detectores, una por ejercicio del nivel.
  final Map<String, Ejercicio> _ejercicios = {};

  bool _navegado = false;
  bool _mostrandoDanioMonstruo = false;
  int _ultimaVersionGolpe = 0;
  Timer? _timerDanio;

  bool _mostrandoAtaque = false;
  int _ultimaVersionAtaque = 0;
  Timer? _timerAtaque;

  /// Monstruo recién derrotado mientras se ve su animación de muerte.
  MonstruoEnCombate? _muriendo;
  int _ultimaVersionMuerte = 0;
  Timer? _timerMuerte;
  Timer? _timerResultado;
  bool _pausaAbierta = false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _cargar();
  }

  /// Si el jugador recibe una llamada o cambia de app, el combate se pausa: el
  /// monstruo seguía atacando con la cámara apagada.
  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.paused) _pausar();
  }

  Future<void> _cargar() async {
    try {
      final bioma = await _firestore.obtenerBioma(widget.nivel.biomaId);

      final monstruosPorId = <String, Monstruo>{};
      for (final encuentro in widget.nivel.encuentros) {
        if (monstruosPorId.containsKey(encuentro.monstruoId)) continue;
        // El enemigo final no vive en Firestore: es el reflejo del jugador,
        // generado a partir de su propio perfil.
        if (ReflejoJugador.esReflejo(encuentro.monstruoId)) {
          monstruosPorId[encuentro.monstruoId] = ReflejoJugador.crear(
            widget.usuario,
          );
          continue;
        }
        final monstruo = await _firestore.obtenerMonstruo(encuentro.monstruoId);
        if (monstruo != null) monstruosPorId[encuentro.monstruoId] = monstruo;
      }
      if (!mounted) return;
      if (monstruosPorId.isEmpty) {
        setState(
          () => _errorCarga =
              'El nivel no tiene monstruos válidos. Revisa su configuración en el panel admin.',
        );
        return;
      }

      final cargaEnemigos = Future.wait([
        for (final m in monstruosPorId.values)
          if (!ReflejoJugador.esReflejo(m.id))
            _enemigosService.cargar(m).then((e) {
              if (e != null) _redisenados[m.id] = e;
            }),
      ]);

      // Música adaptativa por capas; el evento `silencio` la desactiva.
      if (!widget.nivel.eventos.contains(EventoNivel.silencio)) {
        final musicaId = widget.nivel.musicaIdOverride ?? bioma?.musicaId;
        if (musicaId != null && musicaId.isNotEmpty) {
          final musica = await _firestore.obtenerMusica(musicaId);
          if (musica != null && musica.url.isNotEmpty) {
            await _musicaCtrl.cargar(musica.url);
          }
        }
      }

      // "Tus fantasmas": si el nivel lo usa, el promedio histórico de reps del
      // jugador endurece al enemigo. Solo se consulta cuando hace falta.
      int repsPromedio = 0;
      final usaFantasmas = widget.nivel.encuentros.any(
        (e) => e.eventos.contains(EventoMonstruo.tusFantasmas),
      );
      if (usaFantasmas) {
        final intentos = await _firestore.obtenerIntentosNivel(
          widget.usuario.uid,
        );
        if (intentos.isNotEmpty) {
          final suma = intentos.fold<int>(0, (s, it) => s + it.aciertos);
          repsPromedio = (suma / intentos.length).round();
        }
      }

      await cargaEnemigos;

      final controller = CombateController(
        nivel: widget.nivel,
        monstruosPorId: monstruosPorId,
        vidaBaseJugador: widget.usuario.vidaBase,
        danioBaseJugador: widget.usuario.danioBase,
        repsPromedioHistorico: repsPromedio,
      );
      for (final id in widget.nivel.ejerciciosCodigo) {
        final ejercicio = CatalogoEjercicios.crearPorId(id);
        if (ejercicio != null) _ejercicios[id] = ejercicio;
      }
      // Fallback si el nivel no trae ejercicios válidos.
      _ejercicios.putIfAbsent(
        'push_up',
        () => CatalogoEjercicios.crearPorId('push_up')!,
      );

      if (!mounted) {
        controller.dispose();
        return;
      }
      controller.addListener(_onCombateCambio);
      // Tener listas las animaciones evita el parpadeo del primer golpe.
      for (final m in monstruosPorId.values) {
        if (_redisenados.containsKey(m.id)) continue;
        for (final url in m.animaciones.values) {
          if (url.isNotEmpty) {
            unawaited(
              precacheImage(NetworkImage(url), context, onError: (_, _) {}),
            );
          }
        }
      }
      setState(() {
        _bioma = bioma;
        _controller = controller;
      });
    } catch (e) {
      if (mounted) setState(() => _errorCarga = 'Error al cargar el nivel: $e');
    }
  }

  void _onCombateCambio() {
    final controller = _controller;
    if (controller == null || !mounted) return;

    // Música adaptativa: cruzar capas según la vida del monstruo y del jugador.
    final m = controller.monstruoActual;
    if (m != null) {
      _musicaCtrl.actualizarIntensidad(
        m.fraccionVida,
        controller.fraccionVidaJugador,
      );
    }

    // Mostrar brevemente la animación de daño cuando el monstruo recibe golpe.
    if (controller.versionGolpeMonstruo != _ultimaVersionGolpe) {
      _ultimaVersionGolpe = controller.versionGolpeMonstruo;
      _mostrandoDanioMonstruo = true;
      // El golpe interrumpe el ataque: si no, este se reanudaba cortado.
      _mostrandoAtaque = false;
      _timerDanio?.cancel();
      _timerDanio = Timer(_duracion(m, 'damage', 600), () {
        if (mounted) setState(() => _mostrandoDanioMonstruo = false);
      });
    }

    if (controller.versionAtaqueMonstruo != _ultimaVersionAtaque) {
      _ultimaVersionAtaque = controller.versionAtaqueMonstruo;
      _mostrandoAtaque = true;
      _mostrandoDanioMonstruo = false;
      _timerAtaque?.cancel();
      _timerAtaque = Timer(_duracion(m, 'attack', 700), () {
        if (mounted) setState(() => _mostrandoAtaque = false);
      });
    }

    if (controller.versionMuerte != _ultimaVersionMuerte) {
      _ultimaVersionMuerte = controller.versionMuerte;
      _muriendo = controller.ultimoDerrotado;
      _mostrandoDanioMonstruo = false;
      _timerMuerte?.cancel();
      _timerMuerte = Timer(_duracion(_muriendo, 'death', 1100), () {
        if (mounted) setState(() => _muriendo = null);
      });
    }

    if (!_navegado &&
        (controller.fase == FaseCombate.victoria ||
            controller.fase == FaseCombate.derrota)) {
      _navegado = true;
      _musicaCtrl.detener();
      // En la victoria, dejar ver la muerte del último enemigo antes de salir.
      final espera = controller.fase == FaseCombate.victoria
          ? _duracion(controller.ultimoDerrotado, 'death', 1000)
          : Duration.zero;
      _timerResultado = Timer(espera, () {
        if (!mounted) return;
        Navigator.of(context).pushReplacement(
          MaterialPageRoute(
            builder: (_) => ResultadoPage(
              nivel: widget.nivel,
              usuario: widget.usuario,
              victoria: controller.fase == FaseCombate.victoria,
              reps: controller.repsTotales,
              perfectos: controller.repsPerfectas,
              desaciertos: controller.repsFallidas,
              duracionSegundos: controller.segundosTranscurridos,
              bonusRecompensa: controller.flaquezaBonusFraccion,
            ),
          ),
        );
      });
    }
  }

  Duration _duracion(MonstruoEnCombate? m, String accion, int porDefecto) =>
      _redisenados[m?.base.id]?.animaciones[accion]?.duracion ??
      Duration(milliseconds: porDefecto);

  Future<void> _iniciarCombate() async {
    _controller?.iniciar();
    _musicaCtrl.iniciar();
  }

  Future<void> _pausar() async {
    if (_pausaAbierta || _controller?.fase != FaseCombate.enCurso) return;
    _pausaAbierta = true;
    _controller?.pausar();
    _musicaCtrl.pausar();
    await showDialog(
      context: context,
      barrierDismissible: false,
      // Sin esto, "atrás" cerraba el diálogo y el combate quedaba congelado.
      builder: (dialogContext) => PopScope(
        canPop: false,
        child: AlertDialog(
          title: const Text('Pausa'),
          actions: [
            TextButton(
              onPressed: () {
                Navigator.of(dialogContext).pop();
                Navigator.of(context).pop(); // abandona el combate
              },
              child: const Text('Abandonar'),
            ),
            FilledButton(
              onPressed: () {
                Navigator.of(dialogContext).pop();
                _controller?.reanudar();
                _musicaCtrl.reanudar();
              },
              child: const Text('Continuar'),
            ),
          ],
        ),
      ),
    );
    _pausaAbierta = false;
  }

  Ejercicio get _ejercicioActual {
    final id = _controller?.ejercicioActualId ?? 'push_up';
    return _ejercicios[id] ?? _ejercicios.values.first;
  }

  /// El Reflejo no tiene gifs: se dibuja con el avatar del propio jugador.
  /// El borde comunica su estado (rojo = furia, cian = inmune) y al recibir
  /// daño se encoge brevemente.
  Widget _avatarReflejo(MonstruoEnCombate m) {
    final usuario = widget.usuario;

    Color borde = AppTheme.celadon.withValues(alpha: 0.45);
    if (m.inmune) borde = AppTheme.teal;
    if (m.furiaActiva) borde = AppTheme.peligro;

    final lado = _mostrandoDanioMonstruo ? 110.0 : 140.0;

    // El Reflejo es tu yo sombrío: el avatar modular con tinte corrupto. Si el
    // jugador aún usa avatar legacy, se cae al ícono+color.
    final Widget interior;
    if (usuario.tieneAvatarModular) {
      interior = Opacity(
        opacity: m.muerto ? 0.3 : 1.0,
        child: AvatarModular(
          partes: usuario.avatarPartes,
          tintes: usuario.avatarTintes,
          tamano: lado,
          corrupto: true,
        ),
      );
    } else {
      final tieneAvatar = usuario.avatarIcono.isNotEmpty;
      final icono = tieneAvatar
          ? Avatares.icono(usuario.avatarIcono)
          : Icons.person;
      interior = Icon(
        icono,
        size: lado * 0.5,
        color: Colors.white.withValues(alpha: m.muerto ? 0.3 : 1.0),
      );
    }

    final fondo = m.muerto
        ? AppTheme.superficie
        : (usuario.tieneAvatarModular
              ? Colors.black.withValues(alpha: 0.35)
              : Avatares.color(
                  usuario.avatarColor,
                  porDefecto: AppTheme.primario,
                ));

    return Center(
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 150),
        width: lado,
        height: lado,
        clipBehavior: Clip.antiAlias,
        alignment: Alignment.center,
        decoration: BoxDecoration(
          shape: BoxShape.circle,
          color: fondo,
          border: Border.all(color: borde, width: 4),
          boxShadow: [
            BoxShadow(
              color: borde.withValues(alpha: 0.45),
              blurRadius: 24,
              spreadRadius: 4,
            ),
          ],
        ),
        child: interior,
      ),
    );
  }

  Widget _enemigoRedisenado(MonstruoEnCombate m, EnemigoRedisenado enemigo) {
    final (accion, version) = m.muerto
        ? ('death', _ultimaVersionMuerte)
        : _mostrandoDanioMonstruo
        ? ('damage', _ultimaVersionGolpe)
        : _mostrandoAtaque
        ? ('attack', _ultimaVersionAtaque)
        : ('idle', 0);
    return EnemigoAnimado(enemigo: enemigo, accion: accion, version: version);
  }

  String _animacionMonstruo(MonstruoEnCombate m) {
    String? url;
    if (m.muerto) {
      url = m.base.animaciones['death'];
    } else if (_mostrandoDanioMonstruo) {
      url = m.base.animaciones['damage'];
    } else if (_mostrandoAtaque) {
      url = m.base.animaciones['attack'];
    }
    if (url == null || url.isEmpty) url = m.base.animaciones['idle'];
    if (url == null || url.isEmpty) url = m.base.imagenPortada;
    return url;
  }

  @override
  Widget build(BuildContext context) {
    if (_errorCarga != null) {
      return Scaffold(
        appBar: AppBar(title: Text(widget.nivel.nombre)),
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(32),
            child: Text(
              _errorCarga!,
              textAlign: TextAlign.center,
              style: const TextStyle(color: AppTheme.jade),
            ),
          ),
        ),
      );
    }

    final controller = _controller;
    if (controller == null) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }

    return PopScope(
      canPop: false,
      onPopInvokedWithResult: (salio, _) {
        if (salio) return;
        if (controller.fase == FaseCombate.preparado) {
          Navigator.of(context).pop();
        } else {
          _pausar();
        }
      },
      child: Scaffold(
        backgroundColor: Colors.black,
        body: ListenableBuilder(
          listenable: controller,
          builder: (context, _) {
            // Terremoto: sacude toda la escena (puramente visual).
            final (sx, sy) = controller.sacudida;
            return Stack(
              fit: StackFit.expand,
              children: [
                Transform.translate(
                  offset: Offset(sx * 3, sy * 3),
                  child: Column(
                    children: [
                      Expanded(flex: 4, child: _buildArena(controller)),
                      Expanded(flex: 5, child: _buildZonaCamara(controller)),
                    ],
                  ),
                ),
                if (controller.oscuridadActiva)
                  IgnorePointer(
                    child: Container(
                      color: Colors.black.withValues(alpha: 0.55),
                    ),
                  ),
                // Apagón: negro total intermitente sobre la escena.
                if (controller.pantallaApagada)
                  const IgnorePointer(
                    child: ColoredBox(
                      color: Colors.black,
                      child: SizedBox.expand(),
                    ),
                  ),
                // Tormenta: velo de distracción con destellos de relámpago.
                if (controller.tormentaActiva)
                  IgnorePointer(
                    child: Container(
                      color: controller.tormentaDestello
                          ? Colors.white.withValues(alpha: 0.35)
                          : Colors.indigo.withValues(alpha: 0.12),
                    ),
                  ),
                // Telegrafiado: aviso central con cuenta atrás (esquivar / quieto).
                if (controller.telegrafiadoActivo)
                  _buildTelegrafiado(controller),
                if (controller.mostrarBotonRendirse)
                  _buildBotonFlaqueza(controller),
                if (controller.fase == FaseCombate.preparado)
                  _buildOverlayInicio(controller),
              ],
            );
          },
        ),
      ),
    );
  }

  Widget _buildArena(CombateController controller) {
    final m = _muriendo ?? controller.monstruoActual;
    return Stack(
      fit: StackFit.expand,
      children: [
        if (_bioma != null && _bioma!.gifUrl.isNotEmpty)
          Image.network(
            _bioma!.gifUrl,
            fit: BoxFit.cover,
            errorBuilder: (_, _, _) => Container(color: Colors.black),
          )
        else
          Container(color: Colors.black),
        Container(
          decoration: BoxDecoration(
            gradient: LinearGradient(
              begin: Alignment.topCenter,
              end: Alignment.bottomCenter,
              colors: [Colors.black.withValues(alpha: 0.5), Colors.transparent],
            ),
          ),
        ),
        SafeArea(
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
            child: Column(
              children: [
                Row(
                  children: [
                    IconButton(
                      onPressed: _pausar,
                      icon: const Icon(
                        Icons.pause_circle_outline,
                        color: Colors.white,
                        size: 30,
                      ),
                    ),
                    Expanded(
                      child: Text(
                        widget.nivel.nombre,
                        textAlign: TextAlign.center,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                          color: Colors.white,
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ),
                    _chipTiempo(controller),
                  ],
                ),
                if (m != null) ...[
                  Expanded(
                    child: ReflejoJugador.esReflejo(m.base.id)
                        ? _avatarReflejo(m)
                        : _redisenados[m.base.id] != null
                        ? _enemigoRedisenado(m, _redisenados[m.base.id]!)
                        : Image.network(
                            _animacionMonstruo(m),
                            fit: BoxFit.contain,
                            gaplessPlayback: true,
                            errorBuilder: (_, _, _) => const Icon(
                              Icons.bug_report,
                              color: AppTheme.jade,
                              size: 64,
                            ),
                          ),
                  ),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      if (m.inmune)
                        const Padding(
                          padding: EdgeInsets.only(right: 8),
                          child: Icon(
                            Icons.shield,
                            color: AppTheme.teal,
                            size: 18,
                          ),
                        ),
                      if (m.furiaActiva)
                        const Padding(
                          padding: EdgeInsets.only(right: 8),
                          child: Icon(
                            Icons.whatshot,
                            color: AppTheme.peligro,
                            size: 18,
                          ),
                        ),
                      Flexible(
                        child: Text(
                          '${m.base.nombre} · ${m.base.tier.etiqueta}'
                          '  (${controller.encuentroActualNumero}/${controller.totalEncuentros})',
                          overflow: TextOverflow.ellipsis,
                          style: const TextStyle(
                            color: Colors.white,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ),
                    ],
                  ),
                  if (controller.faseActualEtiqueta.isNotEmpty)
                    Padding(
                      padding: const EdgeInsets.only(top: 8),
                      child: _chipEvento(
                        Icons.auto_mode,
                        'Fase: ${controller.faseActualEtiqueta}',
                      ),
                    ),
                  const SizedBox(height: 10),
                  _barraVida(
                    fraccion: m.fraccionVida,
                    color: AppTheme.peligro,
                    texto: '${m.vida.ceil()} / ${m.vidaMax.ceil()}',
                  ),
                  const SizedBox(height: 10),
                  _chipsEventos(controller, m),
                  const SizedBox(height: 12),
                ],
              ],
            ),
          ),
        ),
      ],
    );
  }

  /// Chips de las reglas activas del combate (eventos de nivel + del monstruo),
  /// para que el jugador entienda qué dinámicas están en juego. El cronómetro
  /// se omite porque ya tiene su propio chip de tiempo.
  Widget _chipsEventos(CombateController controller, MonstruoEnCombate m) {
    final chips = <Widget>[];
    // Eventos de nivel ACTIVOS (incluye los que active la fase vigente).
    for (final e in controller.eventosNivelActivos) {
      if (e == EventoNivel.cronometro) continue;
      chips.add(_chipEvento(_iconoEventoNivel(e), e.etiqueta));
    }
    for (final e in m.eventos) {
      chips.add(_chipEvento(_iconoEventoMonstruo(e), e.etiqueta));
    }
    if (chips.isEmpty) return const SizedBox.shrink();
    return Wrap(
      alignment: WrapAlignment.center,
      spacing: 8,
      runSpacing: 6,
      children: chips,
    );
  }

  Widget _chipEvento(IconData icono, String etiqueta) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: AppTheme.superficie.withValues(alpha: 0.78),
        borderRadius: BorderRadius.circular(10),
        border: Border.all(
          color: AppTheme.celadon.withValues(alpha: 0.4),
          width: 1,
        ),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icono, size: 13, color: AppTheme.celadon),
          const SizedBox(width: 6),
          Text(
            etiqueta,
            style: const TextStyle(color: Colors.white, fontSize: 11),
          ),
        ],
      ),
    );
  }

  IconData _iconoEventoNivel(EventoNivel e) {
    switch (e) {
      case EventoNivel.oscuridad:
        return Icons.nightlight_round;
      case EventoNivel.tormenta:
        return Icons.thunderstorm;
      case EventoNivel.cronometro:
        return Icons.timer;
      case EventoNivel.poseEspejada:
        return Icons.flip;
      case EventoNivel.silencio:
        return Icons.music_off;
      case EventoNivel.cambioEjercicio:
        return Icons.swap_horiz;
      case EventoNivel.ventisca:
        return Icons.ac_unit;
      case EventoNivel.velocidadLuz:
        return Icons.bolt;
      case EventoNivel.metronomo:
        return Icons.av_timer;
      case EventoNivel.crescendo:
        return Icons.trending_up;
      case EventoNivel.intervalos:
        return Icons.repeat;
      case EventoNivel.sobrecarga:
        return Icons.battery_charging_full;
      case EventoNivel.berserker:
        return Icons.bloodtype;
      case EventoNivel.cargaExplosiva:
        return Icons.flash_on;
      case EventoNivel.calentamiento:
        return Icons.thermostat;
      case EventoNivel.nieblaToxica:
        return Icons.cloud;
      case EventoNivel.apagon:
        return Icons.flash_off;
      case EventoNivel.terremoto:
        return Icons.vibration;
      case EventoNivel.flaqueza:
        return Icons.psychology;
      case EventoNivel.comboPerfecto:
        return Icons.stars;
      case EventoNivel.segundoAliento:
        return Icons.favorite;
      case EventoNivel.pausaObligada:
        return Icons.front_hand;
      case EventoNivel.feedbackMentiroso:
        return Icons.visibility_off;
    }
  }

  IconData _iconoEventoMonstruo(EventoMonstruo e) {
    switch (e) {
      case EventoMonstruo.furia:
        return Icons.whatshot;
      case EventoMonstruo.escudo:
        return Icons.shield;
      case EventoMonstruo.regeneracion:
        return Icons.healing;
      case EventoMonstruo.enrageProgresivo:
        return Icons.speed;
      case EventoMonstruo.contraataque:
        return Icons.replay;
      case EventoMonstruo.inmunidadTemporal:
        return Icons.shield_moon;
      case EventoMonstruo.multiplicacion:
        return Icons.copy_all;
      case EventoMonstruo.curacionSagrada:
        return Icons.auto_awesome;
      case EventoMonstruo.quebrantable:
        return Icons.lock;
      case EventoMonstruo.ecoMaldito:
        return Icons.graphic_eq;
      case EventoMonstruo.vampiro:
        return Icons.water_drop;
      case EventoMonstruo.espinas:
        return Icons.grass;
      case EventoMonstruo.corazaAlterna:
        return Icons.security;
      case EventoMonstruo.fenix:
        return Icons.flare;
      case EventoMonstruo.enjambre:
        return Icons.grain;
      case EventoMonstruo.lasDesgracias:
        return Icons.sentiment_very_dissatisfied;
      case EventoMonstruo.tusFantasmas:
        return Icons.person_search;
      case EventoMonstruo.ataqueTelegrafiado:
        return Icons.crisis_alert;
      case EventoMonstruo.adaptacion:
        return Icons.psychology_alt;
      case EventoMonstruo.refuerzos:
        return Icons.groups;
      case EventoMonstruo.economia:
        return Icons.savings;
    }
  }

  /// Telegrafiado: aviso central a pantalla completa con cuenta atrás. En modo
  /// ESQUIVAR el jugador debe completar una rep antes de que llegue a 0; en modo
  /// QUIETO debe NO moverse hasta que pase.
  Widget _buildTelegrafiado(CombateController controller) {
    final esquivar = controller.telegrafiadoEsEsquivar;
    final color = esquivar ? AppTheme.acento : AppTheme.peligro;
    final titulo = esquivar ? '¡ESQUIVA!' : '¡QUIETO!';
    final sub = esquivar ? 'Completa una repetición' : 'No te muevas';
    return IgnorePointer(
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              '${controller.telegrafiadoRestanteSeg}',
              style: TextStyle(
                color: color,
                fontSize: 84,
                fontWeight: FontWeight.bold,
                shadows: const [Shadow(color: Colors.black, blurRadius: 10)],
              ),
            ),
            Text(
              titulo,
              style: TextStyle(
                color: color,
                fontSize: 30,
                fontWeight: FontWeight.bold,
                shadows: const [Shadow(color: Colors.black, blurRadius: 8)],
              ),
            ),
            Text(
              sub,
              style: const TextStyle(
                color: Colors.white,
                fontSize: 14,
                shadows: [Shadow(color: Colors.black, blurRadius: 6)],
              ),
            ),
          ],
        ),
      ),
    );
  }

  /// Flaqueza: botón tentador de rendirse que aparece y desaparece. Resistirlo
  /// todo el combate da bonus de recompensa.
  Widget _buildBotonFlaqueza(CombateController controller) {
    return Positioned(
      bottom: 90,
      left: 0,
      right: 0,
      child: Center(
        child: ElevatedButton.icon(
          style: ElevatedButton.styleFrom(
            backgroundColor: AppTheme.peligro,
            foregroundColor: Colors.white,
            padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14),
          ),
          onPressed: () => _confirmarRendirse(controller),
          icon: const Icon(Icons.flag),
          label: const Text(
            'Rendirse',
            style: TextStyle(fontWeight: FontWeight.bold),
          ),
        ),
      ),
    );
  }

  Future<void> _confirmarRendirse(CombateController controller) async {
    if (_pausaAbierta || controller.fase != FaseCombate.enCurso) return;
    // Pausado mientras decide: si el combate terminaba con este diálogo abierto,
    // la pantalla de resultado reemplazaba al diálogo y no al combate.
    _pausaAbierta = true;
    controller.pausar();
    final rendirse = await showDialog<bool>(
      context: context,
      barrierDismissible: false,
      builder: (dialogContext) => AlertDialog(
        title: const Text('¿Rendirse?'),
        content: const Text(
          'Si aguantas sin rendirte ganarás recompensa extra. ¿Seguro que quieres abandonar?',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(dialogContext).pop(false),
            child: const Text('Seguir luchando'),
          ),
          FilledButton(
            style: FilledButton.styleFrom(backgroundColor: AppTheme.peligro),
            onPressed: () => Navigator.of(dialogContext).pop(true),
            child: const Text('Rendirse'),
          ),
        ],
      ),
    );
    _pausaAbierta = false;
    if (!mounted) return;
    rendirse == true ? controller.rendirse() : controller.reanudar();
  }

  /// Indicadores en vivo de los eventos de riesgo/recompensa del jugador
  /// (combo de sobrecarga, medidor de carga, fase de intervalos).
  Widget _indicadoresJugador(CombateController controller) {
    final activos = controller.eventosNivelActivos;
    final chips = <Widget>[];
    if (activos.contains(EventoNivel.sobrecarga) &&
        controller.comboSobrecarga > 1.0) {
      chips.add(
        _chipVivo(
          Icons.battery_charging_full,
          'x${controller.comboSobrecarga.toStringAsFixed(1)}',
          AppTheme.celadon,
        ),
      );
    }
    if (activos.contains(EventoNivel.cargaExplosiva) &&
        controller.cargaActual > 0) {
      chips.add(
        _chipVivo(
          Icons.flash_on,
          '${controller.cargaActual}/${controller.cargaTope}',
          AppTheme.celadon,
        ),
      );
    }
    if (activos.contains(EventoNivel.intervalos)) {
      chips.add(
        controller.enFaseEsprint
            ? _chipVivo(
                Icons.local_fire_department,
                'ESPRINT',
                AppTheme.peligro,
              )
            : _chipVivo(Icons.self_improvement, 'DESCANSO', AppTheme.teal),
      );
    }
    if (activos.contains(EventoNivel.comboPerfecto) &&
        controller.comboPerfecto > 0) {
      chips.add(
        _chipVivo(
          Icons.stars,
          '${controller.comboPerfecto} perfectas',
          AppTheme.celadon,
        ),
      );
    }
    if (chips.isEmpty) return const SizedBox.shrink();
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Wrap(spacing: 8, runSpacing: 6, children: chips),
    );
  }

  Widget _chipVivo(IconData icono, String texto, Color color) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: AppTheme.superficie.withValues(alpha: 0.82),
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: color.withValues(alpha: 0.85), width: 1.2),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icono, size: 14, color: color),
          const SizedBox(width: 6),
          Text(
            texto,
            style: TextStyle(
              color: color,
              fontSize: 12,
              fontWeight: FontWeight.bold,
            ),
          ),
        ],
      ),
    );
  }

  Widget _chipTiempo(CombateController controller) {
    final restantes = controller.segundosRestantes;
    final segundos = restantes ?? controller.segundosTranscurridos;
    final urgente = restantes != null && restantes <= 15;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: urgente
            ? AppTheme.peligro.withValues(alpha: 0.85)
            : AppTheme.superficie.withValues(alpha: 0.78),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
          color: (urgente ? AppTheme.peligro : AppTheme.celadon).withValues(
            alpha: 0.4,
          ),
          width: 1,
        ),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(
            restantes != null ? Icons.timer : Icons.schedule,
            color: Colors.white,
            size: 16,
          ),
          const SizedBox(width: 4),
          Text(
            '${(segundos ~/ 60).toString().padLeft(2, '0')}:${(segundos % 60).toString().padLeft(2, '0')}',
            style: const TextStyle(color: Colors.white),
          ),
        ],
      ),
    );
  }

  Widget _buildZonaCamara(CombateController controller) {
    final info = CatalogoEjercicios.infoPorId(controller.ejercicioActualId);
    return Stack(
      fit: StackFit.expand,
      children: [
        CamaraEjercicio(
          ejercicio: _ejercicioActual,
          activo: controller.fase == FaseCombate.enCurso,
          onResultado: controller.repCompletada,
          espejado: widget.nivel.eventos.contains(EventoNivel.poseEspejada),
          mentir: controller.feedbackMentirosoActivo,
        ),
        Positioned(
          left: 16,
          right: 16,
          bottom: 16,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (controller.ultimoEvento.isNotEmpty)
                Center(
                  child: Container(
                    margin: const EdgeInsets.only(bottom: 12),
                    padding: const EdgeInsets.symmetric(
                      horizontal: 14,
                      vertical: 6,
                    ),
                    decoration: BoxDecoration(
                      color: AppTheme.superficie.withValues(alpha: 0.82),
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(
                        color: AppTheme.celadon.withValues(alpha: 0.4),
                        width: 1,
                      ),
                    ),
                    child: Text(
                      controller.ultimoEvento,
                      style: const TextStyle(
                        color: AppTheme.celadon,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                ),
              Row(
                children: [
                  Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 14,
                      vertical: 8,
                    ),
                    decoration: BoxDecoration(
                      color: AppTheme.superficie.withValues(alpha: 0.82),
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(
                        color: AppTheme.celadon.withValues(alpha: 0.35),
                        width: 1,
                      ),
                    ),
                    child: Text(
                      '${info?.nombre ?? controller.ejercicioActualId} · ${controller.repsTotales} reps',
                      style: const TextStyle(
                        color: Colors.white,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 10),
              _indicadoresJugador(controller),
              _barraVida(
                fraccion: controller.fraccionVidaJugador,
                color: AppTheme.celadon,
                texto:
                    'Tú: ${controller.vidaJugador.ceil()} / ${controller.vidaMaxJugador.ceil()}',
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _barraVida({
    required double fraccion,
    required Color color,
    required String texto,
  }) {
    return Stack(
      alignment: Alignment.center,
      children: [
        ClipRRect(
          borderRadius: BorderRadius.circular(11),
          child: LinearProgressIndicator(
            value: fraccion,
            minHeight: 22,
            backgroundColor: AppTheme.fondo.withValues(alpha: 0.6),
            valueColor: AlwaysStoppedAnimation(color),
          ),
        ),
        Text(
          texto,
          style: const TextStyle(
            color: Colors.black,
            fontSize: 12,
            fontWeight: FontWeight.bold,
          ),
        ),
      ],
    );
  }

  Widget _buildOverlayInicio(CombateController controller) {
    final info = CatalogoEjercicios.infoPorId(controller.ejercicioActualId);
    return Container(
      color: Colors.black.withValues(alpha: 0.92),
      child: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(32),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                widget.nivel.nombre,
                textAlign: TextAlign.center,
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 28,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 12),
              Text(
                widget.nivel.descripcion,
                textAlign: TextAlign.center,
                style: const TextStyle(color: AppTheme.jade),
              ),
              const SizedBox(height: 28),
              Text(
                'Ejercicio: ${info?.nombre ?? controller.ejercicioActualId}\n'
                'Enemigos: ${controller.totalEncuentros}'
                '${controller.limiteTiempoSeg != null ? '\nTiempo límite: ${controller.limiteTiempoSeg} s' : ''}',
                textAlign: TextAlign.center,
                style: const TextStyle(color: Colors.white, fontSize: 16),
              ),
              if (widget.nivel.eventos.isNotEmpty) ...[
                const SizedBox(height: 20),
                Wrap(
                  alignment: WrapAlignment.center,
                  spacing: 10,
                  runSpacing: 8,
                  children: [
                    for (final evento in widget.nivel.eventos)
                      Chip(
                        label: Text(evento.etiqueta),
                        backgroundColor: AppTheme.superficieAlta,
                        side: BorderSide(
                          color: AppTheme.celadon.withValues(alpha: 0.4),
                          width: 1,
                        ),
                        labelStyle: const TextStyle(color: Colors.white),
                      ),
                  ],
                ),
              ],
              const SizedBox(height: 32),
              FilledButton(
                style: FilledButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 18),
                ),
                onPressed: _iniciarCombate,
                child: const Text('¡A luchar!', style: TextStyle(fontSize: 18)),
              ),
              const SizedBox(height: 12),
              TextButton(
                onPressed: () => Navigator.of(context).pop(),
                child: const Text(
                  'Volver',
                  style: TextStyle(color: AppTheme.jade),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _timerDanio?.cancel();
    _timerAtaque?.cancel();
    _timerMuerte?.cancel();
    _timerResultado?.cancel();
    _enemigosService.cerrar();
    _controller?.removeListener(_onCombateCambio);
    _controller?.dispose();
    _musicaCtrl.dispose();
    super.dispose();
  }
}
