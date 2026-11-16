import 'dart:convert';
import 'package:agapay_mobile/models/sos_request.dart';
import 'package:agapay_mobile/controllers/app_controller.dart';
import 'package:agapay_mobile/models/account.dart';
import 'package:agapay_mobile/services/auth_api.dart';
import 'package:agapay_mobile/widgets/common/sos_receipt.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'support/accounts.dart';

void main() {
  test(
    'legacy review is not readiness; readiness proof survives JSON storage',
    () {
      final old = practiceSos(
        status: 'ACKNOWLEDGED',
        fields: {'location_source': 'manual'},
      );
      expect(SosRequest.fromJson(old).officerReady, false);
      expect(SosRequest.fromJson(old).displayStatus, 'Under review');
      final approved = {
        ...old,
        'officer_ready_confirmed': true,
        'officer_ready_confirmed_by': 'Admin',
        'officer_ready_confirmed_at': '2026-11-15T00:01:00Z',
      };
      final restored = SosRequest.fromJson(
        (jsonDecode(jsonEncode(approved)) as Map).cast<String, dynamic>(),
      );
      expect(restored.officerReady, true);
      expect(restored.displayStatus, 'Approved');
      expect(
        SosRequest.fromJson({
          ...old,
          'officer_ready_confirmed': true,
        }).officerReady,
        false,
      );
    },
  );

  testWidgets(
    'receipt displays approval only after explicit admin readiness and marks cached proof last-known',
    (tester) async {
      final app = AppController(
        locationSource: TestLocationSource(),
        preferenceStorage: MemoryProductPreferences(),
        sosStorage: MemorySosDrafts(),
        authApi: AuthApi(
          readerStorage: MemoryReaderStorage(),
          storage: MemoryTokens(),
          client: MockClient((_) async => http.Response('{}', 503)),
        ),
      );
      app.user = Account.fromJson(resident());
      app.sos.syncedAt = DateTime.now();
      final old = practiceSos(
        status: 'ACKNOWLEDGED',
        fields: {'location_source': 'manual'},
      );
      Future<void> show(Map<String, dynamic> data) async {
        await tester.pumpWidget(
          AppScope(
            controller: app,
            child: MaterialApp(
              home: Scaffold(
                body: SosReceiptCard(item: SosRequest.fromJson(data)),
              ),
            ),
          ),
        );
      }

      await show(old);
      expect(find.text('APPROVED'), findsNothing);
      expect(find.text('Waiting for an available officer'), findsOneWidget);
      final ready = {
        ...old,
        'officer_ready_confirmed': true,
        'officer_ready_confirmed_by': 'Admin',
        'officer_ready_confirmed_at': '2026-11-15T00:01:00Z',
      };
      await show(ready);
      expect(find.text('APPROVED'), findsOneWidget);
      expect(find.text('Admin confirmed an officer is ready'), findsOneWidget);
      app.sos.fromCache = true;
      await show(ready);
      expect(find.text('LAST KNOWN · APPROVED'), findsOneWidget);
      expect(find.text('Officer readiness needs rechecking'), findsOneWidget);
      await tester.pumpWidget(const SizedBox.shrink());
      app.dispose();
    },
  );
}
