package com.example.push_warrior

import android.Manifest
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.content.pm.PackageManager
import android.content.pm.ServiceInfo
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import android.os.Build
import android.os.IBinder
import android.util.Log
import org.json.JSONObject
import java.text.NumberFormat
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Date
import java.util.Locale
import kotlin.math.roundToInt

/** Cuenta los pasos del día y los muestra en una notificación permanente. */
class PasosService : Service(), SensorEventListener {
    private lateinit var cuenta: CuentaPasos
    private var ultimaVista = 0L
    private var pasosVistos = -1

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        activo = this
        cuenta = leer(this)
        cuenta.pasarA(hoy())
        val sensores = getSystemService(SENSOR_SERVICE) as SensorManager
        sensores.getDefaultSensor(Sensor.TYPE_STEP_COUNTER)?.let {
            sensores.registerListener(this, it, SensorManager.SENSOR_DELAY_NORMAL)
        }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        try {
            val aviso = notificacion()
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
                startForeground(ID, aviso, ServiceInfo.FOREGROUND_SERVICE_TYPE_HEALTH)
            } else {
                startForeground(ID, aviso)
            }
        } catch (e: Exception) {
            // Sin permiso de actividad física, Android no deja mantenerlo.
            Log.w("PasosService", "No se pudo iniciar: ${e.message}")
            stopSelf()
            return START_NOT_STICKY
        }
        return START_STICKY
    }

    override fun onDestroy() {
        (getSystemService(SENSOR_SERVICE) as SensorManager).unregisterListener(this)
        guardar(this, cuenta)
        activo = null
        super.onDestroy()
    }

    override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) {}

    override fun onSensorChanged(evento: SensorEvent) {
        val c = Calendar.getInstance()
        val minutos = c.get(Calendar.HOUR_OF_DAY) * 60 + c.get(Calendar.MINUTE)
        cuenta.registrar(evento.values[0].toLong(), hoy(), minutos)
        guardar(this, cuenta)
        revisarVictoria()
        // La notificación no necesita cambiar con cada paso.
        val ahora = System.currentTimeMillis()
        if (ahora - ultimaVista > 3000 || cuenta.pasos - pasosVistos > 20) mostrar()
    }

    fun mostrar() {
        ultimaVista = System.currentTimeMillis()
        pasosVistos = cuenta.pasos
        avisos().notify(ID, notificacion())
    }

    private fun avisos() = getSystemService(NOTIFICATION_SERVICE) as NotificationManager

    private fun revisarVictoria() {
        val p = datos(this)
        val meta = p.getInt("meta", 0)
        if (p.getString("rival_fecha", "") != cuenta.fecha || meta <= 0 || cuenta.pasos < meta) return
        if (p.getString("avisado", "") == cuenta.fecha) return
        p.edit().putString("avisado", cuenta.fecha).apply()
        canal(CANAL_VICTORIA, "Victorias caminando", NotificationManager.IMPORTANCE_DEFAULT)
        avisos().notify(
            ID + 1,
            constructor(CANAL_VICTORIA)
                .setContentTitle("¡Venciste a ${p.getString("rival", "tu rival")}!")
                .setContentText("Abre Push Warrior para recibir tu logro.")
                .setAutoCancel(true)
                .build(),
        )
        mostrar()
    }

    private fun notificacion(): Notification {
        canal(CANAL, "Contador de pasos", NotificationManager.IMPORTANCE_LOW)
        val p = datos(this)
        val meta = p.getInt("meta", 0)
        val rival = p.getString("rival", "") ?: ""
        val n = constructor(CANAL)
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .setShowWhen(false)
        if (rival.isEmpty() || meta <= 0 || p.getString("rival_fecha", "") != cuenta.fecha) {
            n.setContentTitle("${miles(cuenta.pasos)} pasos hoy")
            detalle(n, "Un nuevo rival te espera: abre Push Warrior.")
        } else if (cuenta.pasos >= meta) {
            n.setContentTitle("${miles(cuenta.pasos)} pasos hoy")
            detalle(n, "Venciste a $rival. ¡Bien hecho!")
        } else {
            n.setContentTitle("${miles(cuenta.pasos)} de ${miles(meta)} pasos")
                .setProgress(meta, cuenta.pasos, false)
            detalle(n, "A $rival le quedan ${miles(meta - cuenta.pasos)} de vida.")
        }
        return n.build()
    }

    /** Distancia y calorías si se conocen la altura y el peso, y luego [frase]. */
    private fun detalle(n: Notification.Builder, frase: String) {
        val p = datos(this)
        val altura = p.getInt("altura", 0)
        val peso = p.getFloat("peso", 0f).toDouble()
        val texto = if (altura > 0 && peso > 0) {
            val km = String.format(Locale("es", "CO"), "%.2f", Esfuerzo.km(cuenta.pasos, altura))
            val kcal = Esfuerzo.kcal(cuenta.pasos, altura, peso).roundToInt()
            "$km km · ${miles(kcal)} kcal · $frase"
        } else {
            frase
        }
        n.setContentText(texto)
    }

    @Suppress("DEPRECATION")
    private fun constructor(canal: String): Notification.Builder {
        val abrir = PendingIntent.getActivity(
            this, 0,
            Intent(this, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT,
        )
        val n = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Notification.Builder(this, canal)
        } else {
            Notification.Builder(this)
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            n.setForegroundServiceBehavior(Notification.FOREGROUND_SERVICE_IMMEDIATE)
        }
        return n.setSmallIcon(R.drawable.ic_pasos).setColor(0xFF16A085.toInt()).setContentIntent(abrir)
    }

    private fun canal(id: String, nombre: String, importancia: Int) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        avisos().createNotificationChannel(
            NotificationChannel(id, nombre, importancia).apply { setShowBadge(false) },
        )
    }

    companion object {
        private const val ID = 4100
        private const val CANAL = "pasos"
        private const val CANAL_VICTORIA = "victorias"
        var activo: PasosService? = null
            private set

        fun datos(c: Context): SharedPreferences = c.getSharedPreferences("pasos", Context.MODE_PRIVATE)

        fun hoy(): String = SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Date())

        private fun miles(n: Int) = NumberFormat.getIntegerInstance(Locale("es", "CO")).format(n)

        fun leer(c: Context): CuentaPasos {
            val p = datos(c)
            val h = mutableMapOf<String, Int>()
            try {
                val j = JSONObject(p.getString("historial", "{}") ?: "{}")
                for (k in j.keys()) h[k] = j.getInt(k)
            } catch (_: Exception) {
            }
            return CuentaPasos(p.getString("fecha", "") ?: "", p.getInt("pasos", 0), p.getLong("ultimo", -1L), h)
        }

        private fun guardar(c: Context, x: CuentaPasos) {
            val e = datos(c).edit()
            // El historial solo cambia al empezar otro día.
            if (datos(c).getString("fecha", "") != x.fecha) {
                e.putString("historial", JSONObject(x.historial as Map<*, *>).toString())
            }
            e.putString("fecha", x.fecha)
                .putInt("pasos", x.pasos)
                .putLong("ultimo", x.ultimo)
                .apply()
        }

        fun haySensor(c: Context) =
            c.packageManager.hasSystemFeature(PackageManager.FEATURE_SENSOR_STEP_COUNTER)

        fun hayPermiso(c: Context) = Build.VERSION.SDK_INT < Build.VERSION_CODES.Q ||
            c.checkSelfPermission(Manifest.permission.ACTIVITY_RECOGNITION) == PackageManager.PERMISSION_GRANTED

        fun encendido(c: Context) = datos(c).getBoolean("encendido", false)

        /** Devuelve false si Android no lo permitió. */
        fun iniciar(c: Context): Boolean {
            if (!haySensor(c) || !hayPermiso(c)) return false
            datos(c).edit().putBoolean("encendido", true).apply()
            val i = Intent(c, PasosService::class.java)
            return try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) c.startForegroundService(i) else c.startService(i)
                true
            } catch (e: Exception) {
                Log.w("PasosService", "No se pudo iniciar: ${e.message}")
                false
            }
        }

        fun detener(c: Context) {
            // Al volver a encenderlo se parte de cero: lo caminado con el
            // contador apagado no cuenta.
            datos(c).edit().putBoolean("encendido", false).putLong("ultimo", -1L).apply()
            activo?.cuenta?.ultimo = -1L
            c.stopService(Intent(c, PasosService::class.java))
        }
    }
}

/** Vuelve a contar después de reiniciar el teléfono o actualizar la app. */
class PasosReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Intent.ACTION_BOOT_COMPLETED &&
            intent.action != Intent.ACTION_MY_PACKAGE_REPLACED
        ) return
        if (PasosService.encendido(context)) PasosService.iniciar(context)
    }
}
