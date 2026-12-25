import 'dart:async';
import 'dart:ui' as ui;

import 'package:flutter/foundation.dart';
import 'package:flutter/painting.dart';

import '../services/cache_medios.dart';

/// Como [NetworkImage], pero guarda la imagen en el celular ([CacheMedios]).
@immutable
class ImagenGuardada extends ImageProvider<ImagenGuardada> {
  final String url;
  const ImagenGuardada(this.url);

  @override
  Future<ImagenGuardada> obtainKey(ImageConfiguration configuration) =>
      SynchronousFuture(this);

  @override
  ImageStreamCompleter loadImage(
    ImagenGuardada key,
    ImageDecoderCallback decode,
  ) => MultiFrameImageStreamCompleter(
    codec: _cargar(key, decode),
    scale: 1,
    debugLabel: key.url,
  );

  static Future<ui.Codec> _cargar(
    ImagenGuardada key,
    ImageDecoderCallback decode,
  ) async {
    try {
      final bytes = await CacheMedios.instancia.bytes(key.url);
      return await decode(await ui.ImmutableBuffer.fromUint8List(bytes));
    } catch (_) {
      // Que un fallo no quede recordado: la próxima vez se vuelve a intentar.
      scheduleMicrotask(() => PaintingBinding.instance.imageCache.evict(key));
      rethrow;
    }
  }

  @override
  bool operator ==(Object other) => other is ImagenGuardada && other.url == url;

  @override
  int get hashCode => url.hashCode;
}
