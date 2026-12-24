import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:uuid/uuid.dart';

import '../models/intento_nivel.dart';
import '../models/nivel.dart';
import '../models/usuario.dart';
import 'crecimiento_service.dart';
import 'firestore_service.dart';

/// Resumen de lo que ganó (o no) el jugador tras un combate.
class ResultadoProgresion {
  final int xpGanada;
  final int monedasGanadas;
  final int nivelAnterior;
  final int nivelNuevo;
  final int racha;
  final Usuario usuario;

  ResultadoProgresion({
    required this.xpGanada,
    required this.monedasGanadas,
    required this.nivelAnterior,
    required this.nivelNuevo,
    required this.racha,
    required this.usuario,
  });

  bool get subioDeNivel => nivelNuevo > nivelAnterior;
}

/// Registra el resultado de un combate y aplica la progresión al usuario:
/// intento de nivel, XP, monedas, nivel de jugador y racha diaria.
///
/// NOTA: hoy escribe desde el CLIENTE (gratis, plan Spark) → es trampeable. La
/// versión server-authoritative (Cloud Functions) ya está hecha en [functions/]
/// + [funciones_service.dart](funciones_service.dart) y se activará al migrar
/// (requiere plan Blaze). Ver "Progresión y economía" en CLAUDE.md.
class ProgresionService {
  final FirestoreService _firestore;

  ProgresionService({FirestoreService? firestore})
      : _firestore = firestore ?? FirestoreService();

  final _crecimiento = CrecimientoService();

  /// XP necesaria para pasar del nivel [nivel] al siguiente.
  /// Curva lineal simple: 100, 200, 300... (ajustar con playtesting).
  static int xpParaSubir(int nivel) => 100 * nivel;

  /// Nivel de jugador que corresponde a una XP total acumulada.
  static int nivelPorXp(int xpTotal) {
    var nivel = 1;
    var restante = xpTotal;
    while (restante >= xpParaSubir(nivel)) {
      restante -= xpParaSubir(nivel);
      nivel++;
    }
    return nivel;
  }

  /// XP acumulada dentro del nivel actual (para barras de progreso).
  static int xpDentroDelNivel(int xpTotal) {
    var nivel = 1;
    var restante = xpTotal;
    while (restante >= xpParaSubir(nivel)) {
      restante -= xpParaSubir(nivel);
      nivel++;
    }
    return restante;
  }

  /// Registra el intento y aplica recompensas.
  /// Derrota: 25% de la XP y 0 monedas (el esfuerzo físico siempre suma algo).
  Future<ResultadoProgresion> registrarResultado({
    required Usuario usuario,
    required Nivel nivel,
    required bool victoria,
    required int reps,
    int perfectos = 0,
    int desaciertos = 0,
    required int duracionSegundos,
    double bonusRecompensa = 0, // ej. flaqueza: +0.2 por aguantar sin rendirse
    int enemigosDerrotados = 0,
  }) async {
    final intento = IntentoNivel(
      id: const Uuid().v4(),
      nivelId: nivel.id,
      fecha: Timestamp.now(),
      duracionSegundos: duracionSegundos,
      aciertos: reps,
      desaciertos: desaciertos,
      perfectos: perfectos,
      victoria: victoria,
    );

    // El bonus (p.ej. flaqueza) solo aplica en victoria.
    final factorBonus = victoria ? (1 + bonusRecompensa) : 1.0;
    final xpGanada = victoria
        ? (nivel.experiencia * factorBonus).round()
        : (nivel.experiencia * 0.25).round();
    final monedasGanadas =
        victoria ? (nivel.monedas * factorBonus).round() : 0;
    final nivelAnterior = usuario.nivelJugador;

    final experiencia = usuario.experiencia + xpGanada;
    final monedas = usuario.monedas + monedasGanadas;
    final nivelJugador = nivelPorXp(experiencia);
    final racha = _calcularRacha(usuario);
    final ahora = Timestamp.now();

    // Antes de guardar este combate, para no contarlo dos veces.
    if (usuario.enemigosDerrotados == null) await _crecimiento.cargar(usuario);

    // Solo los campos de progresión: escribir el perfil entero pisaba cambios
    // hechos en otro lado (avatar, rol) con la copia vieja en memoria.
    await _firestore.guardarResultado(usuario.uid, intento, {
      'experiencia': experiencia,
      'monedas': monedas,
      'nivel_jugador': nivelJugador,
      'racha': racha,
      'ultimo_entrenamiento': ahora,
      if (victoria) 'nivel_actual_id': nivel.id,
    });

    // Se aplica en memoria solo si se guardó: así reintentar no duplica premios.
    usuario.experiencia = experiencia;
    usuario.monedas = monedas;
    usuario.nivelJugador = nivelJugador;
    usuario.racha = racha;
    usuario.ultimoEntrenamiento = ahora;
    if (victoria) usuario.nivelActualId = nivel.id;
    await _crecimiento.sumar(usuario, enemigosDerrotados);

    return ResultadoProgresion(
      xpGanada: xpGanada,
      monedasGanadas: monedasGanadas,
      nivelAnterior: nivelAnterior,
      nivelNuevo: usuario.nivelJugador,
      racha: usuario.racha,
      usuario: usuario,
    );
  }

  /// Racha por día calendario: hoy ya entrenó → se mantiene;
  /// último entrenamiento ayer → +1; más antiguo (o nunca) → vuelve a 1.
  int _calcularRacha(Usuario usuario) {
    final ultimo = usuario.ultimoEntrenamiento?.toDate();
    if (ultimo == null) return 1;

    final ahora = DateTime.now();
    // UTC: con horario de verano un día local puede durar 23 h y perder racha.
    final hoy = DateTime.utc(ahora.year, ahora.month, ahora.day);
    final diaUltimo = DateTime.utc(ultimo.year, ultimo.month, ultimo.day);
    final dias = hoy.difference(diaUltimo).inDays;

    if (dias == 0) return usuario.racha == 0 ? 1 : usuario.racha;
    if (dias == 1) return usuario.racha + 1;
    return 1;
  }
}
