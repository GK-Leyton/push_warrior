package com.example.push_warrior

import android.content.Context
import android.media.AudioAttributes
import android.media.SoundPool
import android.util.Log
import io.flutter.FlutterInjector

/** Efectos cortos del combate, ya decodificados en memoria: suenan sin retraso y encima de la música. */
class Sonidos(private val contexto: Context) {
    private val pool = SoundPool.Builder()
        .setMaxStreams(6)
        .setAudioAttributes(
            AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_GAME)
                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                .build(),
        )
        .build()
        .apply {
            setOnLoadCompleteListener { _, id, estado -> if (estado != 0) Log.w("Sonidos", "no carga el efecto $id") }
        }
    private val ids = HashMap<String, Int>()

    fun preparar(nombres: List<String>?) {
        val cargador = FlutterInjector.instance().flutterLoader()
        for (n in nombres.orEmpty()) {
            if (n in ids) continue
            contexto.assets.openFd(cargador.getLookupKeyForAsset("assets/sonidos/$n.ogg")).use { ids[n] = pool.load(it, 1) }
        }
    }

    fun tocar(nombre: String, volumen: Float) {
        ids[nombre]?.let { pool.play(it, volumen, volumen, 1, 0, 1f) }
    }

    fun liberar() = pool.release()
}
