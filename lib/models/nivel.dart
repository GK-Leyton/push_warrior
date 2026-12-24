import 'encuentro_monstruo.dart';
import 'enums.dart';

class Nivel {

  final String id;
  final String nombre;
  final String descripcion;
  final int orden;
  final String etapa;

  final String biomaId;
  final String? musicaIdOverride; // null = usa la música del bioma

  /// IDs de ejercicios del catálogo en código (no de Firestore).
  /// Ej: ['push_up', 'sentadilla'].
  final List<String> ejerciciosCodigo;

  /// Lista ordenada de monstruos a derrotar en el nivel.
  final List<EncuentroMonstruo> encuentros;

  // Buffs del jugador en este nivel (1.0 = sin cambio)
  final double multVidaJugador;
  final double multDanioJugador;

  final List<EventoNivel> eventos;

  /// Intensidad configurable de cada evento de nivel (clave = `EventoNivel.name`).
  /// Si una clave falta, el motor usa el default del evento. Permite que el
  /// mismo evento sea suave o brutal según el nivel sin tocar código.
  final Map<String, double> eventosConfig;

  // Recompensas
  final int experiencia;
  final int monedas;

  /// Nivel mínimo del jugador requerido para entrar (0 = sin requisito).
  final int nivelMinimoJugador;

  Nivel({
    required this.id,
    required this.nombre,
    required this.descripcion,
    this.orden = 0,
    this.etapa = '',
    required this.biomaId,
    this.musicaIdOverride,
    required this.ejerciciosCodigo,
    required this.encuentros,
    this.multVidaJugador = 1.0,
    this.multDanioJugador = 1.0,
    this.eventos = const [],
    this.eventosConfig = const {},
    this.experiencia = 0,
    this.monedas = 0,
    this.nivelMinimoJugador = 0,
  });

  Map<String, dynamic> toMap() {
    return {
      'nombre': nombre,
      'descripcion': descripcion,
      'orden': orden,
      'etapa': etapa,
      'bioma_id': biomaId,
      'musica_id_override': musicaIdOverride,
      'ejercicios_codigo': ejerciciosCodigo,
      'encuentros': encuentros.map((e) => e.toMap()).toList(),
      'mult_vida_jugador': multVidaJugador,
      'mult_danio_jugador': multDanioJugador,
      'eventos': eventos.map((e) => e.toValue()).toList(),
      'eventos_config': eventosConfig,
      'experiencia': experiencia,
      'monedas': monedas,
      'nivel_minimo_jugador': nivelMinimoJugador,
    };
  }

  factory Nivel.fromMap(String id, Map<String, dynamic> map) {
    return Nivel(
      id: id,
      nombre: map['nombre'] ?? '',
      descripcion: map['descripcion'] ?? '',
      orden: map['orden'] ?? 0,
      etapa: map['etapa'] ?? '',
      biomaId: map['bioma_id'] ?? '',
      musicaIdOverride: map['musica_id_override'],
      ejerciciosCodigo: ((map['ejercicios_codigo'] as List?) ?? const [])
          .map((e) => e.toString())
          .toList(),
      encuentros: ((map['encuentros'] as List?) ?? const [])
          .map((e) => EncuentroMonstruo.fromMap(Map<String, dynamic>.from(e)))
          .toList(),
      multVidaJugador: (map['mult_vida_jugador'] ?? 1.0).toDouble(),
      multDanioJugador: (map['mult_danio_jugador'] ?? 1.0).toDouble(),
      eventos: ((map['eventos'] as List?) ?? const [])
          .map((e) => EventoNivel.fromValue(e))
          .whereType<EventoNivel>()
          .toList(),
      eventosConfig: ((map['eventos_config'] as Map?) ?? const {}).map(
        (k, v) => MapEntry(k.toString(), (v as num).toDouble()),
      ),
      experiencia: map['experiencia'] ?? 0,
      monedas: map['monedas'] ?? 0,
      nivelMinimoJugador: map['nivel_minimo_jugador'] ?? 0,
    );
  }

}
