import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// Keep the existing namespace and ciphers. A transient device error must never
/// erase unrelated sessions, drafts, preferences or encrypted reader data.
const deviceSecureStorage = FlutterSecureStorage(
  aOptions: AndroidOptions(resetOnError: false),
);
