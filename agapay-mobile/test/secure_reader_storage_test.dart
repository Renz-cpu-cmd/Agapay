import 'dart:async';
import 'package:agapay_mobile/services/reader_cache.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  const channel = MethodChannel('plugins.it_nomads.com/flutter_secure_storage');
  final messenger =
      TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
  final calls = <MethodCall>[];
  const storage = SecureReaderCacheStorage();

  setUp(() {
    calls.clear();
  });
  tearDown(() {
    messenger.setMockMethodCallHandler(channel, null);
  });

  for (final method in ['read', 'write']) {
    testWidgets(
      'slow encrypted $method completes after the old startup deadline',
      (tester) async {
        messenger.setMockMethodCallHandler(channel, (call) async {
          calls.add(call);
          await Future<void>.delayed(const Duration(seconds: 4));
          return method == 'read' ? 'encrypted reader result' : null;
        });
        var completed = false;
        final operation = method == 'read'
            ? storage.read('test_reader')
            : storage.write('test_reader', 'test data');
        operation.then((_) => completed = true);
        await tester.pump();
        await tester.pump(const Duration(seconds: 3));
        expect(completed, isFalse);
        await tester.pump(const Duration(seconds: 1));
        await operation;
        expect(completed, isTrue);
        expect(calls.map((call) => call.method), [method]);
        final options = (calls.single.arguments as Map)['options'] as Map;
        expect(options['resetOnError'], 'false');
        expect(options['storageNamespace'], '');
      },
    );
  }

  test(
    'a device key error propagates without clearing encrypted data',
    () async {
      final existing = {'other_owner': 'preserved ciphertext'};
      messenger.setMockMethodCallHandler(channel, (call) async {
        calls.add(call);
        final options = (call.arguments as Map)['options'] as Map;
        // Model the plugin's documented reset-on-error contract.
        if (options['resetOnError'] == 'true') existing.clear();
        throw PlatformException(code: 'test_keystore_unavailable');
      });
      await expectLater(
        storage.read('test_reader'),
        throwsA(isA<PlatformException>()),
      );
      expect(existing, {'other_owner': 'preserved ciphertext'});
      expect(calls.map((call) => call.method), ['read']);
    },
  );

  testWidgets('unresponsive native storage still has a bounded deadline', (
    tester,
  ) async {
    final native = Completer<String?>();
    messenger.setMockMethodCallHandler(channel, (call) {
      calls.add(call);
      return native.future;
    });
    final result = expectLater(
      storage.read('test_reader'),
      throwsA(isA<TimeoutException>()),
    );
    await tester.pump();
    await tester.pump(const Duration(seconds: 15));
    await result;
    native.complete(null);
    await tester.pump();
    expect(calls.map((call) => call.method), ['read']);
  });
}
