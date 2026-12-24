import 'package:firebase_auth/firebase_auth.dart';
import 'package:google_sign_in/google_sign_in.dart';

class AuthService {

  final FirebaseAuth _auth = FirebaseAuth.instance;

  /// LOGIN CON EMAIL
  Future<User?> loginWithEmail(String email, String password) async {

    try {

      final credential = await _auth.signInWithEmailAndPassword(
        email: email,
        password: password,
      );

      return credential.user;

    } catch (e) {

      print("Error login: $e");
      return null;

    }

  }

  /// REGISTRO CON EMAIL
  Future<User?> registerWithEmail(String email, String password) async {

    try {

      final credential = await _auth.createUserWithEmailAndPassword(
        email: email,
        password: password,
      );

      return credential.user;

    } catch (e) {

      print("Error registro: $e");
      return null;

    }

  }

  /// LOGIN CON GOOGLE
  Future<User?> signInWithGoogle() async {

    try {

      final GoogleSignInAccount? googleUser = await GoogleSignIn().signIn();

      if (googleUser == null) return null;

      final GoogleSignInAuthentication googleAuth =
          await googleUser.authentication;

      final credential = GoogleAuthProvider.credential(
        accessToken: googleAuth.accessToken,
        idToken: googleAuth.idToken,
      );

      final userCredential =
          await _auth.signInWithCredential(credential);

      return userCredential.user;

    } catch (e) {

      print("Error google login: $e");
      return null;

    }

  }

  /// CERRAR SESION
  Future<void> logout() async {

    await GoogleSignIn().signOut();
    await _auth.signOut();

  }

  /// USUARIO ACTUAL
  User? get currentUser {

    return _auth.currentUser;

  }

}