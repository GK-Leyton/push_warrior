class ImageUtils {
  static String noCache(String url) {
    if (url.isEmpty) return url;
    return "$url?v=${DateTime.now().millisecondsSinceEpoch}";
  }
}