import 'package:flutter/material.dart';

import '../utils/avatar_partes.dart';

/// Render del AVATAR MODULAR por capas (paper-doll de cuerpo completo).
///
/// Compone una parte por slot (cuerpo, piernas, torso, manos, cabello, ojos,
/// cejas, boca, vello, tocado, arma) recoloreada con los tintes del jugador. Si
/// [AvatarPartes.assetsDisponibles] es true apila los PNG del CDN tintados; si
/// no, dibuja un placeholder PROCEDURAL equivalente. [corrupto] oscurece la
/// paleta hacia el rojo (para el jefe Reflejo: tu yo sombrío).
class AvatarModular extends StatelessWidget {
  final Map<String, String> partes;
  final Map<String, String> tintes;
  final double tamano;
  final bool corrupto;

  const AvatarModular({
    super.key,
    required this.partes,
    required this.tintes,
    this.tamano = 96,
    this.corrupto = false,
  });

  Color _corromper(Color c) =>
      corrupto ? Color.lerp(c, const Color(0xFF7A0E12), 0.5)! : c;

  @override
  Widget build(BuildContext context) {
    final colores = {
      for (final slot in AvatarPartes.ordenZ)
        slot: _corromper(AvatarPartes.colorDeSlot(slot, tintes)),
    };
    final ids = {
      for (final slot in AvatarPartes.ordenZ)
        slot: partes[slot] ?? AvatarPartes.partes[slot]!.first,
    };

    Widget contenido;
    if (AvatarPartes.assetsDisponibles) {
      contenido = Stack(
        fit: StackFit.expand,
        children: [
          for (final slot in AvatarPartes.ordenZ)
            ColorFiltered(
              colorFilter: ColorFilter.mode(colores[slot]!, BlendMode.modulate),
              child: Image.network(
                AvatarPartes.url(slot, ids[slot]!),
                fit: BoxFit.contain,
                gaplessPlayback: true,
                errorBuilder: (_, _, _) => const SizedBox.shrink(),
              ),
            ),
        ],
      );
    } else {
      contenido = CustomPaint(painter: _AvatarPainter(ids, colores));
    }

    return SizedBox(width: tamano, height: tamano, child: contenido);
  }
}

/// Placeholder procedural: dibuja un luchador chibi de cuerpo completo con
/// rasgos faciales a partir de formas, variando por la parte elegida. El arte
/// real (PNG) lo reemplaza sin cambiar el modelo.
class _AvatarPainter extends CustomPainter {
  final Map<String, String> ids;
  final Map<String, Color> colores;
  _AvatarPainter(this.ids, this.colores);

  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width, h = size.height;
    final paint = Paint()..isAntiAlias = true;
    Offset pt(double x, double y) => Offset(w * x, h * y);
    double sc(double v) => w * v;
    void circ(double x, double y, double r, Color c) {
      paint.color = c;
      canvas.drawCircle(pt(x, y), sc(r), paint);
    }
    void caja(double x1, double y1, double x2, double y2, double r, Color c) {
      paint.color = c;
      final rect = Rect.fromLTRB(
          w * (x1 < x2 ? x1 : x2), h * (y1 < y2 ? y1 : y2),
          w * (x1 < x2 ? x2 : x1), h * (y1 < y2 ? y2 : y1));
      canvas.drawRRect(RRect.fromRectAndRadius(rect, Radius.circular(sc(r))), paint);
    }
    void poly(List<Offset> pts, Color c) {
      paint.color = c;
      canvas.drawPath(Path()..addPolygon(pts, true), paint);
    }

    final piel = colores['cuerpo']!;
    // Complexión.
    final build = ids['cuerpo'];
    final ancho = build == 'robusto' ? 1.18 : build == 'esbelto' ? 0.85 : 1.0;
    final hx = 0.15 * ancho;
    // Geometría base.
    const cx = 0.5, cy = 0.20, cr = 0.115;
    final manoIzq = pt(0.5 - hx - 0.025, 0.585);
    final manoDer = pt(0.5 + hx + 0.025, 0.585);

    // ---------- CUERPO (piel) ----------
    // piernas
    caja(0.5 - hx * 0.6, 0.59, 0.5 - hx * 0.1, 0.93, 0.05, piel);
    caja(0.5 + hx * 0.1, 0.59, 0.5 + hx * 0.6, 0.93, 0.05, piel);
    // brazos
    caja(0.5 - hx - 0.055, 0.33, 0.5 - hx + 0.01, 0.59, 0.045, piel);
    caja(0.5 + hx - 0.01, 0.33, 0.5 + hx + 0.055, 0.59, 0.045, piel);
    // torso + cuello + cabeza
    caja(0.5 - hx, 0.31, 0.5 + hx, 0.60, 0.06, piel);
    caja(0.5 - 0.035, 0.28, 0.5 + 0.035, 0.33, 0.02, piel);
    circ(cx, cy, cr, piel);

