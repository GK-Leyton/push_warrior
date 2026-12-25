import 'dart:io';

import 'package:camera/camera.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:google_mlkit_pose_detection/google_mlkit_pose_detection.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../../game/ejercicios/ejercicio.dart';
import '../../../game/ejercicios/pose_utils.dart';
import '../../../services/pantalla_service.dart';
import '../../../theme/app_theme.dart';
import 'espejo_batalla.dart';

/// Cámara + ML Kit encapsulados: detecta poses, se las pasa al [ejercicio]
/// activo y notifica cada repetición completada vía [onRep].
///
/// Soporta cámara frontal y trasera (botón para voltear, preferencia
/// persistida), calcula la rotación real del sensor para ML Kit y muestra
/// una barra de progreso del movimiento para que el jugador vea en vivo
/// lo que la detección está viendo.
class CamaraEjercicio extends StatefulWidget {
  final Ejercicio ejercicio;

  /// Notifica la calidad de cada repetición detectada (normal/perfecta/fallida).
  /// Nunca se llama con [ResultadoRep.ninguno].
  final void Function(ResultadoRep) onResultado;

  /// Si es false se siguen mostrando los frames pero se ignoran las poses
  /// (pausa, cuenta regresiva, fin del combate).
  final bool activo;

  /// `poseEspejada`: voltea el preview horizontalmente (combate contra el espejo).
  /// NO afecta la detección (bilateral y simétrica), solo desorienta visualmente.
  final bool espejado;

  /// `feedbackMentiroso`: la barra de progreso muestra valores falsos. La
  /// detección real es intacta (usa la profundidad cruda); solo miente el HUD.
  final bool mentir;

  /// Recibe cada pose analizada con el instante de captura (para grabar muestras).
  final void Function(Pose pose, DateTime instante)? onPose;

  /// Con valor, la cámara se ve dentro del espejo de batalla y esto va a su
  /// izquierda. Sin él ocupa toda la zona (entrenamiento libre).
  final Widget? junto;

  /// Último suceso del combate, sobre el borde inferior del espejo.
  final String mensaje;

  const CamaraEjercicio({
    super.key,
    required this.ejercicio,
    required this.onResultado,
    this.activo = true,
    this.espejado = false,
    this.mentir = false,
    this.onPose,
    this.junto,
    this.mensaje = '',
  });

  @override
  State<CamaraEjercicio> createState() => _CamaraEjercicioState();
}

