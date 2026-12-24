import 'dart:async';
import 'dart:math';

import 'package:flutter/foundation.dart';

import '../../models/encuentro_monstruo.dart';
import '../../models/enums.dart';
import '../../models/monstruo.dart';
import '../../models/nivel.dart';
import '../ejercicios/ejercicio.dart';
import 'calculadora_danio.dart';

enum FaseCombate { preparado, enCurso, pausado, victoria, derrota }

/// Stats efectivos (base × multiplicadores del encuentro) y vida en vivo
/// de un monstruo durante el combate.
class MonstruoEnCombate {
  final Monstruo base;

  /// Eventos activos del monstruo. MUTABLE: el motor de fases lo reemplaza al
  /// cambiar de fase (en encuentros sin fases nunca cambia).
  List<EventoMonstruo> eventos;

  /// Intensidad configurable de los eventos de este encuentro
  /// (clave = `EventoMonstruo.name`). Ver [intensidad].
  Map<String, double> config;

  /// Fases del encuentro (vacío = sin fases) y su disparador ('vida'/'ciclo').
  final List<FaseEncuentro> fases;
  final String fasesDisparador;

  /// Índice de la fase activa (-1 = aún sin evaluar) y reloj del disparador 'ciclo'.
  int faseActual = -1;
  double relojFase = 0;

  /// Mutable: el evento `tusFantasmas` la ajusta al inicio según el historial.
  double vidaMax;
  final double ataque;
  final double velocidadAtaque;
  final double defensa;
  final double esquive;
  final double regeneracion;

  /// true si nació del evento [EventoMonstruo.multiplicacion]
  /// (las copias no se vuelven a multiplicar).
  final bool esCopia;

  double vida;
  int golpesEscudoRestantes;
  bool furiaActiva = false;
  bool inmune = false;

  /// Coraza alterna: id del ejercicio actualmente inmune ('push_up'/'sentadilla').
  String? ejercicioBlindado;

  /// Fénix: true cuando ya gastó su única resurrección.
  bool haRevivido = false;

  /// Enjambre: cuántas crías ha escindido ya (acotado para no inundar la cola).
  int criasGeneradas = 0;

  MonstruoEnCombate._({
    required this.base,
    required this.eventos,
    required this.config,
    required this.vidaMax,
    required this.ataque,
    required this.velocidadAtaque,
    required this.defensa,
    required this.esquive,
    required this.regeneracion,
    required this.golpesEscudoRestantes,
    required this.esCopia,
    this.fases = const [],
    this.fasesDisparador = '',
  }) : vida = vidaMax;

  /// Intensidad de un evento de este encuentro, o [porDefecto] si no se configuró.
  double intensidad(EventoMonstruo evento, double porDefecto) =>
      config[evento.name] ?? porDefecto;

  factory MonstruoEnCombate.desdeEncuentro(
    Monstruo base,
    EncuentroMonstruo encuentro,
  ) {
    return MonstruoEnCombate._(
      base: base,
      eventos: encuentro.eventos,
      config: encuentro.eventosConfig,
      vidaMax: max(1.0, base.vida * encuentro.multVida),
      ataque: base.ataque * encuentro.multAtaque,
      velocidadAtaque: base.velocidadAtaque * encuentro.multVelocidadAtaque,
      defensa: base.defensa * encuentro.multDefensa,
      esquive: (base.esquive + encuentro.bonusEsquive).clamp(0.0, 0.95),
      regeneracion: base.regeneracion + encuentro.bonusRegeneracion,
      golpesEscudoRestantes: encuentro.eventos.contains(EventoMonstruo.escudo)
          ? CombateController.golpesDeEscudo
          : 0,
      esCopia: false,
      fases: encuentro.fases,
      fasesDisparador: encuentro.fasesDisparador,
    );
  }

  /// Copia debilitada (50% de stats) que aparece al morir un monstruo
  /// con el evento [EventoMonstruo.multiplicacion].
  factory MonstruoEnCombate.copiaDebilitada(MonstruoEnCombate origen) {
    return MonstruoEnCombate._(
      base: origen.base,
      // Las copias no se vuelven a multiplicar ni a revivir (corta cadenas infinitas).
      eventos: origen.eventos
          .where((e) =>
              e != EventoMonstruo.multiplicacion && e != EventoMonstruo.fenix)
          .toList(),
      config: origen.config,
      vidaMax: max(1.0, origen.vidaMax * 0.5),
      ataque: origen.ataque * 0.5,
      velocidadAtaque: origen.velocidadAtaque,
      defensa: origen.defensa * 0.5,
      esquive: origen.esquive,
      regeneracion: origen.regeneracion * 0.5,
      golpesEscudoRestantes: 0,
      esCopia: true,
    );
  }

  double get fraccionVida =>
      vidaMax <= 0 ? 0 : (vida / vidaMax).clamp(0.0, 1.0);

  bool get muerto => vida <= 0;

  double get ataqueEfectivo => furiaActiva ? ataque * 1.5 : ataque;

  double get velocidadEfectiva {
    var v = furiaActiva ? velocidadAtaque * 1.5 : velocidadAtaque;
    if (eventos.contains(EventoMonstruo.enrageProgresivo)) {
      v *= 1 + (1 - fraccionVida); // hasta el doble con la vida al mínimo
    }
    return v;
  }
}

