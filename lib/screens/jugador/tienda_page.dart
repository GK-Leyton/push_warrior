import 'package:flutter/material.dart';

import '../../models/usuario.dart';
import '../../services/firestore_service.dart';
import '../../theme/app_theme.dart';

/// Tienda: gastar monedas en mejoras PERMANENTES de combate (vida y daño base).
/// NOTA: hoy la compra se aplica desde el CLIENTE (gratis, plan Spark) → es
/// trampeable. La versión server-authoritative (Cloud Function `comprarMejora`)
/// ya está hecha en functions/ y se activará al migrar a Blaze. Ver CLAUDE.md.
class TiendaTab extends StatefulWidget {
  final Usuario usuario;
  final Future<void> Function()? onActualizado;

  const TiendaTab({super.key, required this.usuario, this.onActualizado});

  @override
  State<TiendaTab> createState() => _TiendaTabState();
}

/// Definición de una mejora (espejo de MEJORAS en functions/index.js).
class _Mejora {
  final String tipo, nombre, descripcion;
  final IconData icono;
  final int base, paso, costoBase;
  final double factor;
  const _Mejora(this.tipo, this.nombre, this.descripcion, this.icono,
      this.base, this.paso, this.costoBase, this.factor);

  int valorActual(Usuario u) => tipo == 'vida' ? u.vidaBase : u.danioBase;
  int comprados(Usuario u) =>
      ((valorActual(u) - base) / paso).round().clamp(0, 1 << 30);
  int costo(Usuario u) =>
      (costoBase * _pow(factor, comprados(u))).round();
}

double _pow(double b, int e) {
  var r = 1.0;
  for (var i = 0; i < e; i++) {
    r *= b;
  }
  return r;
}

const _mejoras = [
  _Mejora('vida', 'Vida máxima', '+20 de vida base en combate', Icons.favorite,
      100, 20, 50, 1.5),
  _Mejora('danio', 'Daño por rep', '+2 de daño base por repetición',
      Icons.fitness_center, 10, 2, 80, 1.6),
];

class _TiendaTabState extends State<TiendaTab> {
  final _firestore = FirestoreService();
  String? _comprando; // tipo en compra (para deshabilitar el botón)

  Future<void> _comprar(_Mejora m) async {
    if (_comprando != null) return;
    final u = widget.usuario;
    final costo = m.costo(u);
    if (u.monedas < costo) {
      _toast('Monedas insuficientes', AppTheme.peligro);
      return;
    }
    setState(() => _comprando = m.tipo);
    try {
      final nuevasMonedas = u.monedas - costo;
      final nuevoValor = m.valorActual(u) + m.paso;
      final campo = m.tipo == 'vida' ? 'vida_base' : 'danio_base';
      // Escritura en cliente (plan gratis). Migrable a Cloud Function luego.
      await _firestore.actualizarCamposUsuario(u.uid, {
        'monedas': nuevasMonedas,
        campo: nuevoValor,
      });
      u.monedas = nuevasMonedas;
      if (m.tipo == 'vida') {
        u.vidaBase = nuevoValor;
      } else {
        u.danioBase = nuevoValor;
      }
      await widget.onActualizado?.call();
      if (mounted) {
        _toast('¡${m.nombre} mejorada!', AppTheme.exito);
        setState(() {});
      }
    } catch (e) {
      _toast('No se pudo comprar: $e', AppTheme.peligro);
    } finally {
      if (mounted) setState(() => _comprando = null);
    }
  }

  void _toast(String msg, Color color) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(msg), backgroundColor: color),
    );
  }

  @override
  Widget build(BuildContext context) {
    final u = widget.usuario;
    return Scaffold(
      appBar: AppBar(
        title: const Text('Tienda'),
        actions: [
          Padding(
            padding: const EdgeInsets.only(right: 16),
            child: Row(
              children: [
                const Icon(Icons.monetization_on, color: AppTheme.acento),
                const SizedBox(width: 8),
                Text('${u.monedas}',
                    style: const TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                        color: AppTheme.acento)),
              ],
            ),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 20),
        children: [
          const Text('Mejoras permanentes',
              style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  color: AppTheme.primario)),
          const SizedBox(height: 14),
          const Text('Gana monedas derrotando enemigos y hazte más fuerte.',
              style: TextStyle(color: AppTheme.jade)),
          const SizedBox(height: 20),
          for (final m in _mejoras) _tarjeta(m, u),
        ],
      ),
    );
  }

  Widget _tarjeta(_Mejora m, Usuario u) {
    final costo = m.costo(u);
    final puede = u.monedas >= costo && _comprando == null;
    final enCompra = _comprando == m.tipo;
    return Card(
      color: AppTheme.superficie,
      elevation: 3,
      margin: const EdgeInsets.only(bottom: 14),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(AppTheme.radio),
        side: BorderSide(color: AppTheme.celadon.withValues(alpha: 0.25), width: 1),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            CircleAvatar(
              backgroundColor: AppTheme.celadon.withValues(alpha: 0.18),
              child: Icon(m.icono, color: AppTheme.celadon),
            ),
            const SizedBox(width: 18),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(m.nombre,
                      style: const TextStyle(
                          color: AppTheme.texto,
                          fontWeight: FontWeight.bold,
                          fontSize: 16)),
                  const SizedBox(height: 4),
                  Text(m.descripcion,
                      style: const TextStyle(color: AppTheme.jade, fontSize: 12)),
                  const SizedBox(height: 6),
                  Text('Actual: ${m.valorActual(u)}  ·  Nivel ${m.comprados(u)}',
                      style: TextStyle(
                          color: AppTheme.jade.withValues(alpha: 0.75),
                          fontSize: 12)),
                ],
              ),
            ),
            const SizedBox(width: 14),
            FilledButton(
              onPressed: puede ? () => _comprar(m) : null,
              child: enCompra
                  ? const SizedBox(
                      width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2))
                  : Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        const Icon(Icons.monetization_on, size: 16, color: AppTheme.acento),
                        const SizedBox(width: 6),
                        Text('$costo'),
                      ],
                    ),
            ),
          ],
        ),
      ),
    );
  }
}
