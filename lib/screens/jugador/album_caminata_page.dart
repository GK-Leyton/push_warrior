import 'package:flutter/material.dart';

import '../../utils/imagen_guardada.dart';
import '../../game/combate/reflejo_jugador.dart';
import '../../models/enums.dart';
import '../../models/monstruo.dart';
import '../../services/caminata_service.dart';
import '../../theme/app_theme.dart';
import '../../utils/esfuerzo.dart';

/// Un logro por cada enemigo vencido caminando; los demás, en silueta.
class AlbumCaminataPage extends StatefulWidget {
  final CaminataService caminata;

  const AlbumCaminataPage({super.key, required this.caminata});

  @override
  State<AlbumCaminataPage> createState() => _AlbumCaminataPageState();
}

class _AlbumCaminataPageState extends State<AlbumCaminataPage> {
  late Future<(List<Monstruo>, Set<String>)> _datos = _cargar();

  Future<(List<Monstruo>, Set<String>)> _cargar() async => (
        [
          for (final m in await widget.caminata.monstruos())
            if (!ReflejoJugador.esReflejo(m.id)) m,
        ],
        await widget.caminata.vencidos(),
      );

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppTheme.fondo,
      appBar: AppBar(title: const Text('Vencidos caminando')),
      body: FutureBuilder(
        future: _datos,
        builder: (context, s) {
          if (s.hasError) {
            return Center(
              child: TextButton(
                onPressed: () => setState(() => _datos = _cargar()),
                child: const Text('No se pudo cargar. Reintentar'),
              ),
            );
          }
          if (!s.hasData) return const Center(child: CircularProgressIndicator());
          final (todos, vencidos) = s.data!;
          return CustomScrollView(
            slivers: [
              for (final t in MonstruoTier.values)
                ..._rango(t, todos.where((m) => m.tier == t).toList(), vencidos),
              const SliverToBoxAdapter(child: SizedBox(height: 24)),
            ],
          );
        },
      ),
    );
  }

  List<Widget> _rango(MonstruoTier t, List<Monstruo> lista, Set<String> vencidos) {
    if (lista.isEmpty) return const [];
    final n = lista.where((m) => vencidos.contains(m.id)).length;
    return [
      SliverToBoxAdapter(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(20, 20, 20, 8),
          child: Row(
            children: [
              if (n == lista.length)
                const Padding(
                  padding: EdgeInsets.only(right: 8),
                  child: Icon(Icons.emoji_events, color: AppTheme.acento),
                ),
              Expanded(
                child: Text(
                    '${t.etiqueta} · ${miles(CaminataService.meta(t))} pasos',
                    style: const TextStyle(
                        color: AppTheme.texto,
                        fontSize: 18,
                        fontWeight: FontWeight.bold)),
              ),
              Text('$n de ${lista.length}',
                  style: const TextStyle(color: AppTheme.jade)),
            ],
          ),
        ),
      ),
      SliverPadding(
        padding: const EdgeInsets.symmetric(horizontal: 16),
        sliver: SliverGrid.builder(
          gridDelegate: const SliverGridDelegateWithMaxCrossAxisExtent(
              maxCrossAxisExtent: 130,
              mainAxisExtent: 150,
              crossAxisSpacing: 8,
              mainAxisSpacing: 8),
          itemCount: lista.length,
          itemBuilder: (_, i) => _ficha(lista[i], vencidos.contains(lista[i].id)),
        ),
      ),
    ];
  }

  Widget _ficha(Monstruo m, bool vencido) {
    final imagen = Image(
      image: ResizeImage(ImagenGuardada(m.imagenPortada), width: 200),
      fit: BoxFit.contain,
      errorBuilder: (_, _, _) =>
          const Icon(Icons.bug_report, color: AppTheme.jade, size: 40),
    );
    return Container(
      padding: const EdgeInsets.all(6),
      decoration: BoxDecoration(
        color: AppTheme.superficie,
        borderRadius: BorderRadius.circular(AppTheme.radio),
        border: Border.all(
          color: vencido
              ? AppTheme.acento
              : AppTheme.celadon.withValues(alpha: 0.25),
          width: vencido ? 2 : 1,
        ),
      ),
      child: Column(
        children: [
          Expanded(
            child: vencido
                ? imagen
                : ColorFiltered(
                    colorFilter: ColorFilter.mode(
                        AppTheme.jade.withValues(alpha: 0.7), BlendMode.srcIn),
                    child: imagen,
                  ),
          ),
          const SizedBox(height: 4),
          Text(vencido ? m.nombre : '???',
              maxLines: 2,
              textAlign: TextAlign.center,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(color: AppTheme.texto, fontSize: 12)),
        ],
      ),
    );
  }
}
