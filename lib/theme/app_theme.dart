import 'package:flutter/material.dart';

/// Identidad visual del juego: paleta CLARA y fresca centrada en verde
/// **celadón**. Base luminosa (verde-crema) con texto oscuro, celadón/mint como
/// acentos protagonistas, turquesa frío, miel SOLO para monedas/recompensas y
/// coral para peligro. Pensada para sentirse divertida y explorable.
///
/// Única fuente de verdad de colores, gradientes, radios y espaciados; las
/// pantallas no deben hardcodear colores de marca ni de texto.
class AppTheme {
  AppTheme._();

  // ── Paleta ────────────────────────────────────────────────────────────────
  /// Fondo global: verde-crema muy claro.
  static const Color fondo = Color(0xFFEFF5F1);

  /// Superficie de tarjetas / inputs / navbar (blanco puro).
  static const Color superficie = Color(0xFFFFFFFF);

  /// Superficie tintada (chips, zonas elevadas, fondos sutiles): verde muy claro.
  static const Color superficieAlta = Color(0xFFE3EFE7);

  /// Color de marca PRINCIPAL: teal-verde vibrante. Botones, foco, indicadores.
  /// Suficientemente oscuro para texto BLANCO encima (botones).
  static const Color primario = Color(0xFF16A085);

  /// Celadón: el acento fresco protagonista para RELLENOS y realces (nodos,
  /// chips, bordes activos, halos). En texto/íconos finos usa [primario]/[jade].
  static const Color celadon = Color(0xFF8FD3A6);

  /// Sage oscuro: texto secundario, subtítulos y bordes sutiles (legible sobre
  /// fondo claro, a diferencia de un gris pálido).
  static const Color jade = Color(0xFF5C726A);

  /// Texto PRINCIPAL (verde-grafito oscuro).
  static const Color texto = Color(0xFF16241E);

  /// Turquesa fresco: acento frío secundario / sensación de "poder".
  static const Color teal = Color(0xFF14A8A0);

  /// Miel cálido: SOLO para monedas y recompensas (contraste cálido vs verdes).
  static const Color acento = Color(0xFFE8A23C);

  /// Verde fresco de éxito/victoria.
  static const Color exito = Color(0xFF2FAE6B);

  /// Coral de peligro/derrota.
  static const Color peligro = Color(0xFFE5544B);

  // ── Radios y espaciado (escala consistente, generosa = aireada) ────────────
  static const double radio = 16;
  static const double radioGrande = 22;
  static const double espacio = 16;
  static const double espacioGrande = 24;

  // ── Gradientes ─────────────────────────────────────────────────────────────
  /// Cabeceras y tarjetas hero: teal profundo → teal-verde → mint. Pensado para
  /// llevar texto BLANCO encima (los tres tonos son lo bastante saturados).
  static const LinearGradient gradienteHeroe = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0xFF0C8F77), Color(0xFF16A085), Color(0xFF45C29C)],
  );

  /// Fondo sutil para pantallas completas (login, splash): claro con tinte verde.
  /// Lleva texto OSCURO encima.
  static const LinearGradient gradienteFondo = LinearGradient(
    begin: Alignment.topCenter,
    end: Alignment.bottomCenter,
    colors: [Color(0xFFF3F9F4), Color(0xFFE3EFE7)],
  );

  /// Velo celadón muy sutil para superponer y dar frescura.
  static LinearGradient get veloCeladon => LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: [
          celadon.withValues(alpha: 0.14),
          celadon.withValues(alpha: 0.0),
        ],
      );

  static ThemeData get tema {
    final scheme = ColorScheme.fromSeed(
      seedColor: primario,
      brightness: Brightness.light,
    ).copyWith(
      surface: superficie,
      onSurface: texto,
      primary: primario,
      onPrimary: Colors.white,
      secondary: teal,
      onSecondary: Colors.white,
      tertiary: celadon,
      error: peligro,
      onError: Colors.white,
    );

    return ThemeData(
      useMaterial3: true,
      colorScheme: scheme,
      scaffoldBackgroundColor: fondo,
      appBarTheme: const AppBarTheme(
        backgroundColor: Colors.transparent,
        elevation: 0,
        centerTitle: true,
        foregroundColor: texto,
        titleTextStyle: TextStyle(
          fontSize: 18,
          fontWeight: FontWeight.bold,
          color: texto,
          letterSpacing: 0.8,
        ),
      ),
      cardColor: superficie,
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: superficieAlta,
        contentPadding: const EdgeInsets.symmetric(horizontal: 18, vertical: 16),
        hintStyle: TextStyle(color: jade.withValues(alpha: 0.7)),
        labelStyle: TextStyle(color: jade),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(radio),
          borderSide: BorderSide.none,
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(radio),
          borderSide: BorderSide(color: jade.withValues(alpha: 0.20), width: 1),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(radio),
          borderSide: const BorderSide(color: primario, width: 2),
        ),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          backgroundColor: primario,
          foregroundColor: Colors.white,
          padding: const EdgeInsets.symmetric(vertical: 17, horizontal: 24),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(radio),
          ),
          textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          padding: const EdgeInsets.symmetric(vertical: 15, horizontal: 22),
          side: BorderSide(color: primario.withValues(alpha: 0.55), width: 1.4),
          foregroundColor: primario,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(radio),
          ),
        ),
      ),
      textButtonTheme: TextButtonThemeData(
        style: TextButton.styleFrom(foregroundColor: primario),
      ),
      navigationBarTheme: NavigationBarThemeData(
        backgroundColor: superficie,
        elevation: 3,
        indicatorColor: celadon.withValues(alpha: 0.40),
        labelTextStyle: WidgetStateProperty.all(
          const TextStyle(
              fontSize: 12, fontWeight: FontWeight.w600, color: texto),
        ),
        iconTheme: WidgetStateProperty.resolveWith(
          (states) => IconThemeData(
            color: states.contains(WidgetState.selected) ? primario : jade,
          ),
        ),
      ),
      dividerTheme: DividerThemeData(
        color: jade.withValues(alpha: 0.18),
        thickness: 1,
      ),
      chipTheme: ChipThemeData(
        backgroundColor: superficieAlta,
        labelStyle: const TextStyle(color: texto),
        side: BorderSide(color: jade.withValues(alpha: 0.18)),
      ),
      snackBarTheme: SnackBarThemeData(
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(radio),
        ),
      ),
    );
  }
}
