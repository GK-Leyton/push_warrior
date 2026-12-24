import 'dart:convert';
import 'dart:math';

import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../game/combate/reflejo_jugador.dart';
import '../models/enums.dart';
import '../models/logro.dart';
import '../models/monstruo.dart';
import '../models/usuario.dart';
import 'crecimiento_service.dart';
import 'firestore_service.dart';
import 'pasos_service.dart';

/// El enemigo de un día: se derrota dando [meta] pasos ese mismo día.
class Rival {
  final Monstruo monstruo;
  final String fecha;
  final int meta;
  final bool vencido;

  const Rival(this.monstruo, this.fecha, this.meta, {this.vencido = false});

  Map<String, dynamic> toMap() => {
        'id': monstruo.id,
        'monstruo': monstruo.toMap(),
        'fecha': fecha,
        'meta': meta,
        'vencido': vencido,
      };

  factory Rival.fromMap(Map<String, dynamic> m) => Rival(
        Monstruo.fromMap(m['id'], m['monstruo']),
        m['fecha'],
        m['meta'],
        vencido: m['vencido'] == true,
      );
}

/// Resultado de poner al día el rival.
class DiaCaminata {
  final EstadoPasos pasos;

  /// null si aún no se pudo elegir uno (sin conexión el primer día).
  final Rival? rival;

  /// Rival recién derrotado y rangos completados con esa victoria.
  final Monstruo? derrotado;
  final List<MonstruoTier> rangos;

  /// Rival de un día anterior que no se alcanzó a derrotar.
  final Monstruo? escapado;

  const DiaCaminata(this.pasos, this.rival,
      {this.derrotado, this.rangos = const [], this.escapado});
}

/// Rival diario de pasos y logros por vencer caminando.
class CaminataService {
  CaminataService(this.uid);

  final String uid;
  final pasos = PasosService();
  late final _firestore = FirestoreService();
  final _crecimiento = CrecimientoService();
  List<Monstruo>? _monstruos;

  static const _prefijo = 'caminar_';
  static const _prefijoRango = 'caminar_rango_';

  /// Pasos para derrotar a cada rango.
  static int meta(MonstruoTier t) => switch (t) {
        MonstruoTier.general => 3000,
        MonstruoTier.elite => 5000,
        MonstruoTier.jefe => 8000,
        MonstruoTier.rey => 11000,
        MonstruoTier.emperador => 14000,
        MonstruoTier.leyenda => 18000,
      };

  /// Los más duros salen menos.
  static int peso(MonstruoTier t) => MonstruoTier.values.length - t.index;

  /// Elige entre los que faltan por vencer; cuando ya no falta ninguno,
  /// vuelven todos. Se evita repetir al que acaba de escapar.
  static Monstruo? elegir(
    List<Monstruo> todos,
    Set<String> vencidos,
    Random azar, {
    String? evitar,
  }) {
    final posibles = [
      for (final m in todos)
        if (!ReflejoJugador.esReflejo(m.id)) m,
    ];
    var lista = posibles.where((m) => !vencidos.contains(m.id)).toList();
    if (lista.isEmpty) lista = posibles;
    if (lista.length > 1) lista = lista.where((m) => m.id != evitar).toList();
    if (lista.isEmpty) return null;
    var n = azar.nextInt(lista.fold(0, (s, m) => s + peso(m.tier)));
    for (final m in lista) {
      n -= peso(m.tier);
      if (n < 0) return m;
    }
    return lista.last;
  }

  /// Pasos que se dieron el día de [rival], aunque ya haya pasado.
  static int pasosDe(Rival rival, EstadoPasos e) =>
      rival.fecha == e.fecha ? e.pasos : e.historial[rival.fecha] ?? 0;

  /// Rangos en los que [ultimo] era el que faltaba.
  static List<MonstruoTier> rangosCompletos(
      List<Monstruo> todos, Set<String> vencidos, Monstruo ultimo) {
    final rango = todos
        .where((m) => m.tier == ultimo.tier && !ReflejoJugador.esReflejo(m.id));
    return rango.isNotEmpty && rango.every((m) => vencidos.contains(m.id))
        ? [ultimo.tier]
        : const [];
  }

