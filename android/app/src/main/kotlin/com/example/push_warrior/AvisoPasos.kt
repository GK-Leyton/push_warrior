package com.example.push_warrior

import java.text.NumberFormat
import java.util.Locale
import kotlin.math.roundToInt

/**
 * Lo que dice la notificación permanente, para leerlo de un vistazo:
 * "1.234/8.000" (pasos / vida del rival) y debajo "Rival · 0,9 km · 45 kcal".
 */
class AvisoPasos(
    private val pasos: Int,
    private val rival: String,
    private val vida: Int,
    private val altura: Int,
    private val peso: Double,
) {
    private val hayRival = rival.isNotEmpty() && vida > 0

    val titulo: String get() = if (hayRival) "${miles(pasos)}/${miles(vida)}" else "${miles(pasos)} pasos"

    val texto: String
        get() = listOfNotNull(
            when {
                !hayRival -> "Abre la app: hay nuevo rival"
                pasos >= vida -> "¡Venciste a $rival!"
                else -> rival
            },
            if (altura > 0 && peso > 0) "${km()} km" else null,
            if (altura > 0 && peso > 0) "${miles(Esfuerzo.kcal(pasos, altura, peso).roundToInt())} kcal" else null,
        ).joinToString(" · ")

    private fun km() = String.format(ES, "%.1f", Esfuerzo.km(pasos, altura))

    private fun miles(n: Int) = NumberFormat.getIntegerInstance(ES).format(n)

    private companion object {
        val ES = Locale("es", "CO")
    }
}
