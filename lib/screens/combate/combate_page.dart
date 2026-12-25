import 'dart:async';

import 'package:flutter/material.dart';

import '../../utils/imagen_guardada.dart';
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
import '../../services/sonidos_service.dart';
import '../../widgets/avatar_modular.dart';
import '../../theme/app_theme.dart';
import 'resultado_page.dart';
import 'widgets/camara_ejercicio.dart';
import 'widgets/enemigo_animado.dart';
import 'widgets/espejo_batalla.dart';

/// Pantalla del combate: un solo escenario con el enemigo de pie en su bioma y,
/// delante, el espejo de batalla con la cámara que detecta el ejercicio. Cada rep válida golpea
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
  int _ultimaVersionGolpeJugador = 0;
  bool _repPerfecta = false;
  final _sonidos = SonidosService.instancia;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _sonidos.preparar();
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
              precacheImage(ImagenGuardada(url), context, onError: (_, _) {}),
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

  void _onRep(ResultadoRep resultado) {
    _repPerfecta = resultado == ResultadoRep.perfecta;
    final activo = _controller?.fase == FaseCombate.enCurso;
    if (activo && resultado == ResultadoRep.fallida) {
      _sonidos.tocar(Efecto.fallo);
    }
    _controller?.repCompletada(resultado);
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
      _sonidos.tocar(_repPerfecta ? Efecto.golpePerfecto : Efecto.golpe);
      _mostrandoDanioMonstruo = true;
      // El golpe interrumpe el ataque: si no, este se reanudaba cortado.
      _mostrandoAtaque = false;
      _timerDanio?.cancel();
      _timerDanio = Timer(_duracion(m, 'damage', 600), () {
        if (mounted) setState(() => _mostrandoDanioMonstruo = false);
      });
    }

    final ataca = controller.versionAtaqueMonstruo != _ultimaVersionAtaque;
    if (controller.versionGolpeJugador != _ultimaVersionGolpeJugador) {
      _ultimaVersionGolpeJugador = controller.versionGolpeJugador;
      // El ataque del enemigo ya trae su propio impacto.
      if (!ataca) _sonidos.tocar(Efecto.teGolpean);
    }

    if (ataca) {
      _sonidos.tocar(Efecto.enemigoAtaca);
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
      _sonidos.tocar(Efecto.enemigoCae);
      _mostrandoDanioMonstruo = false;
      _timerMuerte?.cancel();
      _timerMuerte = Timer(_duracion(_muriendo, 'death', 1100), () {
        if (!mounted) return;
        setState(() => _muriendo = null);
        if (controller.fase == FaseCombate.enCurso) {
          _sonidos.tocar(Efecto.rugido); // llega el siguiente
        }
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
      if (controller.fase == FaseCombate.derrota) {
        _sonidos.tocar(Efecto.derrota);
      }
      _timerResultado = Timer(espera, () {
        if (!mounted) return;
        if (controller.fase == FaseCombate.victoria) {
          _sonidos.tocar(Efecto.victoria);
        }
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
              enemigosDerrotados: controller.versionMuerte,
            ),
          ),
        );
      });
    }
  }

  Duration _duracion(MonstruoEnCombate? m, String accion, int porDefecto) =>
      (m != null && ReflejoJugador.esReflejo(m.base.id)
          ? switch (accion) {
              'attack' => AccionGuerrero.ataque.duracion,
              'damage' => AccionGuerrero.danio.duracion,
              _ => AccionGuerrero.muerte.duracion,
            }
          : null) ??
      _redisenados[m?.base.id]?.animaciones[accion]?.duracion ??
      Duration(milliseconds: porDefecto);

  Future<void> _iniciarCombate() async {
    _controller?.iniciar();
    _musicaCtrl.iniciar();
    _sonidos.tocar(Efecto.rugido);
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

  /// El Reflejo es el propio personaje del jugador, sombrío: con sus mismas
  /// partes, sus colores, su arma y la musculatura que ha ganado.
  Widget _avatarReflejo(MonstruoEnCombate m) {
    final (accion, version) = m.muerto
        ? (AccionGuerrero.muerte, _ultimaVersionMuerte)
        : _mostrandoDanioMonstruo
        ? (AccionGuerrero.danio, _ultimaVersionGolpe)
        : _mostrandoAtaque
        ? (AccionGuerrero.ataque, _ultimaVersionAtaque)
        : (AccionGuerrero.reposo, 0);
    return AvatarModular(
      partes: widget.usuario.avatarPartes,
      tintes: widget.usuario.avatarTintes,
      derrotados: widget.usuario.enemigosDerrotados ?? 0,
      reflejo: true,
      accion: accion,
      version: version,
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
                  child: _buildEscenario(controller),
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

  Widget _buildEscenario(CombateController controller) {
    final m = _muriendo ?? controller.monstruoActual;
    // El Reflejo es una sorpresa: no se asoma hasta que empieza la pelea.
    final oculto = m != null &&
        ReflejoJugador.esReflejo(m.base.id) &&
        controller.fase == FaseCombate.preparado;
    final redisenado = m == null ? null : _redisenados[m.base.id];
    return EscenarioCombate(
      colorProfundo: ColoresCombate.profundo(_bioma),
      fondo: _bioma == null || _bioma!.gifUrl.isEmpty
          ? const SizedBox.expand()
          : Image(
              image: ImagenGuardada(_bioma!.gifUrl),
              fit: BoxFit.cover,
              gaplessPlayback: true,
              errorBuilder: (_, _, _) => const SizedBox.expand(),
            ),
      suelo: redisenado?.suelo ?? .9,
      enemigo: m == null || oculto
          ? null
          : ReflejoJugador.esReflejo(m.base.id)
          ? _avatarReflejo(m)
          : redisenado != null
          ? _enemigoRedisenado(m, redisenado)
          : Image(
              image: ImagenGuardada(_animacionMonstruo(m)),
              fit: BoxFit.contain,
              gaplessPlayback: true,
              errorBuilder: (_, _, _) => const Icon(
                Icons.bug_report,
                color: Colors.white54,
                size: 64,
              ),
            ),
      cabecera: Row(
        children: [
          IconButton(
            tooltip: 'Pausa',
            onPressed: _pausar,
            icon: const Icon(
              Icons.pause_circle_outline,
              color: Colors.white,
              size: 30,
            ),
          ),
          Expanded(
            child: m == null
                ? const SizedBox.shrink()
                : _nombreEnemigo(controller, m),
          ),
          _chipTiempo(controller),
        ],
      ),
      vidaEnemigo: m == null
          ? const SizedBox.shrink()
          : BarraVida(
              // Con cada enemigo nuevo la barra aparece llena, sin subir sola.
              key: ValueKey(controller.encuentroActualNumero),
              fraccion: m.fraccionVida,
              colores: BarraVida.enemigo,
              texto: '${m.vida.ceil()} / ${m.vidaMax.ceil()}',
            ),
      reglas: m == null
          ? const SizedBox.shrink()
          : _chipsEventos(controller, m),
      espejo: CamaraEjercicio(
        ejercicio: _ejercicioActual,
        activo: controller.fase == FaseCombate.enCurso,
        onResultado: _onRep,
        espejado: widget.nivel.eventos.contains(EventoNivel.poseEspejada),
        mentir: controller.feedbackMentirosoActivo,
        mensaje: controller.ultimoEvento,
        junto: ContadorReps(
          reps: controller.repsTotales,
          perfectas: controller.repsPerfectas,
          ejercicio:
              CatalogoEjercicios.infoPorId(
                controller.ejercicioActualId,
              )?.nombre ??
              controller.ejercicioActualId,
          estados: _estadosJugador(controller),
        ),
      ),
      vidaJugador: BarraVida(
        fraccion: controller.fraccionVidaJugador,
        colores: BarraVida.jugador,
        texto:
            'Tú · ${controller.vidaJugador.ceil()} / ${controller.vidaMaxJugador.ceil()}',
      ),
    );
  }

  Widget _nombreEnemigo(CombateController controller, MonstruoEnCombate m) {
    const sombra = [Shadow(color: Colors.black, blurRadius: 5)];
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            if (m.inmune)
              const Padding(
                padding: EdgeInsets.only(right: 6),
                child: Icon(Icons.shield, color: Color(0xFF7FE3DD), size: 17),
              ),
            if (m.furiaActiva)
              const Padding(
                padding: EdgeInsets.only(right: 6),
                child: Icon(Icons.whatshot, color: Color(0xFFFF7A5C), size: 17),
              ),
            Flexible(
              // Los nombres largos se achican en vez de cortarse.
              child: FittedBox(
                fit: BoxFit.scaleDown,
                child: Text(
                  m.base.nombre,
                  style: const TextStyle(
                    color: Colors.white,
                    fontSize: 16,
                    fontWeight: FontWeight.bold,
                    shadows: sombra,
                  ),
                ),
              ),
            ),
          ],
        ),
        Text(
          controller.totalEncuentros > 1
              ? '${m.base.tier.etiqueta} · ${controller.encuentroActualNumero} de ${controller.totalEncuentros}'
              : m.base.tier.etiqueta,
          style: const TextStyle(
            color: ColoresCombate.oroClaro,
            fontSize: 12,
            shadows: sombra,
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
    if (controller.faseActualEtiqueta.isNotEmpty) {
      chips.insert(
        0,
        _chipEvento(
          Icons.auto_mode,
          'Fase: ${controller.faseActualEtiqueta}',
        ),
      );
    }
    if (chips.isEmpty) return const SizedBox.shrink();
    // Una sola línea: si hay muchas reglas se desliza y no le quita espacio
    // al espejo.
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      padding: const EdgeInsets.symmetric(horizontal: 14),
      child: Row(spacing: 8, children: chips),
    );
  }

  Widget _chipEvento(IconData icono, String etiqueta) =>
      Ficha(etiqueta, icono: icono);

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
  List<Widget> _estadosJugador(CombateController controller) {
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
            : _chipVivo(Icons.self_improvement, 'DESCANSO', const Color(0xFF7FE3DD)),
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
    return chips;
  }

  Widget _chipVivo(IconData icono, String texto, Color color) =>
      Ficha(texto, icono: icono, color: color, tamano: 12);

  Widget _chipTiempo(CombateController controller) {
    final restantes = controller.segundosRestantes;
    final segundos = restantes ?? controller.segundosTranscurridos;
    return Ficha(
      '${(segundos ~/ 60).toString().padLeft(2, '0')}:${(segundos % 60).toString().padLeft(2, '0')}',
      icono: restantes != null ? Icons.timer : Icons.schedule,
      tamano: 13.5,
      destacada: restantes != null && restantes <= 15,
    );
  }

  Widget _buildOverlayInicio(CombateController controller) {
    final info = CatalogoEjercicios.infoPorId(controller.ejercicioActualId);
    return Container(
      color: Colors.black.withValues(alpha: 0.8),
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
                style: const TextStyle(color: Colors.white70),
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
                        backgroundColor: ColoresCombate.velo,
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
                  style: TextStyle(color: Colors.white70),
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
    _controller?.removeListener(_onCombateCambio);
    _controller?.dispose();
    _musicaCtrl.dispose();
    super.dispose();
  }
}