/// Motor del combate: estado puro sin UI ni cámara.
///
/// La cámara (o un test) le notifica repeticiones con [repCompletada];
/// el controller lleva el tick del monstruo (ataques, regeneración,
/// inmunidad, cronómetro) y expone el estado vía [ChangeNotifier].
class CombateController extends ChangeNotifier {
  // ---- Constantes de balance (ajustar con playtesting) ----
  static const int golpesDeEscudo = 3;
  static const double segundosInactivoParaRegenerar = 3;
  static const double regeneracionPorEventoFraccion = 0.03; // de vidaMax por s
  static const double cicloVulnerableSeg = 6;
  static const double cicloInmuneSeg = 2;
  static const double fraccionContraataque = 0.2;
  // Curación sagrada: cada [curacionIntervaloSeg] hay una tirada con
  // [curacionProbabilidad] de sanar [curacionFraccion] de la vida máxima.
  static const double curacionIntervaloSeg = 5;
  static const double curacionProbabilidad = 0.35;
  static const double curacionFraccion = 0.08;
  static const int segundosPorEncuentroConCronometro = 60;
  // Ventisca: reps más rápidas que [ventiscaTempoMinSeg] hacen daño reducido.
  static const double ventiscaTempoMinSeg = 2.5;
  static const double ventiscaDanioDefault = 0.4;
  // Velocidad de la luz: reps más lentas que [velocidadLuzTempoMaxSeg] hacen daño reducido.
  static const double velocidadLuzTempoMaxSeg = 2.5;
  static const double velocidadLuzDanioDefault = 0.4;
  // Un poco quebrantable: inmune [quebrantableInmuneSeg], luego una ventana
  // vulnerable (intensidad configurable, default [quebrantableVulnerableDefault]).
  static const double quebrantableInmuneSeg = 8;
  static const double quebrantableVulnerableDefault = 2;
  // ---- Fase 2: tempo (familia mutuamente excluyente con ventisca/velocidadLuz) ----
  static const double metronomoVentanaMinSeg = 1.8;
  static const double metronomoVentanaMaxSeg = 2.6;
  static const double metronomoBonusDefault = 1.3;
  static const double metronomoPenalizacion = 0.5;
  static const double crescendoTempoInicialSeg = 3.0;
  static const double crescendoTempoFinalDefault = 1.0;
  static const double crescendoToleranciaSeg = 0.4;
  static const double crescendoPenalizacion = 0.5;
  static const double intervalosEsprintDefault = 20;
  static const double intervalosDescansoSeg = 10;
  static const double intervalosPenalizacionDescanso = 0.5;
  // ---- Fase 2: riesgo / recompensa ----
  static const double sobrecargaIncrementoPorRep = 0.2;
  static const double sobrecargaTopeDefault = 3.0;
  static const double sobrecargaSegReset = 2.5;
  static const double berserkerBonusDefault = 1.0;
  static const int cargaExplosivaTopeDefault = 6;
  static const double cargaExplosivaPausaSeg = 2.0;
  static const double calentamientoRepsParaMaxDefault = 15;
  static const double calentamientoMin = 0.5;
  static const double calentamientoMax = 1.5;
  // ---- Fase 2: comportamientos de enemigo ----
  static const double ecoMalditoProbDefault = 0.4;
  static const double ecoMalditoRetrasoSeg = 1.5;
  static const double ecoMalditoFraccion = 0.25;
  static const double vampiroFraccionDefault = 1.0;
  static const double espinasProbDefault = 0.2;
  static const double espinasFraccion = 0.1;
  static const double corazaAlternaSegDefault = 6;
  static const double fenixFraccionDefault = 0.3;
  static const double enjambreUmbralDefault = 0.15;
  static const int enjambreMaxCrias = 3;
  // ---- Fase 2: ambiente / temática ----
  static const double nieblaToxicaDefault = 0.01;
  static const double apagonVisibleSeg = 3.0;
  static const double apagonDuracionDefault = 1.5;
  static const double terremotoFrecuenciaHz = 8.0;
  static const double terremotoAmplitudDefault = 1.0;
  static const double flaquezaIntervaloSeg = 25;
  static const double flaquezaVisibleSeg = 5;
  static const double flaquezaBonusDefault = 0.2;
  // ---- Fase 3: calidad de repetición ----
  static const double comboPerfectoIncremento = 0.15; // +15% por eslabón
  static const double comboPerfectoTopeDefault = 1.0;  // +100% máximo
  static const double segundoAlientoUmbral = 0.25;     // vida < 25%
  static const double segundoAlientoCuracionDefault = 0.05; // 5% vidaMax por rep perfecta
  static const double lasDesgraciasCuracionDefault = 0.04;  // 4% vidaMax del enemigo por fallo
  static const double tusFantasmasFactor = 1.0; // vida extra = promedio reps × danioPorRep × factor
  // ---- Tier 1: telegrafiados (reacción corporal a un aviso del enemigo) ----
  // Ataque telegrafiado (EventoMonstruo): el enemigo avisa un golpe; completa una
  // rep dentro de la ventana para esquivarlo, o recibes [danio] de tu vida máx.
  static const double telegrafiadoIntervaloSeg = 11;
  static const double telegrafiadoVentanaSeg = 2.5;
  static const double telegrafiadoDanioDefault = 0.22;
  // Pausa obligada (EventoNivel): ráfagas en las que MOVERSE (completar una rep)
  // te castiga con [danio] de tu vida máx.; quedarte quieto es seguro.
  static const double pausaObligadaIntervaloSeg = 9;
  static const double pausaObligadaVentanaSeg = 2.5;
  static const double pausaObligadaDanioDefault = 0.16;
  // ---- Lote histórico (jun 2026) ----
  // Adaptación: el enemigo predice tu ritmo. Repetir una cadencia parecida sube
  // su resistencia (reduce tu daño hasta [adaptacionMaxDefault]); variar el
  // intervalo en más de [adaptacionToleranciaSeg] la reinicia.
  static const double adaptacionPaso = 0.12;
  static const double adaptacionMaxDefault = 0.5;
  static const double adaptacionToleranciaSeg = 0.6;
  // Refuerzos: cada [refuerzosIntervaloSeg] invoca una copia débil (hasta tope).
  static const double refuerzosIntervaloSeg = 14;
  static const double refuerzosMaxDefault = 2;
  // Economía: acumula energía ([economiaRateDefault]/s); al llenarse compra un buff.
  static const double economiaRateDefault = 0.1;
  static const Duration _tick = Duration(milliseconds: 200);

  final Nivel nivel;
  final CalculadoraDanio _calculadora;

  /// Promedio histórico de reps del jugador (para el evento `tusFantasmas`).
  final int repsPromedioHistorico;

  // ---- Jugador ----
  final double vidaMaxJugador;
  final double danioPorRep;
  double vidaJugador;

  // ---- Encuentros ----
  final List<MonstruoEnCombate> _cola;
  int _indiceEncuentro = 0;

  // ---- Ejercicios ----
  final List<String> _ejercicios;
  int _indiceEjercicio = 0;
  bool _cambioAMitadHecho = false;

  // ---- Estado general ----
  FaseCombate fase = FaseCombate.preparado;
  int repsTotales = 0;     // reps válidas (normal + perfecta) = aciertos
  int repsPerfectas = 0;   // subconjunto perfecto
  int repsFallidas = 0;    // intentos incompletos (desaciertos)
  int _comboPerfecto = 0;  // eslabones de combo perfecto consecutivos
  double _tiempoSeg = 0;
  final int? limiteTiempoSeg;

  /// Mensaje corto de lo último que pasó, para el HUD
  /// ("¡Esquivado!", "¡Crítico del monstruo!", etc.). Vacío si nada especial.
  String ultimoEvento = '';

  /// Contadores que la UI usa para disparar animaciones de daño:
  /// cada golpe que conecta los incrementa.
  int versionGolpeMonstruo = 0;
  int versionGolpeJugador = 0;

  /// Se incrementa cada vez que el monstruo lanza un ataque (animación attack).
  int versionAtaqueMonstruo = 0;

  /// Último monstruo derrotado y su contador, para mostrar su muerte: cuando la
  /// UI se entera, [monstruoActual] ya es el siguiente (o null).
  MonstruoEnCombate? ultimoDerrotado;
  int versionMuerte = 0;

  /// Eventos de nivel ACTIVOS ahora mismo. Igual a `nivel.eventos` salvo que el
  /// motor de fases añada eventos de la fase vigente. Las comprobaciones de
  /// runtime usan este conjunto, no `nivel.eventos` directamente.
  Set<EventoNivel> _eventosNivelActivos = <EventoNivel>{};

  /// Etiqueta de la fase activa del monstruo actual (vacío = sin fases), para el HUD.
  String faseActualEtiqueta = '';

  Timer? _timer;
  double _acumuladorAtaque = 0;
  double _segundosSinRep = 0;
  double _relojInmunidad = 0;
  double _relojCuracion = 0;

  // ---- Estado Fase 2 ----
  double _comboSobrecarga = 1.0;       // sobrecarga: combo x1..xTope
  int _cargaAcumulada = 0;             // carga explosiva: reps cargadas
  double _danioEnCarga = 0;            // carga explosiva: daño acumulado total
  final List<double> _danioPorRepEnCarga = []; // daño de cada rep cargada
  bool _esPrimeraRepEncuentro = true;  // exime del castigo de tempo la 1ª rep del encuentro
  double _relojCoraza = 0;             // coraza alterna
  double _relojFaseIntervalos = 0;     // intervalos (HIIT)
  bool _enEsprint = true;              // intervalos: fase actual
  double _relojFlaqueza = 0;           // flaqueza: tentación rítmica
  double _danioNieblaAcumulado = 0;    // niebla: goteo para HUD legible
  final List<_EcoPendiente> _ecosPendientes = []; // eco maldito diferido

  // ---- Estado lote histórico ----
  double _resistenciaAdaptacion = 0;   // adaptación: reducción de daño actual (0–max)
  double? _intervaloMedioAdaptacion;   // EMA del intervalo entre reps
  double _relojRefuerzos = 0;          // refuerzos: hacia la próxima invocación
  int _refuerzosGenerados = 0;         // refuerzos: cuántos lleva invocados
  double _energiaEnemigo = 0;          // economía: medidor 0–1, al llenar compra buff

