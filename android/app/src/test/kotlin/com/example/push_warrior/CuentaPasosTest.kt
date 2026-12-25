package com.example.push_warrior

import org.junit.Assert.assertEquals
import org.junit.Test

class CuentaPasosTest {
    private val hoy = "2026-12-24"
    private val manana = "2026-12-25"

    @Test
    fun laPrimeraLecturaNoRegalaPasos() {
        val c = CuentaPasos()
        c.registrar(50_000, hoy, 600)
        assertEquals(0, c.pasos)
        c.registrar(50_120, hoy, 601)
        assertEquals(120, c.pasos)
    }

    @Test
    fun sobreviveAlReinicioDelTelefono() {
        val c = CuentaPasos(hoy, 4000, 90_000)
        c.registrar(35, hoy, 700)
        assertEquals(4035, c.pasos)
    }

    @Test
    fun recuperaLoCaminadoConElServicioCerradoElMismoDia() {
        val c = CuentaPasos(hoy, 1000, 5000)
        c.registrar(7500, hoy, 800)
        assertEquals(3500, c.pasos)
    }

    @Test
    fun alCambiarDeDiaGuardaElAnteriorYEmpiezaDeCero() {
        val c = CuentaPasos(hoy, 8000, 20_000)
        c.registrar(20_010, manana, 420)
        assertEquals(10, c.pasos)
        assertEquals(8000, c.historial[hoy])
    }

    @Test
    fun noRegalaPasosDeDiasAnteriores() {
        val c = CuentaPasos("2026-12-20", 100, 0)
        c.registrar(40_000, hoy, 10)
        assertEquals(1800, c.pasos)
    }

    @Test
    fun conservaSoloLosUltimosDias() {
        val c = CuentaPasos()
        for (d in 0 until CuentaPasos.DIAS + 50) c.pasarA("%04d-%02d-%02d".format(2026 + d / 336, 1 + d / 28 % 12, 1 + d % 28))
        assertEquals(CuentaPasos.DIAS, c.historial.size)
    }

    // Los mismos números que test/resumen_pasos_test.dart.
    @Test
    fun estimaDistanciaYCalorias() {
        assertEquals(7.038, Esfuerzo.km(10_000, 170), 0.0001)
        assertEquals(246.33, Esfuerzo.kcal(10_000, 170, 70.0), 0.01)
    }
}
