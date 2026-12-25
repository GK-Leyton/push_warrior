import 'dart:async';

import 'package:just_audio/just_audio.dart';

import '../../services/cache_medios.dart';

/// Reproductor de música adaptativa por capas (vertical layering).
///
/// Recibe la URL de la capa BASE (`.../musica/<familia>_base.wav`) y deriva las
/// otras dos (`_intensidad`, `_climax`) por convención de nombre. Reproduce las
/// tres en loop sincronizado y cruza sus volúmenes con un fade suave según la
/// intensidad del combate (vida del monstruo y del jugador):
///
///   nivel 0 → solo BASE
///   nivel 1 → BASE + INTENSIDAD
///   nivel 2 → BASE + INTENSIDAD + CLÍMAX
///
/// Si las capas no cargan (una familia sin stems), cae a reproducir la base
/// como pista plana.
class MusicaCombateController {
  // Umbrales de intensidad (afinables).
  static const double _monstruoIntensidad = 0.60;
  static const double _monstruoClimax = 0.25;
  static const double _jugadorIntensidad = 0.50;
  static const double _jugadorClimax = 0.25;
  static const double _volCapa = 0.9; // volumen de capa activa

  // base, intensidad, climax
  final List<AudioPlayer> _players =
      List.generate(3, (_) => AudioPlayer());
  final List<double> _volActual = [0, 0, 0];
  final List<double> _volObjetivo = [0, 0, 0];

  bool _capasOk = false;
  int _nivelActual = -1;
  Timer? _fade;

  /// Carga las 3 capas a partir de la URL base. No empieza a sonar.
  Future<void> cargar(String urlBase) async {
    final urlInt = urlBase.replaceAll('_base.wav', '_intensidad.wav');
    final urlCli = urlBase.replaceAll('_base.wav', '_climax.wav');
    try {
      // Sin el sufijo, las tres "capas" serían la misma pista sonando encima.
      if (urlInt == urlBase) throw const FormatException('pista sin capas');
      await Future.wait([
        _poner(_players[0], urlBase),
        _poner(_players[1], urlInt),
        _poner(_players[2], urlCli),
      ]);
      for (final p in _players) {
        await p.setLoopMode(LoopMode.one);
      }
      _volActual[0] = 1.0; // la base arranca a tope
      _players[0].setVolume(1.0);
      _players[1].setVolume(0);
      _players[2].setVolume(0);
      _capasOk = true;
    } catch (_) {
      // Fallback: solo la base como pista plana (sin layering).
      _capasOk = false;
      try {
        await _poner(_players[0], urlBase);
        await _players[0].setLoopMode(LoopMode.one);
        _players[0].setVolume(1.0);
      } catch (_) {}
    }
  }

  /// Usa la copia guardada en el celular; si no se puede guardar, la de internet.
  Future<void> _poner(AudioPlayer p, String url) async {
    final archivo = await CacheMedios.instancia.archivo(url);
    archivo == null ? await p.setUrl(url) : await p.setFilePath(archivo.path);
  }

  /// Inicia la reproducción (las capas arrancan lo más juntas posible).
  /// `play()` NO se await: en just_audio su Future solo completa cuando la
  /// reproducción se detiene. Se dispara y se sigue.
  void iniciar() {
    try {
      final activos = _capasOk ? _players : [_players[0]];
      for (final p in activos) {
        p.play();
      }
    } catch (_) {
      // La música no debe tumbar el combate.
    }
  }

  /// Recalcula qué capas suenan según la vida del monstruo y del jugador.
  /// Llamar en cada cambio del combate; solo hace algo si cambia el nivel.
  void actualizarIntensidad(double fraccionVidaMonstruo, double fraccionVidaJugador) {
    if (!_capasOk) return;
    final nivel = (fraccionVidaMonstruo <= _monstruoClimax ||
            fraccionVidaJugador < _jugadorClimax)
        ? 2
        : (fraccionVidaMonstruo <= _monstruoIntensidad ||
                fraccionVidaJugador < _jugadorIntensidad)
            ? 1
            : 0;
    if (nivel == _nivelActual) return;
    _nivelActual = nivel;
    _volObjetivo[0] = 1.0;
    _volObjetivo[1] = nivel >= 1 ? _volCapa : 0.0;
    _volObjetivo[2] = nivel >= 2 ? _volCapa : 0.0;
    _arrancarFade();
  }

  void _arrancarFade() {
    _fade ??= Timer.periodic(const Duration(milliseconds: 50), (_) {
      var seguir = false;
      for (var i = 0; i < 3; i++) {
        final d = _volObjetivo[i] - _volActual[i];
        if (d.abs() < 0.05) {
          _volActual[i] = _volObjetivo[i];
        } else {
          _volActual[i] += d.sign * 0.05;
          seguir = true;
        }
        _players[i].setVolume(_volActual[i].clamp(0.0, 1.0));
      }
      if (!seguir) {
        _fade?.cancel();
        _fade = null;
      }
    });
  }

  Future<void> pausar() async {
    await Future.wait(_players.map((p) => p.pause()));
  }

  Future<void> reanudar() async {
    final activos = _capasOk ? _players : [_players[0]];
    await Future.wait(activos.map((p) => p.play()));
  }

  Future<void> detener() async {
    _fade?.cancel();
    _fade = null;
    await Future.wait(_players.map((p) => p.stop()));
  }

  void dispose() {
    _fade?.cancel();
    for (final p in _players) {
      p.dispose();
    }
  }
}