class _CamaraEjercicioState extends State<CamaraEjercicio>
    with WidgetsBindingObserver {
  static const _prefLente = 'camara_lente';

  // Rotación del dispositivo → grados, para compensar la orientación
  // del sensor (receta oficial de google_mlkit_commons).
  static const _orientaciones = {
    DeviceOrientation.portraitUp: 0,
    DeviceOrientation.landscapeLeft: 90,
    DeviceOrientation.portraitDown: 180,
    DeviceOrientation.landscapeRight: 270,
  };

  CameraController? _cameraController;
  CameraDescription? _camaraActual;
  List<CameraDescription> _camaras = const [];
  final PoseDetector _poseDetector = PoseDetector(
    options: PoseDetectorOptions(mode: PoseDetectionMode.stream),
  );

  bool _procesando = false;
  bool _cambiandoCamara = false;
  double _progresoMostrado = 0;
  String? _cameraError;
  String? _aviso;
  DateTime? _ultimoFrameConCuerpo;
  int _arranque = 0; // invalida arranques de cámara que quedaron viejos

  // Esqueleto detectado por ML Kit (lo que la app "ve" para contar la rep).
  bool _mostrarEsqueleto = true;
  Pose? _ultimaPose;
  Size? _tamImagen;            // tamaño del buffer pasado a ML Kit
  InputImageRotation? _rotacion;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    PantallaService.mantenerEncendida(true);
    _initCamera();
  }

  /// En segundo plano el sistema quita la cámara: se libera y se vuelve a abrir
  /// al regresar (antes quedaba congelada y dejaba de contar).
  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.paused) {
      _arranque++;
      final controller = _cameraController;
      _cameraController = null;
      controller?.dispose();
      if (mounted) setState(() {});
    } else if (state == AppLifecycleState.resumed &&
        _cameraController == null &&
        _cameraError == null) {
      _initCamera();
    }
  }

  @override
  void didUpdateWidget(covariant CamaraEjercicio oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.ejercicio.id != widget.ejercicio.id) {
      widget.ejercicio.reset();
      setState(() => _progresoMostrado = 0);
    } else if (!oldWidget.activo && widget.activo) {
      // Tras una pausa no se puede dar por hecho dónde quedó el cuerpo.
      widget.ejercicio.reset();
    }
  }

  Future<void> _initCamera() async {
    try {
      _camaras = await availableCameras();
      if (_camaras.isEmpty) {
        if (mounted) {
          setState(() =>
              _cameraError = "No se encontró ninguna cámara en este dispositivo.");
        }
        return;
      }

      // Preferencia guardada; por defecto la frontal (para verse al entrenar).
      final prefs = await SharedPreferences.getInstance();
      final lentePreferido = prefs.getString(_prefLente) == 'back'
          ? CameraLensDirection.back
          : CameraLensDirection.front;

      final camara = _camaras.firstWhere(
        (c) => c.lensDirection == lentePreferido,
        orElse: () => _camaras.first,
      );
      await _arrancarControlador(camara);
    } catch (e) {
      if (mounted) {
        setState(() => _cameraError = "Error al iniciar la cámara: $e");
      }
    }
  }

  Future<void> _arrancarControlador(CameraDescription camara) async {
    final arranque = ++_arranque;
    final anterior = _cameraController;
    _cameraController = null;
    if (anterior != null) {
      try {
        await anterior.stopImageStream();
      } catch (_) {}
      await anterior.dispose();
    }

    final controller = CameraController(
      camara,
      ResolutionPreset.medium,
      enableAudio: false,
      imageFormatGroup: Platform.isAndroid
          ? ImageFormatGroup.nv21
          : ImageFormatGroup.bgra8888,
    );
    await controller.initialize();
    if (!mounted || arranque != _arranque) {
      await controller.dispose();
      return;
    }

    _camaraActual = camara;
    _cameraController = controller;
    widget.ejercicio.reset();
    controller.startImageStream(_onFrame);
    setState(() {});
  }

  Future<void> _voltearCamara() async {
    if (_cambiandoCamara || _camaras.length < 2) return;
    _cambiandoCamara = true;
    try {
      final lenteNuevo =
          _camaraActual?.lensDirection == CameraLensDirection.front
              ? CameraLensDirection.back
              : CameraLensDirection.front;
      final camara = _camaras.firstWhere(
        (c) => c.lensDirection == lenteNuevo,
        orElse: () => _camaras.first,
      );

      final prefs = await SharedPreferences.getInstance();
      await prefs.setString(
          _prefLente, lenteNuevo == CameraLensDirection.back ? 'back' : 'front');

      await _arrancarControlador(camara);
    } catch (e) {
      if (mounted) {
        setState(() => _cameraError = "Error al cambiar de cámara: $e");
      }
    } finally {
      _cambiandoCamara = false;
    }
  }

  /// Convierte el frame a InputImage con la rotación REAL del sensor
  /// (la rotación fija del prototipo hacía que ML Kit viera el cuerpo
  /// acostado y fallara la detección según el dispositivo/cámara).
  InputImage? _inputImageDesdeFrame(CameraImage image) {
    final camara = _camaraActual;
    final controller = _cameraController;
    if (camara == null || controller == null) return null;

    InputImageRotation? rotation;
    if (Platform.isIOS) {
      rotation = InputImageRotationValue.fromRawValue(camara.sensorOrientation);
    } else {
      var compensacion = _orientaciones[controller.value.deviceOrientation];
      if (compensacion == null) return null;
      if (camara.lensDirection == CameraLensDirection.front) {
        compensacion = (camara.sensorOrientation + compensacion) % 360;
      } else {
        compensacion = (camara.sensorOrientation - compensacion + 360) % 360;
      }
      rotation = InputImageRotationValue.fromRawValue(compensacion);
    }
    if (rotation == null) return null;

    final format = InputImageFormatValue.fromRawValue(image.format.raw);
    if (format == null ||
        (Platform.isAndroid && format != InputImageFormat.nv21) ||
        (Platform.isIOS && format != InputImageFormat.bgra8888)) {
      return null;
    }
    if (image.planes.length != 1) return null;
    final plane = image.planes.first;

    return InputImage.fromBytes(
      bytes: plane.bytes,
      metadata: InputImageMetadata(
        size: Size(image.width.toDouble(), image.height.toDouble()),
        rotation: rotation,
        format: format,
        bytesPerRow: plane.bytesPerRow,
      ),
    );
  }

  Future<void> _onFrame(CameraImage image) async {
    // Descartar frames mientras ML Kit sigue ocupado con el anterior:
    // sin esto se acumulan llamadas concurrentes y el dispositivo se ahoga.
    if (_procesando || !widget.activo || !mounted) return;
    _procesando = true;
    final instante = DateTime.now();

    try {
      final inputImage = _inputImageDesdeFrame(image);
      if (inputImage == null) return;

      final poses = await _poseDetector.processImage(inputImage);
      if (!mounted || !widget.activo) return;
      if (poses.isEmpty) {
        final visto = _ultimoFrameConCuerpo ??= instante;
        if (_aviso == null &&
            instante.difference(visto) > const Duration(seconds: 1)) {
          setState(() {
            _ultimaPose = null; // no dejar un esqueleto congelado
            _aviso = 'No te veo: ponte frente a la cámara';
          });
        }
        return;
      }
      _ultimoFrameConCuerpo = instante;

      widget.onPose?.call(poses.first, instante);
      final resultado =
          widget.ejercicio.procesarPose(poses.first, ahora: instante);
      final aviso = widget.ejercicio.avisoEncuadre;

      // Guardar la pose y sus metadatos para dibujar el esqueleto.
      _ultimaPose = poses.first;
      _tamImagen = inputImage.metadata?.size;
      _rotacion = inputImage.metadata?.rotation;

      // Refrescar cada frame cuando el esqueleto está visible (movimiento fluido);
      // si no, solo con cambios apreciables de la barra o al contar una rep.
      final progreso = widget.ejercicio.progreso;
      final refrescar = _mostrarEsqueleto ||
          (progreso - _progresoMostrado).abs() > 0.05 ||
          aviso != _aviso ||
          resultado != ResultadoRep.ninguno;
      if (mounted && refrescar) {
        setState(() {
          _progresoMostrado = progreso;
          _aviso = aviso;
        });
      }

      if (resultado != ResultadoRep.ninguno) {
        // Vibración más fuerte en perfecta, normal media; el fallo no vibra.
        if (resultado == ResultadoRep.perfecta) {
          HapticFeedback.heavyImpact();
        } else if (resultado == ResultadoRep.normal) {
          HapticFeedback.mediumImpact();
        }
        widget.onResultado(resultado);
      }
    } catch (_) {
      // Un frame corrupto no debe tumbar el combate; se ignora y sigue.
    } finally {
      _procesando = false;
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_cameraError != null) {
      return _enmarcar(Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Icon(Icons.camera_alt_outlined,
                  size: 64, color: Colors.grey),
              const SizedBox(height: 16),
              Text(
                _cameraError!,
                textAlign: TextAlign.center,
                style: widget.junto == null
                    ? null
                    : const TextStyle(color: Colors.white),
              ),
              const SizedBox(height: 24),
              ElevatedButton(
                onPressed: () {
                  setState(() => _cameraError = null);
                  _initCamera();
                },
                child: const Text("Reintentar"),
              ),
            ],
          ),
        ),
      ));
    }

    final controller = _cameraController;
    if (controller == null || !controller.value.isInitialized) {
      return _enmarcar(const Center(child: CircularProgressIndicator()));
    }

    // Preview + esqueleto van juntos (mismo sistema de coordenadas). El esqueleto
    // dibuja lo que ML Kit detecta, para que el jugador vea qué rastrea la app.
    final pose = _ultimaPose;
    final tam = _tamImagen;
    final rot = _rotacion;
    final escena = Stack(
      fit: StackFit.expand,
      children: [
        CameraPreview(controller),
        if (_mostrarEsqueleto &&
            widget.activo &&
            pose != null &&
            tam != null &&
            rot != null)
          CustomPaint(
            painter: _EsqueletoPainter(
              pose: pose,
              tamImagen: tam,
              rotacion: rot,
              lente: _camaraActual?.lensDirection ?? CameraLensDirection.front,
              progreso: _progresoMostrado,
              clave: widget.ejercicio.articulacionesClave.toSet(),
            ),
          ),
      ],
    );

    // poseEspejada: voltear horizontalmente la escena completa (preview+esqueleto),
    // así el esqueleto sigue calzando con la imagen volteada.
    final preview = widget.espejado
        ? Transform(
            alignment: Alignment.center,
            transform: Matrix4.identity()..scaleByDouble(-1.0, 1.0, 1.0, 1.0),
            child: escena,
          )
        : escena;

    // feedbackMentiroso: la barra muestra lo contrario de la profundidad real.
    final progresoBarra =
        widget.mentir ? (1 - _progresoMostrado).clamp(0.0, 1.0) : _progresoMostrado;

    if (widget.junto != null) {
      return _enmarcar(
        preview,
        progreso: widget.activo ? progresoBarra : 0,
        proporcion: 1 / controller.value.aspectRatio,
        conBotones: true,
      );
    }

    return Stack(
      fit: StackFit.expand,
      children: [
        // Con su proporción real: si llenara el hueco, el cuerpo saldría
        // deformado. La cámara informa la proporción con el teléfono acostado.
        ColoredBox(
          color: Colors.black,
          child: Center(
            child: AspectRatio(
              aspectRatio: 1 / controller.value.aspectRatio,
              child: preview,
            ),
          ),
        ),

        // Botones superiores: voltear cámara y mostrar/ocultar el esqueleto.
        Positioned(
          top: 8,
          right: 8,
          child: Row(spacing: 8, children: _botones()),
        ),

        // Lo que la cámara no ve no se puede contar: avisar en vez de callar.
        if (widget.activo && _aviso != null)
          Positioned(
            top: 60,
            left: 32,
            right: 32,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
              decoration: BoxDecoration(
                color: Colors.black87,
                borderRadius: BorderRadius.circular(10),
              ),
              child: Text(
                _aviso!,
                textAlign: TextAlign.center,
                style: const TextStyle(
                    color: Colors.orangeAccent, fontWeight: FontWeight.bold),
              ),
            ),
          ),

        // Barra vertical de progreso del movimiento: el jugador ve en vivo
        // qué tan profunda va su repetición según la detección.
        Positioned(
          left: 10,
          top: 24,
          bottom: 24,
          child: Container(
            width: 10,
            decoration: BoxDecoration(
              color: Colors.black38,
              borderRadius: BorderRadius.circular(6),
            ),
            child: Align(
              alignment: Alignment.bottomCenter,
              child: AnimatedFractionallySizedBox(
                duration: const Duration(milliseconds: 120),
                heightFactor: progresoBarra.clamp(0.02, 1.0),
                child: Container(
                  decoration: BoxDecoration(
                    color: progresoBarra >= 0.99
                        ? AppTheme.exito
                        : AppTheme.acento,
                    borderRadius: BorderRadius.circular(6),
                  ),
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }

  List<Widget> _botones() => [
        IconButton.filledTonal(
          tooltip: _mostrarEsqueleto ? 'Ocultar esqueleto' : 'Mostrar esqueleto',
          style: IconButton.styleFrom(backgroundColor: Colors.black45),
          onPressed: () =>
              setState(() => _mostrarEsqueleto = !_mostrarEsqueleto),
          icon: Icon(
            _mostrarEsqueleto ? Icons.accessibility_new : Icons.accessibility,
            color: _mostrarEsqueleto ? AppTheme.acento : Colors.white,
          ),
        ),
        if (_camaras.length > 1)
          IconButton.filledTonal(
            tooltip: 'Cambiar cámara',
            style: IconButton.styleFrom(backgroundColor: Colors.black45),
            onPressed: _voltearCamara,
            icon: const Icon(Icons.cameraswitch, color: Colors.white),
          ),
      ];

  /// Mete [dentro] en el espejo de batalla. Fuera del combate lo deja igual.
  Widget _enmarcar(
    Widget dentro, {
    double progreso = 0,
    double proporcion = 2 / 3,
    bool conBotones = false,
  }) {
    if (widget.junto == null) return dentro;
    final aviso = widget.activo ? _aviso : null;
    return Stack(
      fit: StackFit.expand,
      children: [
        MarcoEspejo(
          progreso: progreso,
          proporcion: proporcion,
          izquierda: widget.junto,
          derecha: conBotones
              ? Column(
                  mainAxisSize: MainAxisSize.min,
                  spacing: 10,
                  children: _botones(),
                )
              : null,
          child: Stack(
            fit: StackFit.expand,
            children: [
              dentro,
              if (aviso != null && _cameraError == null)
                Positioned(
                  top: 14,
                  left: 8,
                  right: 8,
                  child: Center(
                    child: Ficha(aviso, color: Colors.orangeAccent, tamano: 13),
                  ),
                ),
            ],
          ),
        ),
        if (widget.mensaje.isNotEmpty)
          Positioned(
            left: 24,
            right: 24,
            bottom: 20,
            child: IgnorePointer(
              child: Center(child: Ficha(widget.mensaje, tamano: 13)),
            ),
          ),
      ],
    );
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    PantallaService.mantenerEncendida(false);
    _arranque++;
    _cameraController?.dispose();
    _poseDetector.close();
    super.dispose();
  }
}

// ---- Mapeo de coordenadas de ML Kit → lienzo (receta oficial del ejemplo de
// google_mlkit, adaptada por plataforma). Convierte un punto del buffer de la
// imagen al espacio del preview, compensando rotación y espejo de la frontal. ----
double _traducirX(double x, Size lienzo, Size imagen, InputImageRotation rot,
    CameraLensDirection lente) {
  switch (rot) {
    case InputImageRotation.rotation90deg:
      return x * lienzo.width / (Platform.isIOS ? imagen.width : imagen.height);
    case InputImageRotation.rotation270deg:
      return lienzo.width -
          x * lienzo.width / (Platform.isIOS ? imagen.width : imagen.height);
    case InputImageRotation.rotation0deg:
    case InputImageRotation.rotation180deg:
      return lente == CameraLensDirection.back
          ? x * lienzo.width / imagen.width
          : lienzo.width - x * lienzo.width / imagen.width;
  }
}

double _traducirY(double y, Size lienzo, Size imagen, InputImageRotation rot,
    CameraLensDirection lente) {
  switch (rot) {
    case InputImageRotation.rotation90deg:
    case InputImageRotation.rotation270deg:
      return y * lienzo.height / (Platform.isIOS ? imagen.height : imagen.width);
    case InputImageRotation.rotation0deg:
    case InputImageRotation.rotation180deg:
      return y * lienzo.height / imagen.height;
  }
}

/// Dibuja el esqueleto detectado por ML Kit sobre el preview: huesos y
/// articulaciones, coloreados según la CONFIANZA (lo que la app realmente usa
/// para contar la rep). Las articulaciones fiables (likelihood ≥ umbral) brillan
/// y, cuanto más profunda va la rep, el color vira a verde.
class _EsqueletoPainter extends CustomPainter {
  final Pose pose;
  final Size tamImagen;
  final InputImageRotation rotacion;
  final CameraLensDirection lente;
  final double progreso;

  /// Articulaciones clave del ejercicio activo, resaltadas para guiar al jugador.
  final Set<PoseLandmarkType> clave;

  _EsqueletoPainter({
    required this.pose,
    required this.tamImagen,
    required this.rotacion,
    required this.lente,
    required this.progreso,
    this.clave = const {},
  });

  static const _conexiones = <List<PoseLandmarkType>>[
    [PoseLandmarkType.leftShoulder, PoseLandmarkType.rightShoulder],
    [PoseLandmarkType.leftShoulder, PoseLandmarkType.leftElbow],
    [PoseLandmarkType.leftElbow, PoseLandmarkType.leftWrist],
    [PoseLandmarkType.rightShoulder, PoseLandmarkType.rightElbow],
    [PoseLandmarkType.rightElbow, PoseLandmarkType.rightWrist],
    [PoseLandmarkType.leftShoulder, PoseLandmarkType.leftHip],
    [PoseLandmarkType.rightShoulder, PoseLandmarkType.rightHip],
    [PoseLandmarkType.leftHip, PoseLandmarkType.rightHip],
    [PoseLandmarkType.leftHip, PoseLandmarkType.leftKnee],
    [PoseLandmarkType.leftKnee, PoseLandmarkType.leftAnkle],
    [PoseLandmarkType.rightHip, PoseLandmarkType.rightKnee],
    [PoseLandmarkType.rightKnee, PoseLandmarkType.rightAnkle],
  ];

  static const _articulaciones = <PoseLandmarkType>[
    PoseLandmarkType.leftShoulder, PoseLandmarkType.rightShoulder,
    PoseLandmarkType.leftElbow, PoseLandmarkType.rightElbow,
    PoseLandmarkType.leftWrist, PoseLandmarkType.rightWrist,
    PoseLandmarkType.leftHip, PoseLandmarkType.rightHip,
    PoseLandmarkType.leftKnee, PoseLandmarkType.rightKnee,
    PoseLandmarkType.leftAnkle, PoseLandmarkType.rightAnkle,
  ];

  @override
  void paint(Canvas canvas, Size size) {
    Offset? pos(PoseLandmarkType t) {
      final l = pose.landmarks[t];
      if (l == null) return null;
      return Offset(
        _traducirX(l.x, size, tamImagen, rotacion, lente),
        _traducirY(l.y, size, tamImagen, rotacion, lente),
      );
    }

    double lik(PoseLandmarkType t) => pose.landmarks[t]?.likelihood ?? 0;

    final fiable = Color.lerp(AppTheme.acento, AppTheme.exito, progreso.clamp(0.0, 1.0))!;
    final dudoso = Colors.orangeAccent.withValues(alpha: 0.45);
    const resalte = Color(0xFFFFD54F); // dorado: articulaciones clave del ejercicio
    final grosor = size.shortestSide * 0.012;
    final radio = size.shortestSide * 0.018;

    final hueso = Paint()
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round;

    for (final c in _conexiones) {
      final a = pos(c[0]);
      final b = pos(c[1]);
      if (a == null || b == null) continue;
      final ok = lik(c[0]) >= PoseUtils.minLikelihood &&
          lik(c[1]) >= PoseUtils.minLikelihood;
      // Hueso entre dos articulaciones clave: más grueso y dorado.
      final esClave = clave.contains(c[0]) && clave.contains(c[1]);
      hueso
        ..color = ok ? (esClave ? resalte : fiable) : dudoso
        ..strokeWidth = esClave ? grosor * 1.5 : grosor;
      canvas.drawLine(a, b, hueso);
    }

    for (final t in _articulaciones) {
      final p = pos(t);
      if (p == null) continue;
      final ok = lik(t) >= PoseUtils.minLikelihood;
      final esClave = clave.contains(t);
      if (ok) {
        canvas.drawCircle(p, radio * (esClave ? 2.2 : 1.6),
            Paint()..color = (esClave ? resalte : fiable).withValues(alpha: 0.30));
      }
      // Punto central.
      canvas.drawCircle(
          p, ok ? radio : radio * 0.6, Paint()..color = ok ? fiable : dudoso);
      // Anillo dorado para las articulaciones clave del ejercicio.
      if (esClave) {
        canvas.drawCircle(
            p,
            radio * 1.5,
            Paint()
              ..color = resalte
              ..style = PaintingStyle.stroke
              ..strokeWidth = grosor * 0.9);
      }
    }
  }

  @override
  bool shouldRepaint(covariant _EsqueletoPainter old) => true;
}
