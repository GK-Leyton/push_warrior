/// URLs por defecto para cuando un admin crea contenido sin subir su propio asset.
///
/// Apuntan a `placeholders/...` dentro del repo de assets de GitHub.
/// El admin debe subir una vez (manualmente o vía la propia app) los siguientes
/// archivos para que las imágenes carguen:
///
///   placeholders/bioma.gif
///   placeholders/monstruo_portada.png
///   placeholders/monstruo_idle.gif
///   placeholders/monstruo_attack.gif
///   placeholders/monstruo_damage.gif
///   placeholders/monstruo_death.gif
///
/// Si no existen, los `Image.network` saldrán rotos pero los documentos se
/// guardan igualmente.
class AssetDefaults {
  static const String _base =
      'https://raw.githubusercontent.com/GK-Leyton/push_warrior_assets/main/placeholders';

  static const String biomaGif = '$_base/bioma.gif';

  static const String monstruoPortada = '$_base/monstruo_portada.png';
  static const String monstruoIdle    = '$_base/monstruo_idle.gif';
  static const String monstruoAttack  = '$_base/monstruo_attack.gif';
  static const String monstruoDamage  = '$_base/monstruo_damage.gif';
  static const String monstruoDeath   = '$_base/monstruo_death.gif';
}
