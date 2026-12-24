import 'package:flutter/material.dart';

import '../models/usuario.dart';
import '../theme/app_theme.dart';
import 'avatar_modular.dart';

/// Retrato circular del jugador: el rostro de su guerrero, quieto.
class AvatarJugador extends StatelessWidget {
  final Usuario usuario;
  final double radio;

  const AvatarJugador({super.key, required this.usuario, this.radio = 24});

  @override
  Widget build(BuildContext context) {
    return Container(
      width: radio * 2,
      height: radio * 2,
      clipBehavior: Clip.antiAlias,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: AppTheme.celadon,
        boxShadow: [
          BoxShadow(
            color: AppTheme.celadon.withValues(alpha: 0.25),
            blurRadius: 8,
          ),
        ],
      ),
      foregroundDecoration: BoxDecoration(
        shape: BoxShape.circle,
        border: Border.all(
          color: AppTheme.celadon.withValues(alpha: 0.5),
          width: 2,
        ),
      ),
      child: AvatarModular(
        partes: usuario.avatarPartes,
        tintes: usuario.avatarTintes,
        derrotados: usuario.enemigosDerrotados ?? 0,
        tamano: radio * 2,
        busto: true,
        animado: false,
      ),
    );
  }
}