    // ---------- PIERNAS (secundario) ----------
    final colP = colores['piernas']!;
    switch (ids['piernas']) {
      case 'falda':
        poly([pt(0.5 - hx, 0.59), pt(0.5 + hx, 0.59), pt(0.5 + hx + 0.05, 0.76),
              pt(0.5 - hx - 0.05, 0.76)], colP);
        break;
      case 'short':
        caja(0.5 - hx * 0.6, 0.59, 0.5 - hx * 0.1, 0.73, 0.05, colP);
        caja(0.5 + hx * 0.1, 0.59, 0.5 + hx * 0.6, 0.73, 0.05, colP);
        break;
      case 'botas':
        caja(0.5 - hx * 0.6, 0.83, 0.5 - hx * 0.1, 0.93, 0.05, colP);
        caja(0.5 + hx * 0.1, 0.83, 0.5 + hx * 0.6, 0.93, 0.05, colP);
        break;
      default: // pantalon
        caja(0.5 - hx * 0.6, 0.59, 0.5 - hx * 0.1, 0.93, 0.05, colP);
        caja(0.5 + hx * 0.1, 0.59, 0.5 + hx * 0.6, 0.93, 0.05, colP);
    }

    // ---------- TORSO (principal) ----------
    final colT = colores['torso']!;
    switch (ids['torso']) {
      case 'descubierto':
        break;
      case 'chaleco':
        caja(0.5 - hx * 0.5, 0.32, 0.5 + hx * 0.5, 0.59, 0.05, colT);
        break;
      case 'camiseta':
        caja(0.5 - hx, 0.32, 0.5 + hx, 0.58, 0.05, colT);
        break;
      case 'tunica':
        caja(0.5 - hx, 0.32, 0.5 + hx, 0.74, 0.06, colT);
        break;
      default: // armadura
        caja(0.5 - hx * 0.95, 0.32, 0.5 + hx * 0.95, 0.59, 0.06, colT);
        caja(0.5 - hx - 0.02, 0.31, 0.5 + hx + 0.02, 0.36, 0.03, colT); // hombreras
    }

    // ---------- MANOS ----------
    final colM = ids['manos'] == 'punos' ? piel : colores['manos']!;
    for (final m in [manoIzq, manoDer]) {
      switch (ids['manos']) {
        case 'garras':
          poly([m, Offset(m.dx - sc(0.03), m.dy + sc(0.05)),
                Offset(m.dx + sc(0.03), m.dy + sc(0.05))], colM);
          break;
        case 'vendas':
          caja(m.dx / w - 0.03, 0.56, m.dx / w + 0.03, 0.61, 0.01, colM);
          break;
        default: // guantes / punos
          circ(m.dx / w, m.dy / h, 0.032, colM);
      }
    }

    // ---------- CABELLO ----------
    final colC = colores['cabello']!;
    switch (ids['cabello']) {
      case 'rapado':
        canvas.drawArc(Rect.fromCircle(center: pt(cx, cy), radius: sc(cr)),
            3.14159, 3.14159, true, paint..color = colC);
        break;
      case 'rizado':
        for (var i = -2; i <= 2; i++) {
          circ(cx + i * 0.045, cy - cr * 0.55, 0.04, colC);
        }
        break;
      case 'largo':
        circ(cx, cy - 0.02, cr + 0.02, colC);
        caja(cx - cr - 0.01, cy, cx - cr + 0.04, 0.34, 0.02, colC);
        caja(cx + cr - 0.04, cy, cx + cr + 0.01, 0.34, 0.02, colC);
        circ(cx, cy + 0.02, cr - 0.005, piel); // recortar la cara
        break;
      case 'cresta':
        caja(cx - 0.02, cy - cr - 0.07, cx + 0.02, cy - cr * 0.2, 0.01, colC);
        break;
      case 'recogido':
        canvas.drawArc(Rect.fromCircle(center: pt(cx, cy), radius: sc(cr + 0.005)),
            3.14159, 3.14159, true, paint..color = colC);
        circ(cx, cy - cr - 0.01, 0.03, colC);
        break;
      default: // corto
        canvas.drawArc(Rect.fromCircle(center: pt(cx, cy), radius: sc(cr + 0.008)),
            3.14159, 3.14159, true, paint..color = colC);
    }

    // ---------- OJOS ----------
    final colO = colores['ojos']!;
    const ey = 0.19;
    for (final ox in [cx - 0.042, cx + 0.042]) {
      switch (ids['ojos']) {
        case 'grandes':
          circ(ox, ey, 0.018, Colors.white);
          circ(ox, ey, 0.011, colO);
          break;
        case 'rasgados':
          caja(ox - 0.016, ey - 0.004, ox + 0.016, ey + 0.004, 0.004, colO);
          break;
        case 'furiosos':
          poly([pt(ox - 0.016, ey - 0.006), pt(ox + 0.016, ey + 0.002),
                pt(ox - 0.016, ey + 0.006)], colO);
          break;
        default: // normales
          circ(ox, ey, 0.013, Colors.white);
          circ(ox, ey, 0.007, colO);
      }
    }

