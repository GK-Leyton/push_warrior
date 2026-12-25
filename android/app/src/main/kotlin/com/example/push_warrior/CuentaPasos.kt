package com.example.push_warrior

/**
 * Convierte el contador del sensor (pasos desde que se encendió el teléfono) en
 * pasos por día. No depende de Android para poder probarse.
 *
 * [fecha] es el día en formato AAAA-MM-DD; [minutos], los transcurridos hoy.
 */
class CuentaPasos(
    var fecha: String = "",
    var pasos: Int = 0,
    var ultimo: Long = -1L,
    val historial: MutableMap<String, Int> = mutableMapOf(),
) {
    /** Cierra el día anterior si ya cambió la fecha. */
    fun pasarA(hoy: String) {
        if (hoy == fecha) return
        if (fecha.isNotEmpty()) historial[fecha] = pasos
        while (historial.size > DIAS) historial.remove(historial.keys.min())
        fecha = hoy
        pasos = historial.remove(hoy) ?: 0
    }

    fun registrar(contador: Long, hoy: String, minutos: Int) {
        val cambio = hoy != fecha
        pasarA(hoy)
        // La primera lectura solo sirve de punto de partida.
        if (ultimo < 0) {
            ultimo = contador
            return
        }
        // Si baja, el teléfono se reinició y el sensor volvió a empezar.
        var nuevos = if (contador < ultimo) contador else contador - ultimo
        ultimo = contador
        // Si el servicio estuvo apagado desde ayer, no se sabe qué día se dieron
        // esos pasos: se aceptan solo los que caben en lo que va de hoy.
        if (cambio) nuevos = minOf(nuevos, minutos.toLong() * PASOS_POR_MINUTO)
        pasos += nuevos.toInt()
    }

    companion object {
        const val DIAS = 1100 // tres años, para comparar uno con otro
        const val PASOS_POR_MINUTO = 180
    }
}