  // ---- Estado Tier 1: telegrafiado (ataque a esquivar / pausa obligada) ----
  double _relojTelegrafiado = 0;       // tiempo hacia el próximo aviso
  bool _telegrafiadoActivo = false;    // ventana de aviso abierta
  double _telegrafiadoRestante = 0;    // segundos que quedan de la ventana
  bool _telegrafiadoEsquivado = false; // (esquivar) ¿completó una rep en la ventana?
  _TipoTelegrafiado _telegrafiadoTipo = _TipoTelegrafiado.esquivar;

  /// Flaqueza: true mientras el jugador NO se haya rendido (premio de aguante).
  bool bonusFlaquezaVigente = true;

  /// Intensidad de un evento de nivel, o [porDefecto] si no se configuró.
  double _intensidadNivel(EventoNivel evento, double porDefecto) =>
      nivel.eventosConfig[evento.name] ?? porDefecto;

  /// Motivo del último ajuste de tempo, para anteponer al feedback de daño.
  String _motivoTempo = '';

  /// Multiplicador de daño según el ritmo de las reps. La familia tempo
  /// (metrónomo, crescendo, intervalos, ventisca, velocidad de la luz) es
  /// mutuamente excluyente; se evalúa por prioridad y solo una rama responde.
  /// La rep siempre cuenta; solo el daño se modula (nunca se roba la flexión).
  double _multiplicadorTempo(double intervalo) {
    if (_eventosNivelActivos.contains(EventoNivel.metronomo)) {
      final bonus = _intensidadNivel(EventoNivel.metronomo, metronomoBonusDefault);
      if (intervalo >= metronomoVentanaMinSeg && intervalo <= metronomoVentanaMaxSeg) {
        _motivoTempo = '🎯 ¡En ritmo!';
        return bonus;
      }
      _motivoTempo =
          intervalo < metronomoVentanaMinSeg ? '🎯 ¡Muy rápido!' : '🎯 ¡Muy lento!';
      return metronomoPenalizacion;
    }
    if (_eventosNivelActivos.contains(EventoNivel.crescendo)) {
      final objetivo = _tempoObjetivoCrescendo();
      if (intervalo <= objetivo + crescendoToleranciaSeg) {
        _motivoTempo = '🎵 Ritmo ${objetivo.toStringAsFixed(1)}s';
        return 1.0;
      }
      _motivoTempo = '🐌 ¡Acelera!';
      return crescendoPenalizacion;
    }
    if (_eventosNivelActivos.contains(EventoNivel.intervalos)) {
      if (_enEsprint) {
        _motivoTempo = '';
        return 1.0;
      }
      _motivoTempo = '😮‍💨 Descanso';
      return intervalosPenalizacionDescanso;
    }
    if (_eventosNivelActivos.contains(EventoNivel.ventisca) &&
        intervalo < ventiscaTempoMinSeg) {
      _motivoTempo = '🥶 ¡Muy rápido!';
      return _intensidadNivel(EventoNivel.ventisca, ventiscaDanioDefault);
    }
    if (_eventosNivelActivos.contains(EventoNivel.velocidadLuz) &&
        intervalo > velocidadLuzTempoMaxSeg) {
      _motivoTempo = '⚡ ¡Muy lento!';
      return _intensidadNivel(EventoNivel.velocidadLuz, velocidadLuzDanioDefault);
    }
    _motivoTempo = '';
    return 1.0;
  }

  /// Crescendo: tempo objetivo que se acelera de 3.0 s a [crescendo config]
  /// a medida que baja la vida del monstruo (progreso 0→1).
  double _tempoObjetivoCrescendo() {
    final m = monstruoActual;
    final progreso = m == null ? 0.0 : (1.0 - m.fraccionVida).clamp(0.0, 1.0);
    final tempoFinal = _intensidadNivel(EventoNivel.crescendo, crescendoTempoFinalDefault)
        .clamp(0.5, crescendoTempoInicialSeg);
    return crescendoTempoInicialSeg + (tempoFinal - crescendoTempoInicialSeg) * progreso;
  }

  double _lerp(double a, double b, double t) => a + (b - a) * t;

  // ---- Getters Fase 2 (para el HUD) ----
  int get ecosPendientes => _ecosPendientes.length;
  double get comboSobrecarga => _comboSobrecarga;
  int get comboPerfecto => _comboPerfecto;
  int get cargaActual => _cargaAcumulada;
  int get cargaTope => max(
      1,
      _intensidadNivel(EventoNivel.cargaExplosiva, cargaExplosivaTopeDefault.toDouble())
          .round());
  String? get ejercicioBlindadoActual => monstruoActual?.ejercicioBlindado;
  bool get enFaseEsprint => _enEsprint;
  double get tempoObjetivoActual =>
      _eventosNivelActivos.contains(EventoNivel.crescendo) ? _tempoObjetivoCrescendo() : 0;

  /// Flaqueza: ¿mostrar ahora el botón "Rendirse"? (aparece rítmicamente).
  bool get mostrarBotonRendirse {
    if (fase != FaseCombate.enCurso) return false;
    if (!_eventosNivelActivos.contains(EventoNivel.flaqueza)) return false;
    if (!bonusFlaquezaVigente) return false;
    final ciclo = flaquezaIntervaloSeg + flaquezaVisibleSeg;
    return (_relojFlaqueza % ciclo) >= flaquezaIntervaloSeg;
  }

  /// Bonus de recompensa por no rendirse (lo consume ResultadoPage en victoria).
  double get flaquezaBonusFraccion =>
      bonusFlaquezaVigente && _eventosNivelActivos.contains(EventoNivel.flaqueza)
          ? _intensidadNivel(EventoNivel.flaqueza, flaquezaBonusDefault)
          : 0.0;

  /// Apagón: true durante el tramo a oscuras del ciclo rítmico.
  bool get pantallaApagada {
    if (fase != FaseCombate.enCurso) return false;
    if (!_eventosNivelActivos.contains(EventoNivel.apagon)) return false;
    final negro = _intensidadNivel(EventoNivel.apagon, apagonDuracionDefault);
    final ciclo = apagonVisibleSeg + negro;
    return (_tiempoSeg % ciclo) >= apagonVisibleSeg;
  }

  /// Eventos de nivel ACTIVOS ahora mismo (base + los de la fase vigente). El HUD
  /// debe leer esto, no `nivel.eventos`, para reflejar lo que activan las fases.
  Set<EventoNivel> get eventosNivelActivos => _eventosNivelActivos;

  /// Oscuridad activa (incluida la que pueda activar una fase), para el velo del HUD.
  bool get oscuridadActiva =>
      fase == FaseCombate.enCurso &&
      _eventosNivelActivos.contains(EventoNivel.oscuridad);

  /// Telegrafiado: ¿hay una ventana de aviso abierta ahora mismo?
  bool get telegrafiadoActivo =>
      fase == FaseCombate.enCurso && _telegrafiadoActivo;

  /// Segundos (redondeados hacia arriba) que quedan de la ventana telegrafiada.
  int get telegrafiadoRestanteSeg => _telegrafiadoRestante.ceil();

  /// true si la ventana actual es de ESQUIVAR (completa una rep), false si es de
  /// QUEDARSE QUIETO (no te muevas).
  bool get telegrafiadoEsEsquivar =>
      _telegrafiadoTipo == _TipoTelegrafiado.esquivar;

  /// Tormenta: efecto visual de distracción activo (lo dibuja el HUD).
  bool get tormentaActiva =>
      fase == FaseCombate.enCurso && _eventosNivelActivos.contains(EventoNivel.tormenta);

  /// Tormenta: destello breve de relámpago (ráfaga corta cada pocos segundos).
  bool get tormentaDestello => tormentaActiva && (_tiempoSeg % 3.5) < 0.16;