    // ---------- CEJAS ----------
    final colCe = colores['cejas']!;
    const by = 0.162;
    for (final ox in [cx - 0.042, cx + 0.042]) {
      switch (ids['cejas']) {
        case 'pobladas':
          caja(ox - 0.022, by - 0.006, ox + 0.022, by + 0.006, 0.003, colCe);
          break;
        case 'finas':
          caja(ox - 0.016, by, ox + 0.016, by + 0.004, 0.002, colCe);
          break;
        default: // rectas
          caja(ox - 0.02, by - 0.003, ox + 0.02, by + 0.003, 0.002, colCe);
      }
    }

    // ---------- BOCA ----------
    final colB = colores['boca']!;
    const my = 0.247;
    switch (ids['boca']) {
      case 'sonrisa':
        paint
          ..color = colB
          ..style = PaintingStyle.stroke
          ..strokeWidth = sc(0.012);
        canvas.drawArc(Rect.fromCircle(center: pt(cx, my - 0.01), radius: sc(0.035)),
            0.3, 2.54, false, paint);
        paint.style = PaintingStyle.fill;
        break;
      case 'seria':
        caja(cx - 0.03, my, cx + 0.03, my + 0.006, 0.002, colB);
        break;
      case 'grunido':
        caja(cx - 0.03, my - 0.005, cx + 0.03, my + 0.012, 0.004, colB);
        caja(cx - 0.025, my - 0.002, cx + 0.025, my + 0.004, 0.0, Colors.white);
        break;
      default: // neutra
        caja(cx - 0.025, my, cx + 0.025, my + 0.008, 0.004, colB);
    }

    // ---------- VELLO FACIAL ----------
    final colV = colores['vello']!;
    switch (ids['vello']) {
      case 'barba':
        canvas.drawArc(Rect.fromCircle(center: pt(cx, cy + 0.02), radius: sc(cr - 0.005)),
            0.3, 2.54, false, paint..color = colV..style = PaintingStyle.stroke..strokeWidth = sc(0.03));
        paint.style = PaintingStyle.fill;
        break;
      case 'candado':
        caja(cx - 0.02, my + 0.01, cx + 0.02, my + 0.05, 0.01, colV);
        break;
      case 'bigote':
        caja(cx - 0.03, my - 0.012, cx + 0.03, my - 0.004, 0.003, colV);
        break;
      default:
        break; // ninguno
    }

    // ---------- TOCADO (principal) ----------
    final colH = colores['cabeza']!;
    switch (ids['cabeza']) {
      case 'casco':
        canvas.drawArc(Rect.fromCircle(center: pt(cx, cy), radius: sc(cr + 0.015)),
            3.14159, 3.14159, true, paint..color = colH);
        caja(cx - cr - 0.015, cy - 0.01, cx + cr + 0.015, cy + 0.005, 0.005, colH);
        break;
      case 'corona':
        final path = Path();
        for (var i = 0; i < 5; i++) {
          final x = cx - cr + (2 * cr) * (i / 4);
          path.moveTo(w * x, h * (cy - cr));
          path.lineTo(w * (x + cr * 0.18), h * (cy - cr - 0.05));
          path.lineTo(w * (x + cr * 0.36), h * (cy - cr));
        }
        paint.color = colH;
        canvas.drawPath(path, paint);
        break;
      case 'bandana':
        caja(cx - cr - 0.01, cy - cr * 0.55, cx + cr + 0.01, cy - cr * 0.2, 0.01, colH);
        break;
      case 'capucha':
        circ(cx, cy - 0.01, cr + 0.03, colH);
        circ(cx, cy + 0.025, cr - 0.005, piel); // abrir la cara
        break;
      default:
        break; // ninguno
    }

    // ---------- ARMA (metal) ----------
    final colA = colores['arma']!;
    final mx = manoDer.dx / w;
    switch (ids['arma']) {
      case 'punos':
        break;
      case 'baculo':
        caja(mx - 0.012, 0.30, mx + 0.012, 0.66, 0.02, colA);
        circ(mx, 0.29, 0.035, colA);
        break;
      case 'hacha':
        caja(mx - 0.012, 0.40, mx + 0.012, 0.66, 0.02, colA);
        poly([pt(mx, 0.40), pt(mx + 0.10, 0.44), pt(mx, 0.50)], colA);
        break;
      case 'arco':
        paint
          ..color = colA
          ..style = PaintingStyle.stroke
          ..strokeWidth = sc(0.012);
        canvas.drawArc(Rect.fromCircle(center: pt(mx + 0.02, 0.50), radius: sc(0.14)),
            1.7, 2.9, false, paint);
        paint.style = PaintingStyle.fill;
        break;
      case 'escudo':
        caja(0.5 - hx - 0.07, 0.42, 0.5 - hx + 0.01, 0.62, 0.04, colA);
        break;
      default: // espada
        caja(mx - 0.018, 0.27, mx + 0.018, 0.60, 0.02, colA);
        caja(mx - 0.05, 0.59, mx + 0.05, 0.625, 0.01, colA); // guarda
    }
  }

  @override
  bool shouldRepaint(covariant _AvatarPainter old) =>
      old.ids.toString() != ids.toString() ||
      old.colores.toString() != colores.toString();
}
