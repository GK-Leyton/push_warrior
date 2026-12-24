import 'enums.dart';

/// Una FASE de un encuentro multifase. Cuando se activa, REEMPLAZA el conjunto
/// de eventos activos del monstruo y AÑADE eventos de nivel propios. Permite que
/// un mismo jefe rote sus reglas en vivo (Leviatán cambia por umbral de vida,
/// Rey de las Máscaras por temporizador). Ver `EncuentroMonstruo.fasesDisparador`.
class FaseEncuentro {
  /// Nombre visible de la fase para el HUD ("Marea baja", "Furia abisal").
  final String etiqueta;

  /// Umbral del disparador:
  /// - disparador 'vida': fracción de vida (0–1) a la que ENTRA esta fase
  ///   (las fases se ordenan de mayor a menor; al bajar la vida se avanza).
  /// - disparador 'ciclo': segundos que dura la rebanada de esta fase.
  final double umbral;

  final List<EventoMonstruo> eventosMonstruo;
  final List<EventoNivel> eventosNivel;

  /// Intensidades de los eventos de esta fase (clave = `Evento.name`).
  final Map<String, double> eventosConfig;

  FaseEncuentro({
    this.etiqueta = '',
    this.umbral = 0.0,
    this.eventosMonstruo = const [],
    this.eventosNivel = const [],
    this.eventosConfig = const {},
  });

  Map<String, dynamic> toMap() => {
        'etiqueta': etiqueta,
        'umbral': umbral,
        'eventos_monstruo': eventosMonstruo.map((e) => e.toValue()).toList(),
        'eventos_nivel': eventosNivel.map((e) => e.toValue()).toList(),
        'eventos_config': eventosConfig,
      };

  factory FaseEncuentro.fromMap(Map<String, dynamic> map) => FaseEncuentro(
        etiqueta: map['etiqueta'] ?? '',
        umbral: (map['umbral'] ?? 0.0).toDouble(),
        eventosMonstruo: ((map['eventos_monstruo'] as List?) ?? const [])
            .map((e) => EventoMonstruo.fromValue(e))
            .whereType<EventoMonstruo>()
            .toList(),
        eventosNivel: ((map['eventos_nivel'] as List?) ?? const [])
            .map((e) => EventoNivel.fromValue(e))
            .whereType<EventoNivel>()
            .toList(),
        eventosConfig: ((map['eventos_config'] as Map?) ?? const {}).map(
          (k, v) => MapEntry(k.toString(), (v as num).toDouble()),
        ),
      );
}

/// Cómo aparece un monstruo en un nivel concreto: referencia al
/// monstruo base + multiplicadores y eventos específicos del encuentro.
class EncuentroMonstruo {
  final String monstruoId;

  // Multiplicadores sobre stats base (1.0 = sin cambio)
  final double multVida;
  final double multAtaque;
  final double multVelocidadAtaque;
  final double multDefensa;

  // Bonificadores aditivos sobre stats base
  final double bonusEsquive;
  final double bonusRegeneracion;

  final List<EventoMonstruo> eventos;

  /// Intensidad configurable de cada evento de monstruo (clave =
  /// `EventoMonstruo.name`). Si falta una clave, el motor usa el default.
  final Map<String, double> eventosConfig;

  /// Fases del encuentro (vacío = encuentro normal de una sola fase). Si hay
  /// fases, ellas mandan sobre [eventos]: el motor activa el conjunto de la fase
  /// vigente. Ver [fasesDisparador].
  final List<FaseEncuentro> fases;

  /// Qué dispara el cambio de fase: 'vida' (umbral de vida del monstruo) o
  /// 'ciclo' (rotación por temporizador, p. ej. Rey de las Máscaras). Vacío =
  /// sin fases.
  final String fasesDisparador;

  EncuentroMonstruo({
    required this.monstruoId,
    this.multVida = 1.0,
    this.multAtaque = 1.0,
    this.multVelocidadAtaque = 1.0,
    this.multDefensa = 1.0,
    this.bonusEsquive = 0.0,
    this.bonusRegeneracion = 0.0,
    this.eventos = const [],
    this.eventosConfig = const {},
    this.fases = const [],
    this.fasesDisparador = '',
  });

  Map<String, dynamic> toMap() {
    return {
      'monstruo_id': monstruoId,
      'mult_vida': multVida,
      'mult_ataque': multAtaque,
      'mult_velocidad_ataque': multVelocidadAtaque,
      'mult_defensa': multDefensa,
      'bonus_esquive': bonusEsquive,
      'bonus_regeneracion': bonusRegeneracion,
      'eventos': eventos.map((e) => e.toValue()).toList(),
      'eventos_config': eventosConfig,
      'fases': fases.map((f) => f.toMap()).toList(),
      'fases_disparador': fasesDisparador,
    };
  }

  factory EncuentroMonstruo.fromMap(Map<String, dynamic> map) {
    return EncuentroMonstruo(
      monstruoId: map['monstruo_id'] ?? '',
      multVida: (map['mult_vida'] ?? 1.0).toDouble(),
      multAtaque: (map['mult_ataque'] ?? 1.0).toDouble(),
      multVelocidadAtaque: (map['mult_velocidad_ataque'] ?? 1.0).toDouble(),
      multDefensa: (map['mult_defensa'] ?? 1.0).toDouble(),
      bonusEsquive: (map['bonus_esquive'] ?? 0.0).toDouble(),
      bonusRegeneracion: (map['bonus_regeneracion'] ?? 0.0).toDouble(),
      eventos: ((map['eventos'] as List?) ?? const [])
          .map((e) => EventoMonstruo.fromValue(e))
          .whereType<EventoMonstruo>()
          .toList(),
      eventosConfig: ((map['eventos_config'] as Map?) ?? const {}).map(
        (k, v) => MapEntry(k.toString(), (v as num).toDouble()),
      ),
      fases: ((map['fases'] as List?) ?? const [])
          .map((f) => FaseEncuentro.fromMap(Map<String, dynamic>.from(f)))
          .toList(),
      fasesDisparador: map['fases_disparador'] ?? '',
    );
  }

  EncuentroMonstruo copyWith({
    String? monstruoId,
    double? multVida,
    double? multAtaque,
    double? multVelocidadAtaque,
    double? multDefensa,
    double? bonusEsquive,
    double? bonusRegeneracion,
    List<EventoMonstruo>? eventos,
    Map<String, double>? eventosConfig,
    List<FaseEncuentro>? fases,
    String? fasesDisparador,
  }) {
    return EncuentroMonstruo(
      monstruoId: monstruoId ?? this.monstruoId,
      multVida: multVida ?? this.multVida,
      multAtaque: multAtaque ?? this.multAtaque,
      multVelocidadAtaque: multVelocidadAtaque ?? this.multVelocidadAtaque,
      multDefensa: multDefensa ?? this.multDefensa,
      bonusEsquive: bonusEsquive ?? this.bonusEsquive,
      bonusRegeneracion: bonusRegeneracion ?? this.bonusRegeneracion,
      eventos: eventos ?? this.eventos,
      eventosConfig: eventosConfig ?? this.eventosConfig,
      fases: fases ?? this.fases,
      fasesDisparador: fasesDisparador ?? this.fasesDisparador,
    );
  }
}