  /// Reflejo engañoso: la barra de progreso de la cámara debe mentir ahora.
  /// Miente por tramos (no siempre) para sembrar duda sin volverla inútil.
  bool get feedbackMentirosoActivo =>
      fase == FaseCombate.enCurso &&
      _eventosNivelActivos.contains(EventoNivel.feedbackMentiroso) &&
      (_tiempoSeg % 8.0) >= 3.0;

  /// Terremoto: desplazamiento (dx, dy) en px para sacudir el preview.
  (double, double) get sacudida {
    if (fase != FaseCombate.enCurso) return (0.0, 0.0);
    if (!_eventosNivelActivos.contains(EventoNivel.terremoto)) return (0.0, 0.0);
    final amp = _intensidadNivel(EventoNivel.terremoto, terremotoAmplitudDefault);
    final w = 2 * pi * terremotoFrecuenciaHz;
    return (sin(_tiempoSeg * w) * amp, cos(_tiempoSeg * w * 1.3) * amp);
  }

  /// Acción del botón de flaqueza: rendirse pierde el bonus y abandona.
  void rendirse() {
    if (fase != FaseCombate.enCurso && fase != FaseCombate.pausado) return;
    bonusFlaquezaVigente = false;
    ultimoEvento = '🏳️ Te has rendido';
    _terminar(FaseCombate.derrota);
    notifyListeners();
  }

  CombateController({
    required this.nivel,
    required Map<String, Monstruo> monstruosPorId,
    required int vidaBaseJugador,
    required int danioBaseJugador,
    this.repsPromedioHistorico = 0,
    CalculadoraDanio? calculadora,
  })  : _calculadora = calculadora ?? CalculadoraDanio(),
        vidaMaxJugador = max(1.0, vidaBaseJugador * nivel.multVidaJugador),
        vidaJugador = max(1.0, vidaBaseJugador * nivel.multVidaJugador),
        danioPorRep = max(1.0, danioBaseJugador * nivel.multDanioJugador),
        _ejercicios = nivel.ejerciciosCodigo.isEmpty
            ? const ['push_up']
            : nivel.ejerciciosCodigo,
        _cola = [
          for (final encuentro in nivel.encuentros)
            if (monstruosPorId[encuentro.monstruoId] != null)
              MonstruoEnCombate.desdeEncuentro(
                monstruosPorId[encuentro.monstruoId]!,
                encuentro,
              ),
        ],
        limiteTiempoSeg = nivel.eventos.contains(EventoNivel.cronometro)
            ? segundosPorEncuentroConCronometro *
                max(1, nivel.encuentros.length)
            : null {
    _eventosNivelActivos = nivel.eventos.toSet();
    assert(_cola.isNotEmpty, 'El nivel no tiene encuentros válidos');
    // Tus fantasmas: el enemigo gana vida proporcional a tu promedio histórico
    // de reps (tu "yo del pasado" es tan duro como tu mejor rendimiento).
    if (repsPromedioHistorico > 0) {
      for (final mc in _cola) {
        if (mc.eventos.contains(EventoMonstruo.tusFantasmas)) {
          mc.vidaMax += repsPromedioHistorico * danioPorRep * tusFantasmasFactor;
          mc.vida = mc.vidaMax;
        }
      }
    }
  }

  // ---- Getters para la UI ----

  MonstruoEnCombate? get monstruoActual =>
      _indiceEncuentro < _cola.length ? _cola[_indiceEncuentro] : null;

  /// Encuentro en curso (1-based) y total, para el HUD ("2 / 3").
  int get encuentroActualNumero => min(_indiceEncuentro + 1, _cola.length);
  int get totalEncuentros => _cola.length;

  String get ejercicioActualId =>
      _ejercicios[_indiceEjercicio % _ejercicios.length];

  int get segundosTranscurridos => _tiempoSeg.round();

  int? get segundosRestantes => limiteTiempoSeg == null
      ? null
      : max(0, limiteTiempoSeg! - _tiempoSeg.round());

  double get fraccionVidaJugador =>
      (vidaJugador / vidaMaxJugador).clamp(0.0, 1.0);

  // ---- Ciclo de vida ----

  void iniciar() {
    if (fase != FaseCombate.preparado) return;
    fase = FaseCombate.enCurso;
    _timer = Timer.periodic(_tick, (_) => _onTick());
    notifyListeners();
  }

  void pausar() {
    if (fase != FaseCombate.enCurso) return;
    fase = FaseCombate.pausado;
    _timer?.cancel();
    notifyListeners();
  }

