package com.example.push_warrior

import android.view.WindowManager
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "push_warrior/pantalla")
            .setMethodCallHandler { call, result ->
                if (call.method == "mantenerEncendida") {
                    val bandera = WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON
                    if (call.arguments == true) window.addFlags(bandera) else window.clearFlags(bandera)
                    result.success(null)
                } else {
                    result.notImplemented()
                }
            }
    }
}
