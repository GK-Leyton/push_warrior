package com.example.push_warrior

import android.Manifest
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.provider.Settings
import android.view.WindowManager
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodCall
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
    private var sonidos: Sonidos? = null
    private var esperaPermiso: MethodChannel.Result? = null

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        val mensajero = flutterEngine.dartExecutor.binaryMessenger
        MethodChannel(mensajero, "push_warrior/pantalla").setMethodCallHandler { call, result ->
            if (call.method == "mantenerEncendida") {
                val bandera = WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON
                if (call.arguments == true) window.addFlags(bandera) else window.clearFlags(bandera)
                result.success(null)
            } else {
                result.notImplemented()
            }
        }
        MethodChannel(mensajero, "push_warrior/pasos").setMethodCallHandler(::pasos)
        MethodChannel(mensajero, "push_warrior/sonidos").setMethodCallHandler { call, result ->
            val s = sonidos ?: Sonidos(applicationContext).also { sonidos = it }
            when (call.method) {
                "preparar" -> s.preparar(call.arguments())
                "tocar" -> s.tocar(call.argument<String>("nombre")!!, call.argument<Double>("volumen")!!.toFloat())
                else -> return@setMethodCallHandler result.notImplemented()
            }
            result.success(null)
        }
    }

    private fun pasos(call: MethodCall, result: MethodChannel.Result) {
        when (call.method) {
            "estado" -> {
                val c = PasosService.leer(this)
                c.pasarA(PasosService.hoy())
                result.success(
                    mapOf(
                        "sensor" to PasosService.haySensor(this),
                        "permiso" to PasosService.hayPermiso(this),
                        "encendido" to PasosService.encendido(this),
                        "fecha" to c.fecha,
                        "pasos" to c.pasos,
                        "historial" to c.historial.toMap(),
                        "altura" to PasosService.datos(this).getInt("altura", 0),
                        "peso" to PasosService.datos(this).getFloat("peso", 0f).toDouble(),
                    ),
                )
            }
            "permiso" -> pedirPermiso(result)
            // Por si Android lo cerró: abrir la app lo vuelve a levantar.
            "iniciar" -> result.success(PasosService.iniciar(this))
            "detener" -> {
                PasosService.detener(this)
                result.success(null)
            }
            "rival" -> {
                PasosService.datos(this).edit()
                    .putString("rival", call.argument<String>("nombre") ?: "")
                    .putString("rival_fecha", call.argument<String>("fecha") ?: "")
                    .putInt("meta", call.argument<Int>("meta") ?: 0)
                    .apply()
                PasosService.activo?.mostrar()
                result.success(null)
            }
            "cuerpo" -> {
                PasosService.datos(this).edit()
                    .putInt("altura", call.argument<Int>("altura") ?: 0)
                    .putFloat("peso", (call.argument<Double>("peso") ?: 0.0).toFloat())
                    .apply()
                PasosService.activo?.mostrar()
                result.success(null)
            }
            "ajustes" -> {
                startActivity(
                    Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", packageName, null)),
                )
                result.success(null)
            }
            else -> result.notImplemented()
        }
    }

    override fun onDestroy() {
        sonidos?.liberar()
        sonidos = null
        super.onDestroy()
    }

    private fun pedirPermiso(result: MethodChannel.Result) {
        val faltan = buildList {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) add(Manifest.permission.ACTIVITY_RECOGNITION)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) add(Manifest.permission.POST_NOTIFICATIONS)
        }
        if (faltan.isEmpty()) {
            result.success(true)
            return
        }
        esperaPermiso?.success(PasosService.hayPermiso(this))
        esperaPermiso = result
        requestPermissions(faltan.toTypedArray(), PERMISO_PASOS)
    }

    override fun onRequestPermissionsResult(codigo: Int, permisos: Array<String>, respuestas: IntArray) {
        super.onRequestPermissionsResult(codigo, permisos, respuestas)
        if (codigo != PERMISO_PASOS) return
        esperaPermiso?.success(PasosService.hayPermiso(this))
        esperaPermiso = null
    }

    private companion object {
        const val PERMISO_PASOS = 7301
    }
}
