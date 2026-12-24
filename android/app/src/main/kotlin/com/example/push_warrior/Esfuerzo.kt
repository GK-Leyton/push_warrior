package com.example.push_warrior

/**
 * Estimación por altura y peso. Mismas fórmulas que lib/utils/esfuerzo.dart:
 * si cambia una, cambia la otra.
 */
object Esfuerzo {
    /** Largo del paso al caminar, como fracción de la altura. */
    private const val PASO = 0.414

    /** Kilocalorías por kilo y kilómetro que añade caminar en llano. */
    private const val KCAL = 0.5

    fun km(pasos: Int, alturaCm: Int): Double = pasos * alturaCm * PASO / 100_000

    fun kcal(pasos: Int, alturaCm: Int, pesoKg: Double): Double = km(pasos, alturaCm) * pesoKg * KCAL
}
