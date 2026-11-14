import 'package:agapay_mobile/core/ui.dart';
import 'package:flutter_test/flutter_test.dart';
import '../tools/home_redesign_preview.dart';
import 'package:agapay_mobile/navigation/app_routes.dart';
import 'support/accounts.dart';

void main() {
  testWidgets('preview banner and theme control work above every route', (
    tester,
  ) async {
    final app = fixtureController();
    await app.login('resident@example.com', 'preview');
    await tester.pumpWidget(ResidentPreviewApp(app));
    await tester.pump();
    expect(tester.takeException(), isNull);
    expect(find.textContaining('Sample data'), findsOneWidget);
    await tester.tap(find.byIcon(Icons.dark_mode));
    await tester.pumpAndSettle();
    expect(app.theme.mode, ThemeMode.dark);
    final navigator = tester.state<NavigatorState>(
      find.byType(Navigator).first,
    );
    navigator.push(
      MaterialPageRoute<void>(
        builder: (_) => const Scaffold(body: Text('Preview detail')),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('Preview detail'), findsOneWidget);
    expect(find.textContaining('Sample data'), findsOneWidget);
    expect(tester.takeException(), isNull);
    navigator.pop();
    await tester.pumpAndSettle();
    await app.logout();
    navigator.pushNamedAndRemoveUntil(AppRoutes.login, (_) => false);
    await tester.pumpAndSettle();
    expect(find.text('LOG IN'), findsOneWidget);
    expect(tester.takeException(), isNull);
    await tester.pumpWidget(const SizedBox.shrink());
    app.dispose();
  });
}
