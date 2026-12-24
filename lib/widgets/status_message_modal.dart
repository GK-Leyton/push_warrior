import 'package:flutter/material.dart';

enum ModalType {
  success,
  error,
  info
}

class StatusMessageModal extends StatelessWidget {

  final String message;
  final ModalType type;

  const StatusMessageModal({
    super.key,
    required this.message,
    required this.type,
  });

  String getImage() {

    switch (type) {

      case ModalType.success:
        return "assets/success.gif";

      case ModalType.error:
        return "assets/error.gif";

      case ModalType.info:
        return "assets/info.gif";

    }

  }

  Color getColor() {

    switch (type) {

      case ModalType.success:
        return Colors.green;

      case ModalType.error:
        return Colors.red;

      case ModalType.info:
        return Colors.blue;

    }

  }

  @override
  Widget build(BuildContext context) {

    return Dialog(

      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
      ),

      child: Padding(

        padding: const EdgeInsets.all(20),

        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [

            /*Image.asset(
              getImage(),
              height: 120,
            ),*/

            const SizedBox(height: 20),

            Text(
              message,
              textAlign: TextAlign.center,
              style: const TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
              ),
            ),

            const SizedBox(height: 20),

            ElevatedButton(

              style: ElevatedButton.styleFrom(
                backgroundColor: getColor(),
              ),

              onPressed: () {
                Navigator.pop(context);
              },

              child: const Text("Aceptar"),

            )

          ],
        ),
      ),
    );
  }
}