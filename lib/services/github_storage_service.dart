import 'dart:convert';
import 'dart:io';
import 'package:flutter_dotenv/flutter_dotenv.dart';
import 'package:http/http.dart' as http;

class GithubStorageService {

  final String owner = "GK-Leyton";
  final String repo = "push_warrior_assets";
  final String branch = "main";

  final String token = dotenv.env['GITHUB_TOKEN']!;

  /// Obtener SHA del archivo si ya existe
  Future<String?> obtenerSha(String path) async {

    final url = Uri.parse(
      "https://api.github.com/repos/$owner/$repo/contents/$path?ref=$branch",
    );

    final response = await http.get(
      url,
      headers: {
        "Authorization": "token $token",
      },
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return data["sha"];
    }

    return null;
  }

  /// Subir archivo o reemplazar si ya existe
  Future<String> subirArchivo(File file, String path) async {

    List<int> bytes = await file.readAsBytes();
    String base64File = base64Encode(bytes);

    final sha = await obtenerSha(path);

    final url = Uri.parse(
      "https://api.github.com/repos/$owner/$repo/contents/$path",
    );

    Map<String, dynamic> body = {
      "message": "update asset",
      "content": base64File,
      "branch": branch
    };

    /// Si el archivo existe, GitHub exige el SHA
    if (sha != null) {
      body["sha"] = sha;
    }

    final response = await http.put(
      url,
      headers: {
        "Authorization": "token $token",
        "Content-Type": "application/json"
      },
      body: jsonEncode(body),
    );

    if (response.statusCode == 200 || response.statusCode == 201) {

      /// URL directa del asset
      return "https://raw.githubusercontent.com/$owner/$repo/$branch/$path";

    } else {

      throw Exception("Error subiendo archivo: ${response.body}");

    }
  }
}