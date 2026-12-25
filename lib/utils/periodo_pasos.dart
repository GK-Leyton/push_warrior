enum TipoPeriodo { dia, semana, mes, anio }

/// Un día, una semana (de lunes a domingo), un mes o un año, con sus pasos.
class PeriodoPasos {
  final TipoPeriodo tipo;
  final DateTime inicio;

  /// Pasos de cada día; null si ese día no hay registro o aún no llega.
  final List<int?> dias;

  const PeriodoPasos._(this.tipo, this.inicio, this.dias);

  /// [atras]: 0 es el periodo actual; 1, el anterior; etc.
  factory PeriodoPasos(
      TipoPeriodo tipo, DateTime hoy, int atras, Map<String, int> porDia) {
    final (inicio, fin) = switch (tipo) {
      TipoPeriodo.dia => (
          DateTime(hoy.year, hoy.month, hoy.day - atras),
          DateTime(hoy.year, hoy.month, hoy.day - atras + 1)
        ),
      TipoPeriodo.semana => (
          DateTime(hoy.year, hoy.month, hoy.day - hoy.weekday + 1 - 7 * atras),
          DateTime(hoy.year, hoy.month, hoy.day - hoy.weekday + 8 - 7 * atras)
        ),
      TipoPeriodo.mes => (
          DateTime(hoy.year, hoy.month - atras),
          DateTime(hoy.year, hoy.month - atras + 1)
        ),
      TipoPeriodo.anio => (
          DateTime(hoy.year - atras),
          DateTime(hoy.year - atras + 1)
        ),
    };
    final dias = <int?>[];
    // Sumando al día, y no 24 horas, no estorba el cambio de horario.
    for (var d = inicio; d.isBefore(fin); d = DateTime(d.year, d.month, d.day + 1)) {
      dias.add(porDia[clave(d)]);
    }
    return PeriodoPasos._(tipo, inicio, dias);
  }

  static String clave(DateTime d) =>
      '${d.year}-${'${d.month}'.padLeft(2, '0')}-${'${d.day}'.padLeft(2, '0')}';

  DateTime fecha(int i) => DateTime(inicio.year, inicio.month, inicio.day + i);

  int get total => dias.fold(0, (s, p) => s + (p ?? 0));
  int get conRegistro => dias.where((p) => p != null).length;
  int get promedio => conRegistro == 0 ? 0 : (total / conRegistro).round();

  static const _meses = [
    'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio',
    'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre', //
  ];
  static const _semana = [
    'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo', //
  ];

  /// 1 es lunes.
  static String diaSemana(int n) => _semana[n - 1];

  static String textoDia(DateTime d) =>
      '${_semana[d.weekday - 1]} ${d.day} de ${_meses[d.month - 1]}';

  /// Posición del día con más pasos, o null si no hay registros.
  int? get mejorDia {
    int? mejor;
    for (var i = 0; i < dias.length; i++) {
      final p = dias[i];
      if (p != null && p > 0 && (mejor == null || p > dias[mejor]!)) mejor = i;
    }
    return mejor;
  }

  static String nombreMes(int mes) => _mayuscula(_meses[mes - 1]);

  String titulo(DateTime hoy) {
    final fin = fecha(dias.length - 1);
    switch (tipo) {
      case TipoPeriodo.dia:
        return clave(inicio) == clave(hoy) ? 'Hoy' : _mayuscula(textoDia(inicio));
      case TipoPeriodo.semana:
        return inicio.month == fin.month
            ? '${inicio.day} al ${fin.day} de ${_meses[fin.month - 1]}'
            : '${inicio.day} de ${_meses[inicio.month - 1]} al '
                '${fin.day} de ${_meses[fin.month - 1]}';
      case TipoPeriodo.mes:
        return _mayuscula('${_meses[inicio.month - 1]} de ${inicio.year}');
      case TipoPeriodo.anio:
        return '${inicio.year}';
    }
  }

  static String _mayuscula(String s) => s[0].toUpperCase() + s.substring(1);
}
