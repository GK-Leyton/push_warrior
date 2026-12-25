import 'periodo_pasos.dart';

/// Cómo quedó un día frente al objetivo.
enum EstadoDia {
  cumplido,

  /// Al menos la mitad: no suma, pero cuida la racha.
  casi,

  /// No se cumplió y un día de descanso cuidó la racha.
  descanso,
  noCumplido,

  /// El contador no estaba encendido: no cuenta ni a favor ni en contra.
  sinRegistro,

  /// Hoy, mientras no se cumpla: todavía hay tiempo.
  enCurso,
  futuro,
}

/// Objetivo diario de pasos y desde qué día rige cada valor. Así, cambiarlo no
/// altera los días que ya pasaron.
class Objetivos {
  /// Fecha AAAA-MM-DD → pasos.
  final Map<String, int> cambios;
  const Objetivos([this.cambios = const {}]);

  static const minimo = 1000, maximo = 30000, paso = 500;

  bool get vacio => cambios.isEmpty;

  /// El que rige el día [fecha]. Los días anteriores al primer objetivo se
  /// miden con ese primero, para que lo ya caminado también cuente.
  int? para(String fecha) {
    if (vacio) return null;
    final fechas = cambios.keys.toList()..sort();
    return cambios[fechas.lastWhere(
      (f) => f.compareTo(fecha) <= 0,
      orElse: () => fechas.first,
    )];
  }

  /// El último elegido, aunque empiece mañana.
  int? get elegido =>
      vacio ? null : cambios[cambios.keys.reduce((a, b) => a.compareTo(b) > 0 ? a : b)];

  /// Bajarlo vale desde hoy; subirlo, desde mañana, para no quitar un día que
  /// quizá ya se cumplió.
  Objetivos cambiar(String hoy, int meta) {
    final actual = para(hoy);
    final d = DateTime.parse(hoy);
    final desde = actual == null || meta <= actual
        ? hoy
        : PeriodoPasos.clave(DateTime(d.year, d.month, d.day + 1));
    return Objetivos({
      for (final c in cambios.entries)
        if (c.key.compareTo(hoy) <= 0) c.key: c.value,
      desde: meta,
    });
  }

  /// Un poco por encima de lo que ya se camina: alcanzable casi todos los días.
  static int sugerido(Map<String, int> porDia, String hoy) {
    final fechas = porDia.keys.where((f) => f.compareTo(hoy) < 0).toList()..sort();
    final ultimos = fechas.reversed.take(14).toList();
    if (ultimos.length < 3) return 5000;
    final media =
        ultimos.fold(0, (s, f) => s + porDia[f]!) / ultimos.length * 1.05;
    return ((media / paso).round() * paso).clamp(2000, 15000);
  }
}

/// Racha de días cumplidos pensada para no desanimar: un mal día no la borra.
class RachaPasos {
  final int actual;
  final int mejor;
  final int descansos;

  /// Días cumplidos que faltan para ganar otro descanso; 0 si ya están todos.
  final int paraDescanso;
  final Map<String, EstadoDia> dias;

  const RachaPasos._(
    this.actual,
    this.mejor,
    this.descansos,
    this.paraDescanso,
    this.dias,
  );

  static const maxDescansos = 3, cadaDescanso = 5;

  factory RachaPasos(Map<String, int> porDia, String hoy, Objetivos o) {
    var actual = 0, mejor = 0, descansos = 1, sumados = 0;
    final dias = <String, EstadoDia>{};
    if (!o.vacio && porDia.isNotEmpty) {
      final primero = porDia.keys.reduce((a, b) => a.compareTo(b) < 0 ? a : b);
      var d = DateTime.parse(primero);
      for (
        var f = primero;
        f.compareTo(hoy) <= 0;
        d = DateTime(d.year, d.month, d.day + 1), f = PeriodoPasos.clave(d)
      ) {
        final pasos = porDia[f];
        final meta = o.para(f)!;
        if (pasos != null && pasos >= meta) {
          dias[f] = EstadoDia.cumplido;
          actual++;
          if (actual > mejor) mejor = actual;
          if (descansos < maxDescansos && ++sumados == cadaDescanso) {
            descansos++;
            sumados = 0;
          }
        } else if (f == hoy) {
          dias[f] = EstadoDia.enCurso;
        } else if (pasos == null) {
          dias[f] = EstadoDia.sinRegistro;
        } else if (pasos * 2 >= meta) {
          dias[f] = EstadoDia.casi;
        } else if (actual > 0 && descansos > 0) {
          dias[f] = EstadoDia.descanso;
          descansos--;
        } else {
          dias[f] = EstadoDia.noCumplido;
          actual ~/= 2;
        }
      }
    }
    return RachaPasos._(
      actual,
      mejor,
      descansos,
      descansos == maxDescansos ? 0 : cadaDescanso - sumados,
      dias,
    );
  }

  EstadoDia estado(String fecha, String hoy) =>
      dias[fecha] ??
      (fecha.compareTo(hoy) > 0 ? EstadoDia.futuro : EstadoDia.sinRegistro);

  static String texto(int n) => n == 1 ? '1 día' : '$n días';

  /// Frase para la tarjeta: siempre señala lo que se puede hacer hoy.
  String animo(int pasos, int meta) {
    if (pasos >= meta) {
      return actual == mejor && actual > 1
          ? '¡Objetivo cumplido! Es tu mejor racha.'
          : '¡Objetivo cumplido! Vas ${texto(actual)}.';
    }
    if (pasos * 2 >= meta) {
      return 'Tu racha ya está a salvo por hoy. Cumple y la subes.';
    }
    if (actual == 0) {
      return mejor == 0
          ? 'Cumple hoy y empieza tu racha.'
          : 'Hoy es buen día para volver. Ya llegaste a ${texto(mejor)}.';
    }
    if (descansos > 0) return 'Si hoy no puedes, un descanso cuida tu racha.';
    return 'Con llegar a la mitad ya cuidas tu racha.';
  }
}