  Future<List<Monstruo>> monstruos() async {
    final lista = _monstruos ?? await _firestore.obtenerMonstruos();
    if (lista.isNotEmpty) _monstruos = lista;
    return lista;
  }

  /// Ids vencidos caminando: los de la nube más los guardados en el teléfono,
  /// por si alguno no se pudo subir.
  Future<Set<String>> vencidos() async {
    final prefs = await SharedPreferences.getInstance();
    final local = (prefs.getStringList('caminados_$uid') ?? const []).toSet();
    try {
      final nube = (await _firestore
              .obtenerLogrosObtenidos(uid)
              .timeout(const Duration(seconds: 10)))
          .map((l) => l.logroId)
          .toSet();
      for (final id in local) {
        if (!nube.contains('$_prefijo$id')) _otorgar('$_prefijo$id');
      }
      local.addAll([
        for (final id in nube)
          if (id.startsWith(_prefijo) && !id.startsWith(_prefijoRango))
            id.substring(_prefijo.length),
      ]);
      await prefs.setStringList('caminados_$uid', local.toList());
    } catch (e) {
      debugPrint('Logros de caminata sin conexión: $e');
    }
    return local;
  }

  // Sin esperar: sin conexión, Firestore no termina hasta que vuelve la red.
  void _otorgar(String id) {
    _firestore
        .otorgarLogro(
            uid, LogroObtenido(logroId: id, fechaObtenido: Timestamp.now()))
        .catchError((Object e) => debugPrint('Logro sin subir: $e'));
  }

  Future<Rival?> _guardado(SharedPreferences prefs) async {
    try {
      final texto = prefs.getString('rival_$uid');
      return texto == null ? null : Rival.fromMap(jsonDecode(texto));
    } catch (_) {
      return null; // dato ilegible: se elige otro
    }
  }

  Future<void> _guardar(SharedPreferences prefs, Rival r) =>
      prefs.setString('rival_$uid', jsonEncode(r.toMap()));

  /// Resuelve el rival pendiente y, si empezó otro día, trae uno nuevo.
  Future<DiaCaminata> actualizar(Usuario usuario) async {
    final prefs = await SharedPreferences.getInstance();
    final estado = await pasos.estado();
    var rival = await _guardado(prefs);
    Monstruo? derrotado, escapado;
    var rangos = const <MonstruoTier>[];

    if (rival != null && !rival.vencido) {
      if (pasosDe(rival, estado) >= rival.meta) {
        // Se marca antes de premiar para no contarlo dos veces.
        rival = Rival(rival.monstruo, rival.fecha, rival.meta, vencido: true);
        await _guardar(prefs, rival);
        derrotado = rival.monstruo;
        rangos = await _premiar(prefs, usuario, derrotado);
      } else if (rival.fecha != estado.fecha) {
        escapado = rival.monstruo;
      }
    }

    if (rival == null || rival.fecha != estado.fecha) {
      Rival? nuevo;
      try {
        final m = elegir(await monstruos(), await vencidos(), Random(),
            evitar: rival?.monstruo.id);
        if (m != null) nuevo = Rival(m, estado.fecha, meta(m.tier));
      } catch (e) {
        debugPrint('No se pudo elegir rival: $e');
      }
      if (nuevo != null) await _guardar(prefs, nuevo);
      rival = nuevo;
    }
    if (rival != null) {
      await pasos.mostrarRival(rival.monstruo.nombre, rival.meta, rival.fecha);
    }
    return DiaCaminata(estado, rival,
        derrotado: derrotado, rangos: rangos, escapado: escapado);
  }

  Future<List<MonstruoTier>> _premiar(
      SharedPreferences prefs, Usuario usuario, Monstruo m) async {
    final ids = {...?prefs.getStringList('caminados_$uid'), m.id};
    await prefs.setStringList('caminados_$uid', ids.toList());
    _otorgar('$_prefijo${m.id}');
    await _crecimiento.sumar(usuario, 1);
    try {
      final rangos = rangosCompletos(await monstruos(), await vencidos(), m);
      for (final t in rangos) {
        _otorgar('$_prefijoRango${t.toValue()}');
      }
      return rangos;
    } catch (e) {
      debugPrint('No se pudieron revisar los rangos: $e');
      return const [];
    }
  }
}
