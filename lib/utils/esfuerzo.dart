/// Altura y peso del jugador, para estimar distancia y calorías.
///
/// Mismas fórmulas que Esfuerzo.kt (la notificación): si cambia una, cambia la
/// otra.
class Cuerpo {
  final int alturaCm;
  final double pesoKg;

  const Cuerpo(this.alturaCm, this.pesoKg);

  static const alturaMin = 100, alturaMax = 230;
  static const pesoMin = 25, pesoMax = 300;

  /// Largo del paso al caminar, como fracción de la altura.
  static const _paso = 0.414;

  /// Kilocalorías por kilo y kilómetro que añade caminar en llano, sin contar
  /// las que el cuerpo gasta en reposo.
  static const _kcal = 0.5;

  double km(int pasos) => pasos * alturaCm * _paso / 100000;
  double kcal(int pasos) => km(pasos) * pesoKg * _kcal;
}

/// 12345 → 12.345
String miles(int n) =>
    n.toString().replaceAllMapped(RegExp(r'\B(?=(\d{3})+$)'), (_) => '.');

/// 7.038 → 7,04; a partir de 100, sin decimales.
String textoKm(double km) => km >= 100
    ? miles(km.round())
    : km.toStringAsFixed(km >= 10 ? 1 : 2).replaceAll('.', ',');
