import 'package:flutter/material.dart';

import '../models/usuario.dart';
import '../theme/app_theme.dart';
import '../utils/avatares.dart';
import 'avatar_modular.dart';

/// Avatar circular del jugador. Prioriza el avatar MODULAR por capas; si no lo
/// tiene, cae al avatar legacy (ícono + color) o a la inicial del nombre.
class AvatarJugador extends StatelessWidget {
  final Usuario usuario;
  final double radio;

  const AvatarJugador({super.key, required this.usuario, this.radio = 24});

  @override
  Widget build(BuildContext context) {
    // Avatar modular por capas (preferente).
    if (usuario.tieneAvatarModular) {
      return Container(
        width: radio * 2,
        height: radio * 2,
        clipBehavior: Clip.antiAlias,
        decoration: BoxDecoration(
          shape: BoxShape.circle,
          color: Colors.black26,
          border: Border.all(
            color: AppTheme.celadon.withValues(alpha: 0.5),
            width: 2,
          ),
          boxShadow: [
            BoxShadow(
              color: AppTheme.celadon.withValues(alpha: 0.25),
              blurRadius: 8,
            ),
          ],
        ),
        child: AvatarModular(
          partes: usuario.avatarPartes,
          tintes: usuario.avatarTintes,
          tamano: radio * 2,
        ),
      );
    }

    // Avatar legacy: ícono + color o inicial.
    final tieneAvatar = usuario.avatarIcono.isNotEmpty;
    final fondo = tieneAvatar
        ? Avatares.color(usuario.avatarColor)
        : AppTheme.superficieAlta;

    return Container(
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        border: Border.all(
          color: AppTheme.celadon.withValues(alpha: 0.5),
          width: 2,
        ),
        boxShadow: [
          BoxShadow(
            color: AppTheme.celadon.withValues(alpha: 0.25),
            blurRadius: 8,
          ),
        ],
      ),
      child: CircleAvatar(
        radius: radio,
        backgroundColor: fondo,
        child: tieneAvatar
            ? Icon(Avatares.icono(usuario.avatarIcono),
                size: radio * 1.1, color: Colors.white)
            : Text(
                usuario.nombre.isNotEmpty
                    ? usuario.nombre[0].toUpperCase()
                    : '?',
                style: TextStyle(
                  fontSize: radio * 0.85,
                  fontWeight: FontWeight.bold,
                  color: AppTheme.texto,
                ),
              ),
      ),
    );
  }
}
