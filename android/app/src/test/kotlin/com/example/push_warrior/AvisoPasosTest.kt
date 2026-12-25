package com.example.push_warrior

import org.junit.Assert.assertEquals
import org.junit.Test

class AvisoPasosTest {
    @Test
    fun muestraPasosSobreVida() {
        val a = AvisoPasos(1234, "Gólem", 8000, 170, 70.0)
        assertEquals("1.234/8.000", a.titulo)
        assertEquals("Gólem · 0,9 km · 30 kcal", a.texto)
        assertEquals("100/100.000", AvisoPasos(100, "Gólem", 100_000, 0, 0.0).titulo)
    }

    @Test
    fun sinAlturaNiPesoSoloNombraAlRival() {
        assertEquals("Gólem", AvisoPasos(10, "Gólem", 8000, 0, 0.0).texto)
    }

    @Test
    fun alVencerYSinRival() {
        assertEquals("¡Venciste a Gólem!", AvisoPasos(8001, "Gólem", 8000, 0, 0.0).texto)
        assertEquals("50 pasos", AvisoPasos(50, "", 0, 0, 0.0).titulo)
    }
}