  void reanudar() {
    if (fase != FaseCombate.pausado) return;
    fase = FaseCombate.enCurso;
    _timer = Timer.periodic(_tick, (_) => _onTick());
    notifyListeners();
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  // ---- Entrada del jugador ----

  /// Llamado por la cámara con la calidad de la repetición detectada.
  void repCompletada(ResultadoRep resultado) {
    if (fase != FaseCombate.enCurso) return;
    final m = monstruoActual;
    if (m == null || resultado == ResultadoRep.ninguno) return;

    // Intervalo desde la última rep (válida o no) para los eventos de tempo.
    final intervalo = _segundosSinRep;

    // Rep fallida: movimiento incompleto. NO cuenta ni golpea, y NO reinicia el
    // reloj de inactividad (un fallo no debe mantener vivo el combo de sobrecarga
    // ni bloquear la carga explosiva). Solo se registra, dispara "las desgracias
    // de uno" (cura al enemigo) y rompe el combo perfecto.
    if (resultado == ResultadoRep.fallida) {
      repsFallidas++;
      _comboPerfecto = 0;
      if (m.eventos.contains(EventoMonstruo.lasDesgracias)) {
        final cura = m.vidaMax *
            m.intensidad(EventoMonstruo.lasDesgracias, lasDesgraciasCuracionDefault);
        m.vida = min(m.vidaMax, m.vida + cura);
        ultimoEvento = '😈 ¡Fallaste! ${m.base.nombre} se cura ${cura.ceil()}';
      } else {
        ultimoEvento = '✗ Repetición incompleta';
      }
      notifyListeners();
      return;
    }

    // Pausa obligada: si te mueves (completas una rep) durante la ventana de
    // peligro, recibes daño y la rep NO golpea al enemigo. Quedarse quieto es la
    // jugada correcta. La rep igual cuenta como ejercicio realizado.
    if (_telegrafiadoActivo && _telegrafiadoTipo == _TipoTelegrafiado.quieto) {
      _segundosSinRep = 0;
      repsTotales++;
      if (resultado == ResultadoRep.perfecta) repsPerfectas++;
      _comboPerfecto = 0;
      _esPrimeraRepEncuentro = false; // no eximir del tempo a la siguiente rep
      final frac = _intensidadNivel(EventoNivel.pausaObligada, pausaObligadaDanioDefault);
      final dmg = max(1, (vidaMaxJugador * frac).round());
      vidaJugador -= dmg;
      versionGolpeJugador++;
      ultimoEvento = '🌋 ¡Te moviste! -$dmg';
      if (vidaJugador <= 0) _terminar(FaseCombate.derrota);
      notifyListeners();
      return;
    }

    // Ataque telegrafiado: completar una rep dentro de la ventana esquiva el golpe.
    if (_telegrafiadoActivo && _telegrafiadoTipo == _TipoTelegrafiado.esquivar) {
      _telegrafiadoEsquivado = true;
    }

    // Rep válida (normal o perfecta): ahora sí se reinicia el reloj de inactividad.
    _segundosSinRep = 0;
    final esPerfecta = resultado == ResultadoRep.perfecta;
    final esPrimeraRep = repsTotales == 0;
    repsTotales++;
    if (esPerfecta) repsPerfectas++;

    // Combo perfecto: solo las perfectas encadenan; una normal rompe la cadena.
    _comboPerfecto = esPerfecta ? _comboPerfecto + 1 : 0;

    // Sobrecarga: el combo sube con cada rep en ritmo (desde la 2ª).
    if (_eventosNivelActivos.contains(EventoNivel.sobrecarga) && !esPrimeraRep) {
      final tope = _intensidadNivel(EventoNivel.sobrecarga, sobrecargaTopeDefault);
      _comboSobrecarga =
          (_comboSobrecarga + sobrecargaIncrementoPorRep).clamp(1.0, tope);
    }

    // Composición canónica de multiplicadores de daño de la rep:
    // tempo × sobrecarga × berserker × calentamiento × comboPerfecto. La 1ª rep
    // de cada encuentro se exime del tempo (la pausa de transición no penaliza).
    final multTempo = (esPrimeraRep || _esPrimeraRepEncuentro)
        ? 1.0
        : _multiplicadorTempo(intervalo);
    _esPrimeraRepEncuentro = false;
    final multSobrecarga =
        _eventosNivelActivos.contains(EventoNivel.sobrecarga) ? _comboSobrecarga : 1.0;
    double multBerserker = 1.0;
    if (_eventosNivelActivos.contains(EventoNivel.berserker)) {
      final bonus = _intensidadNivel(EventoNivel.berserker, berserkerBonusDefault);
      multBerserker = 1 + (1 - fraccionVidaJugador) * bonus;
    }
    double multCalentamiento = 1.0;
    if (_eventosNivelActivos.contains(EventoNivel.calentamiento)) {
      final repsParaMax =
          _intensidadNivel(EventoNivel.calentamiento, calentamientoRepsParaMaxDefault);
      final t = repsParaMax <= 0 ? 1.0 : min(1.0, repsTotales / repsParaMax);
      multCalentamiento = _lerp(calentamientoMin, calentamientoMax, t);
    }
    double multComboPerfecto = 1.0;
    if (_eventosNivelActivos.contains(EventoNivel.comboPerfecto) && _comboPerfecto > 0) {
      final tope = _intensidadNivel(EventoNivel.comboPerfecto, comboPerfectoTopeDefault);
      multComboPerfecto = 1 + min(tope, _comboPerfecto * comboPerfectoIncremento);
    }
    // Adaptación: el enemigo predice tu ritmo. Repetir una cadencia parecida
    // sube su resistencia (reduce tu daño); variar el intervalo la reinicia.
    double multAdaptacion = 1.0;
    if (m.eventos.contains(EventoMonstruo.adaptacion)) {
      final prev = _intervaloMedioAdaptacion;
      if (prev != null && !esPrimeraRep) {
        final maxR = m.intensidad(EventoMonstruo.adaptacion, adaptacionMaxDefault);
        if ((intervalo - prev).abs() <= adaptacionToleranciaSeg) {
          _resistenciaAdaptacion =
              (_resistenciaAdaptacion + adaptacionPaso).clamp(0.0, maxR);
        } else {
          _resistenciaAdaptacion = 0.0;
        }
      }
      _intervaloMedioAdaptacion =
          prev == null ? intervalo : 0.5 * intervalo + 0.5 * prev;
      multAdaptacion = 1 - _resistenciaAdaptacion;
    }

    final danioRep = danioPorRep *
        multTempo *
        multSobrecarga *
        multBerserker *
        multCalentamiento *
        multComboPerfecto *
        multAdaptacion;

    // Segundo aliento: con poca vida, una rep perfecta también te cura.
    if (esPerfecta &&
        _eventosNivelActivos.contains(EventoNivel.segundoAliento) &&
        fraccionVidaJugador < segundoAlientoUmbral) {
      final cura = vidaMaxJugador *
          _intensidadNivel(EventoNivel.segundoAliento, segundoAlientoCuracionDefault);
      vidaJugador = min(vidaMaxJugador, vidaJugador + cura);
      ultimoEvento = '💚 ¡Segundo aliento! +${cura.ceil()}';
    }

    // Coraza alterna: si el ejercicio activo está blindado, el golpe es inmune.
    final bloqueadaPorCoraza = m.eventos.contains(EventoMonstruo.corazaAlterna) &&
        _ejercicios.length > 1 &&
        ejercicioActualId == m.ejercicioBlindado;

    // Carga explosiva: la rep no daña al instante; acumula y se libera al pausar.
    if (_eventosNivelActivos.contains(EventoNivel.cargaExplosiva)) {
      if (bloqueadaPorCoraza) {
        // La rep cuenta (repsTotales ya subió) pero el ejercicio blindado no carga.
        ultimoEvento = '🛡️ ¡Coraza! Cambia de ejercicio';
      } else {
        final tope = cargaTope;
        if (_cargaAcumulada < tope) {
          _cargaAcumulada++;
          _danioEnCarga += danioRep;
          _danioPorRepEnCarga.add(danioRep);
        }
        ultimoEvento = '🔋 Carga $_cargaAcumulada/$tope';
      }
      notifyListeners();
      return;
    }

    _resolverGolpe(m, danioRep, bloqueadaPorCoraza: bloqueadaPorCoraza);
    notifyListeners();
  }

  /// Resuelve un golpe del jugador sobre [m] con [danioJugador] ya compuesto.
  /// Aplica inmunidad/esquive/escudo, el daño y los eventos post-golpe
  /// (contraataque, eco maldito, espinas, enjambre, furia, cambio de ejercicio
  /// y muerte). Compartido por repCompletada y la carga explosiva.
  /// Devuelve true si el golpe conectó (aplicó daño). false si fue anulado por
  /// inmunidad/coraza, esquive o escudo (la carga explosiva lo usa para no
  /// malgastar la carga acumulada).
  bool _resolverGolpe(
    MonstruoEnCombate m,
    double danioJugador, {
    bool bloqueadaPorCoraza = false,
    String etiqueta = '',
  }) {
    final golpe = _calculadora.golpeJugador(
      danioJugador: danioJugador,
      defensa: m.defensa,
      probEsquive: m.esquive,
      monstruoInmune: m.inmune || bloqueadaPorCoraza,
      escudoActivo: m.golpesEscudoRestantes > 0,
    );

    if (golpe.inmune) {
      ultimoEvento =
          bloqueadaPorCoraza ? '🛡️ ¡Coraza! Cambia de ejercicio' : '¡Inmune!';
      return false;
    }
    if (golpe.esquivado) {
      ultimoEvento = '¡Esquivado!';
      return false;
    }
    if (golpe.bloqueadoPorEscudo) {
      m.golpesEscudoRestantes--;
      ultimoEvento = '¡Escudo! (${m.golpesEscudoRestantes} restantes)';
      return false;
    }

    m.vida -= golpe.danio;
    versionGolpeMonstruo++;
    final prefijo = etiqueta.isNotEmpty
        ? '$etiqueta '
        : (_motivoTempo.isEmpty ? '' : '$_motivoTempo ');
    ultimoEvento = '$prefijo-${golpe.danio}';

    // Contraataque (instantáneo).
    if (m.eventos.contains(EventoMonstruo.contraataque) && !m.muerto) {
      final devuelto = max(1, (golpe.danio * fraccionContraataque).round());
      vidaJugador -= devuelto;
      versionGolpeJugador++;
      ultimoEvento = '$ultimoEvento · ¡Contraataque! -$devuelto';
    }
    // Eco maldito (golpe diferido por probabilidad).
    if (m.eventos.contains(EventoMonstruo.ecoMaldito) && !m.muerto) {
      final prob = m.intensidad(EventoMonstruo.ecoMaldito, ecoMalditoProbDefault);
      if (_calculadora.tirada(prob)) {
        final danioEco = max(1, (golpe.danio * ecoMalditoFraccion).round());
        _ecosPendientes.add(_EcoPendiente(_tiempoSeg + ecoMalditoRetrasoSeg, danioEco));
      }
    }
    // Espinas (rebote probabilístico sobre el daño base del jugador).
    if (m.eventos.contains(EventoMonstruo.espinas) && !m.muerto) {
      final prob = m.intensidad(EventoMonstruo.espinas, espinasProbDefault);
      if (_calculadora.tirada(prob)) {
        final pincho = max(1, (danioPorRep * espinasFraccion).round());
        vidaJugador -= pincho;
        versionGolpeJugador++;
        ultimoEvento = '$ultimoEvento · 🌵 ¡Espinas! -$pincho';
      }
    }
    // Enjambre: un golpe grande escinde una cría (las copias no se subdividen,
    // y hay un tope por monstruo para no inundar la cola de encuentros).
    if (m.eventos.contains(EventoMonstruo.enjambre) &&
        !m.esCopia &&
        !m.muerto &&
        m.criasGeneradas < enjambreMaxCrias) {
      final umbral = m.intensidad(EventoMonstruo.enjambre, enjambreUmbralDefault);
      if (golpe.danio >= m.vidaMax * umbral) {
        _cola.insert(_indiceEncuentro + 1, MonstruoEnCombate.copiaDebilitada(m));
        m.criasGeneradas++;
        ultimoEvento = '$ultimoEvento · 🐛 ¡se escinde!';
      }
    }
    // Furia (<30% HP).
    if (!m.furiaActiva &&
        m.eventos.contains(EventoMonstruo.furia) &&
        m.fraccionVida < 0.3 &&
        !m.muerto) {
      m.furiaActiva = true;
      ultimoEvento = '¡${m.base.nombre} entra en FURIA!';
    }
    // Cambio de ejercicio a mitad de vida del enemigo.
    if (!_cambioAMitadHecho &&
        _eventosNivelActivos.contains(EventoNivel.cambioEjercicio) &&
        _ejercicios.length > 1 &&
        m.fraccionVida < 0.5 &&
        !m.muerto) {
      _indiceEjercicio++;
      _cambioAMitadHecho = true;
      ultimoEvento = '¡Cambio de ejercicio!';
    }

    if (m.muerto) _alMorirMonstruo(m);

    // Check de muerte del jugador centralizado: cubre contraataque/espinas
    // tanto en una rep normal como al liberar la carga explosiva.
    if (vidaJugador <= 0 && fase == FaseCombate.enCurso) {
      _terminar(FaseCombate.derrota);
    }
    return true;
  }

  /// Carga explosiva: libera todo el daño acumulado en un único golpe masivo.
  /// Si el golpe no conecta (monstruo inmune/esquive/escudo), la carga se
  /// CONSERVA para reintentarla cuando el monstruo sea vulnerable.
  void _liberarCarga(MonstruoEnCombate m) {
    if (_cargaAcumulada <= 0) return;
    final conecto =
        _resolverGolpe(m, _danioEnCarga, etiqueta: '💥 ¡CARGA EXPLOSIVA!');
    if (conecto) {
      _cargaAcumulada = 0;
      _danioEnCarga = 0;
      _danioPorRepEnCarga.clear();
    }
  }

  // ---- Lógica interna ----

  void _alMorirMonstruo(MonstruoEnCombate m) {
    // Fénix: la PRIMERA muerte revive al mismo monstruo (antes de multiplicación,
    // para que una segunda muerte sí pueda multiplicar). No avanza de encuentro.
    if (m.eventos.contains(EventoMonstruo.fenix) && !m.haRevivido) {
      m.haRevivido = true;
      final fraccion = m.intensidad(EventoMonstruo.fenix, fenixFraccionDefault);
      m.vida = max(1.0, m.vidaMax * fraccion);
      m.inmune = false;
      m.furiaActiva = false;
      m.golpesEscudoRestantes = 0;
      ultimoEvento = '🔥 ¡${m.base.nombre} renace de sus cenizas!';
      // Mismo enemigo: NO reiniciar el combo/carga del jugador.
      _reiniciarEstadoMonstruo();
      return;
    }

    if (m.eventos.contains(EventoMonstruo.multiplicacion) && !m.esCopia) {
      _cola[_indiceEncuentro] = MonstruoEnCombate.copiaDebilitada(m);
      ultimoEvento = '¡${m.base.nombre} se multiplica!';
      // La copia no tiene fases: restaura los eventos de nivel base y la etiqueta
      // (si no, quedarían pegados a la última fase del monstruo que murió).
      if (m.fases.isNotEmpty) {
        _eventosNivelActivos = nivel.eventos.toSet();
        faseActualEtiqueta = '';
      }
      // Mismo slot/enemigo: el progreso del jugador (combo/carga) sobrevive.
      _reiniciarEstadoMonstruo();
      return;
    }

    ultimoDerrotado = m;
    versionMuerte++;
    _indiceEncuentro++;
    if (_indiceEncuentro >= _cola.length) {
      _terminar(FaseCombate.victoria);
      return;
    }

    ultimoEvento = '¡${m.base.nombre} derrotado!';
    _reiniciarEstadoDeEncuentro();
    // Con varios ejercicios en el nivel, cada encuentro rota al siguiente.
    if (_ejercicios.length > 1) _indiceEjercicio++;
  }

  /// Motor de fases: decide la fase activa del monstruo y, al cambiar, REEMPLAZA
  /// el conjunto de eventos activos (del monstruo y del nivel) por los de la fase.
  ///
  /// - Disparador 'vida': las fases deben venir ordenadas de MAYOR a MENOR umbral
  ///   (la fase 0 con umbral ~1.0). Al bajar la vida se avanza y NUNCA se retrocede
  ///   (aunque el monstruo se cure).
  /// - Disparador 'ciclo': rota a la siguiente fase cada `umbral` segundos
  ///   (ruleta de reglas: Rey de las Máscaras, Bufón).
  void _evaluarFases(MonstruoEnCombate m, double dt) {
    if (m.fases.isEmpty) return;
    var nueva = m.faseActual < 0 ? 0 : m.faseActual;
    if (m.fasesDisparador == 'ciclo') {
      if (m.faseActual < 0) {
        nueva = 0;
      } else {
        m.relojFase += dt;
        final dur = max(1.0, m.fases[m.faseActual].umbral);
        // -1e-9 absorbe el polvo de coma flotante de acumular ticks de 0.2 s,
        // para que la rotación caiga en el tick previsto y no uno después.
        if (m.relojFase >= dur - 1e-9) {
          nueva = (m.faseActual + 1) % m.fases.length;
        }
      }
    } else {
      // 'vida' (por defecto): última fase cuyo umbral aún cubre la vida actual.
      var calc = 0;
      for (var i = 0; i < m.fases.length; i++) {
        if (m.fraccionVida <= m.fases[i].umbral) calc = i;
      }
      nueva = max(m.faseActual, calc); // solo avanza, nunca retrocede
    }
    if (nueva == m.faseActual) return;

    m.faseActual = nueva;
    m.relojFase = 0;
    final f = m.fases[nueva];
    m.eventos = f.eventosMonstruo;
    if (f.eventosConfig.isNotEmpty) {
      m.config = {...m.config, ...f.eventosConfig};
    }
    _eventosNivelActivos = {...nivel.eventos, ...f.eventosNivel};
    faseActualEtiqueta = f.etiqueta;
    // La fase empieza limpia: reinicia relojes Y estados de los eventos del
    // monstruo. Sin esto, salir de una fase con inmunidad la dejaría pegada
    // (enemigo invencible) y el escudo de una fase nueva nunca se cargaría.
    _relojCoraza = 0;
    _relojInmunidad = 0;
    _relojCuracion = 0;
    _relojTelegrafiado = 0;
    _telegrafiadoActivo = false;
    _telegrafiadoRestante = 0;
    _telegrafiadoEsquivado = false;
    m.inmune = false;
    m.furiaActiva = false;
    m.golpesEscudoRestantes =
        f.eventosMonstruo.contains(EventoMonstruo.escudo) ? golpesDeEscudo : 0;
    if (f.etiqueta.isNotEmpty) ultimoEvento = '🔄 ${f.etiqueta}';
  }

  /// Estado atado al monstruo actual. Se reinicia al revivir (fénix),
  /// multiplicarse o avanzar de encuentro — NO toca el progreso del jugador.
  void _reiniciarEstadoMonstruo() {
    _acumuladorAtaque = 0;
    _relojInmunidad = 0;
    _relojCuracion = 0;
    _relojCoraza = 0;
    _cambioAMitadHecho = false;
    _relojTelegrafiado = 0;
    _telegrafiadoActivo = false;
    _telegrafiadoRestante = 0;
    _telegrafiadoEsquivado = false;
    _resistenciaAdaptacion = 0;
    _intervaloMedioAdaptacion = null;
    _relojRefuerzos = 0;
    _energiaEnemigo = 0;
  }

  /// Al pasar a un encuentro DISTINTO: además del estado del monstruo, limpia
  /// el progreso del jugador (combo, carga) y los efectos de nivel por-encuentro.
  /// NO se llama al revivir/multiplicarse (el combate sigue contra el mismo).
  void _reiniciarEstadoDeEncuentro() {
    _reiniciarEstadoMonstruo();
    // El nuevo encuentro parte de los eventos base del nivel; su monstruo (si
    // tiene fases) los reconfigurará en el primer tick.
    _eventosNivelActivos = nivel.eventos.toSet();
    faseActualEtiqueta = '';
    _refuerzosGenerados = 0; // nuevo encuentro: presupuesto de refuerzos fresco
    _comboSobrecarga = 1.0;
    _comboPerfecto = 0;
    _cargaAcumulada = 0;
    _danioEnCarga = 0;
    _danioPorRepEnCarga.clear();
    _ecosPendientes.clear();
    _relojFaseIntervalos = 0;
    _enEsprint = true;
    _segundosSinRep = 0;
    _esPrimeraRepEncuentro = true;
  }

  void _onTick() {
    if (fase != FaseCombate.enCurso) return;
    final dt = _tick.inMilliseconds / 1000.0;
    _tiempoSeg += dt;
    _segundosSinRep += dt;

    // Eco maldito: aplicar los golpes diferidos cuyo tiempo ya venció.
    if (_ecosPendientes.isNotEmpty) {
      var totalEco = 0;
      _ecosPendientes.removeWhere((e) {
        if (e.tiempoDisparo <= _tiempoSeg) {
          totalEco += e.danio;
          return true;
        }
        return false;
      });
      if (totalEco > 0) {
        vidaJugador -= totalEco;
        versionGolpeJugador++;
        ultimoEvento = '🔮 ¡Eco maldito! -$totalEco';
        if (vidaJugador <= 0) {
          _terminar(FaseCombate.derrota);
          notifyListeners();
          return;
        }
      }
    }

    // Niebla tóxica: drenaje continuo de la vida del jugador.
    if (_eventosNivelActivos.contains(EventoNivel.nieblaToxica)) {
      final fraccion = _intensidadNivel(EventoNivel.nieblaToxica, nieblaToxicaDefault);
      final danio = vidaMaxJugador * fraccion * dt;
      vidaJugador -= danio;
      _danioNieblaAcumulado += danio;
      if (_danioNieblaAcumulado >= 1) {
        ultimoEvento = '☠️ -${_danioNieblaAcumulado.floor()}';
        _danioNieblaAcumulado -= _danioNieblaAcumulado.floor();
      }
      if (vidaJugador <= 0) {
        ultimoEvento = '☠️ ¡La niebla te consume!';
        _terminar(FaseCombate.derrota);
        notifyListeners();
        return;
      }
    }

    if (limiteTiempoSeg != null && _tiempoSeg >= limiteTiempoSeg!) {
      ultimoEvento = '¡Se acabó el tiempo!';
      _terminar(FaseCombate.derrota);
      notifyListeners();
      return;
    }

    // Flaqueza: avanzar el reloj de la tentación mientras no se rinda.
    if (_eventosNivelActivos.contains(EventoNivel.flaqueza) && bonusFlaquezaVigente) {
      _relojFlaqueza += dt;
    }

    // Intervalos (HIIT): alternar fase de esprint y descanso.
    if (_eventosNivelActivos.contains(EventoNivel.intervalos)) {
      final esprint =
          max(1.0, _intensidadNivel(EventoNivel.intervalos, intervalosEsprintDefault));
      final ciclo = esprint + intervalosDescansoSeg;
      _relojFaseIntervalos += dt;
      final ahoraEsprint = (_relojFaseIntervalos % ciclo) < esprint;
      if (ahoraEsprint != _enEsprint) {
        _enEsprint = ahoraEsprint;
        ultimoEvento = _enEsprint ? '🔥 ¡ESPRINT!' : '😮‍💨 Descanso (daño reducido)';
      }
    }

    // Sobrecarga: detenerse demasiado rompe el combo.
    if (_eventosNivelActivos.contains(EventoNivel.sobrecarga) &&
        _comboSobrecarga > 1.0 &&
        _segundosSinRep >= sobrecargaSegReset) {
      _comboSobrecarga = 1.0;
      ultimoEvento = '💥 ¡Combo roto!';
    }

    final m = monstruoActual;
    if (m == null) return;

    // Fases orquestadas / ruleta de reglas: rota el conjunto de eventos activos
    // del monstruo y del nivel según el disparador (vida o ciclo). Va primero
    // para que el resto del tick lea ya los eventos de la fase vigente.
    _evaluarFases(m, dt);

    // Telegrafiado: ataque a esquivar (monstruo) o pausa obligada (nivel). Abre
    // una ventana avisada; el jugador reacciona con su cuerpo (completar una rep
    // para esquivar, o quedarse quieto para no recibir daño). Son MUTUAMENTE
    // EXCLUYENTES (respuestas opuestas y una sola maquinaria de ventana): si un
    // encuentro configura ambos, `ataqueTelegrafiado` (esquivar) tiene prioridad
    // y se ignora `pausaObligada` para no pedir cosas contradictorias.
    final tieneEsquivar = m.eventos.contains(EventoMonstruo.ataqueTelegrafiado);
    final tieneQuieto = !tieneEsquivar &&
        _eventosNivelActivos.contains(EventoNivel.pausaObligada);
    if (tieneEsquivar || tieneQuieto) {
      if (_telegrafiadoActivo) {
        _telegrafiadoRestante -= dt;
        if (_telegrafiadoRestante <= 0) {
          if (_telegrafiadoTipo == _TipoTelegrafiado.esquivar) {
            if (_telegrafiadoEsquivado) {
              ultimoEvento = '✨ ¡Esquivado!';
            } else {
              final frac =
                  m.intensidad(EventoMonstruo.ataqueTelegrafiado, telegrafiadoDanioDefault);
              final dmg = max(1, (vidaMaxJugador * frac).round());
              vidaJugador -= dmg;
              versionGolpeJugador++;
              versionAtaqueMonstruo++;
              ultimoEvento = '💥 ¡${m.base.nombre} te golpea! -$dmg';
              if (vidaJugador <= 0) {
                _terminar(FaseCombate.derrota);
                notifyListeners();
                return;
              }
            }
          }
          _telegrafiadoActivo = false;
          _telegrafiadoRestante = 0;
          _telegrafiadoEsquivado = false;
          _relojTelegrafiado = 0;
        }
      } else {
        _relojTelegrafiado += dt;
        final intervalo =
            tieneEsquivar ? telegrafiadoIntervaloSeg : pausaObligadaIntervaloSeg;
        if (_relojTelegrafiado >= intervalo) {
          _telegrafiadoActivo = true;
          _telegrafiadoTipo =
              tieneEsquivar ? _TipoTelegrafiado.esquivar : _TipoTelegrafiado.quieto;
          _telegrafiadoRestante =
              tieneEsquivar ? telegrafiadoVentanaSeg : pausaObligadaVentanaSeg;
          _telegrafiadoEsquivado = false;
          ultimoEvento = tieneEsquivar
              ? '⚠️ ¡Esquiva! Completa una repetición'
              : '⚠️ ¡QUIETO! No te muevas';
        }
      }
    }

    // Refuerzos: cada cierto tiempo invoca una copia débil que se suma a la cola
    // de encuentros (las copias no vuelven a invocar). Tope configurable.
    if (m.eventos.contains(EventoMonstruo.refuerzos) && !m.esCopia) {
      final tope = max(1, m.intensidad(EventoMonstruo.refuerzos, refuerzosMaxDefault).round());
      if (_refuerzosGenerados < tope) {
        _relojRefuerzos += dt;
        if (_relojRefuerzos >= refuerzosIntervaloSeg) {
          _relojRefuerzos = 0;
          _refuerzosGenerados++;
          _cola.insert(_indiceEncuentro + 1, MonstruoEnCombate.copiaDebilitada(m));
          ultimoEvento = '⚔️ ¡${m.base.nombre} invoca refuerzos!';
        }
      }
    }

    // Economía: acumula energía; al llenar el medidor compra un buff (curarse,
    // escudo o furia) y lo reinicia. Mata rápido o se potenciará solo.
    if (m.eventos.contains(EventoMonstruo.economia)) {
      final rate = m.intensidad(EventoMonstruo.economia, economiaRateDefault);
      _energiaEnemigo += rate * dt;
      if (_energiaEnemigo >= 1.0) {
        _energiaEnemigo = 0;
        if (m.vida < m.vidaMax && _calculadora.tirada(0.5)) {
          final cura = m.vidaMax * 0.12;
          m.vida = min(m.vidaMax, m.vida + cura);
          ultimoEvento = '💰 ${m.base.nombre} compra vida +${cura.ceil()}';
        } else if (_calculadora.tirada(0.5)) {
          m.golpesEscudoRestantes += 2;
          ultimoEvento = '💰 ${m.base.nombre} compra un escudo';
        } else {
          m.furiaActiva = true;
          ultimoEvento = '💰 ${m.base.nombre} compra furia';
        }
      }
    }

    // Carga explosiva: una pausa larga libera todo el daño acumulado. Puede
    // matar al monstruo (avanza de encuentro), así que se sale del tick limpio.
    if (_eventosNivelActivos.contains(EventoNivel.cargaExplosiva) &&
        _cargaAcumulada > 0 &&
        _segundosSinRep >= cargaExplosivaPausaSeg) {
      _liberarCarga(m);
      if (fase != FaseCombate.enCurso || monstruoActual != m) {
        notifyListeners();
        return;
      }
    }

    // Coraza alterna: rota qué ejercicio es inmune cada cierto periodo.
    if (m.eventos.contains(EventoMonstruo.corazaAlterna) && _ejercicios.length > 1) {
      m.ejercicioBlindado ??= _ejercicios.first;
      _relojCoraza += dt;
      final periodo = m.intensidad(EventoMonstruo.corazaAlterna, corazaAlternaSegDefault);
      if (_relojCoraza >= periodo) {
        _relojCoraza -= periodo;
        final idx = _ejercicios.indexOf(m.ejercicioBlindado ?? _ejercicios.first);
        m.ejercicioBlindado = _ejercicios[(idx + 1) % _ejercicios.length];
        ultimoEvento = '🛡️ Coraza: inmune a ${m.ejercicioBlindado}';
      }
    }

    // Quebrantable manda sobre inmunidad temporal si un monstruo tiene ambos
    // (es la versión más restrictiva: largo inmune, ventana corta vulnerable).
    if (m.eventos.contains(EventoMonstruo.quebrantable)) {
      _relojInmunidad += dt;
      final ventana =
          m.intensidad(EventoMonstruo.quebrantable, quebrantableVulnerableDefault);
      final ciclo = quebrantableInmuneSeg + ventana;
      m.inmune = (_relojInmunidad % ciclo) < quebrantableInmuneSeg;
    } else if (m.eventos.contains(EventoMonstruo.inmunidadTemporal)) {
      _relojInmunidad += dt;
      const ciclo = cicloVulnerableSeg + cicloInmuneSeg;
      m.inmune = (_relojInmunidad % ciclo) >= cicloVulnerableSeg;
    }

    if (m.regeneracion > 0) {
      m.vida = min(m.vidaMax, m.vida + m.regeneracion * dt);
    }
    if (m.eventos.contains(EventoMonstruo.regeneracion) &&
        _segundosSinRep >= segundosInactivoParaRegenerar) {
      m.vida =
          min(m.vidaMax, m.vida + m.vidaMax * regeneracionPorEventoFraccion * dt);
    }

    if (m.eventos.contains(EventoMonstruo.curacionSagrada)) {
      _relojCuracion += dt;
      if (_relojCuracion >= curacionIntervaloSeg) {
        _relojCuracion = 0;
        if (m.vida < m.vidaMax && _calculadora.tirada(curacionProbabilidad)) {
          final curado = m.vidaMax * curacionFraccion;
          m.vida = min(m.vidaMax, m.vida + curado);
          ultimoEvento = '✨ ¡${m.base.nombre} se cura ${curado.ceil()}!';
        }
      }
    }

    _acumuladorAtaque += m.velocidadEfectiva * dt;
    while (_acumuladorAtaque >= 1 && fase == FaseCombate.enCurso) {
      _acumuladorAtaque -= 1;
      versionAtaqueMonstruo++;
      final ataque = _calculadora.ataqueMonstruo(
        ataque: m.ataqueEfectivo,
        critProb: m.base.critProb,
        critMult: m.base.critMult,
      );
      vidaJugador -= ataque.danio;
      versionGolpeJugador++;
      // Vampiro: el monstruo se cura parte del daño que infligió.
      if (m.eventos.contains(EventoMonstruo.vampiro) && m.vida < m.vidaMax) {
        final fraccion = m.intensidad(EventoMonstruo.vampiro, vampiroFraccionDefault);
        m.vida = min(m.vidaMax, m.vida + ataque.danio * fraccion);
      }
      // Carga explosiva: recibir un golpe te hace perder la última rep cargada
      // (con su daño exacto, no un promedio).
      if (_eventosNivelActivos.contains(EventoNivel.cargaExplosiva) && _cargaAcumulada > 0) {
        _cargaAcumulada--;
        final perdido =
            _danioPorRepEnCarga.isNotEmpty ? _danioPorRepEnCarga.removeLast() : 0.0;
        _danioEnCarga = max(0.0, _danioEnCarga - perdido);
        ultimoEvento = '¡Te golpean! Pierdes carga ($_cargaAcumulada)';
      }
      if (ataque.critico) ultimoEvento = '¡Crítico de ${m.base.nombre}!';
      if (vidaJugador <= 0) _terminar(FaseCombate.derrota);
    }

    notifyListeners();
  }

  void _terminar(FaseCombate resultado) {
    fase = resultado;
    _timer?.cancel();
    vidaJugador = max(0.0, vidaJugador);
  }
}

/// Golpe diferido del evento `ecoMaldito`: se aplica al jugador cuando
/// `_tiempoSeg` alcanza [tiempoDisparo].
class _EcoPendiente {
  final double tiempoDisparo;
  final int danio;
  _EcoPendiente(this.tiempoDisparo, this.danio);
}

/// Tipo de ventana telegrafiada activa:
/// - [esquivar]: completar una rep a tiempo evita el golpe (ataqueTelegrafiado).
/// - [quieto]: moverse (completar una rep) durante la ventana te castiga (pausaObligada).
enum _TipoTelegrafiado { esquivar, quieto }
