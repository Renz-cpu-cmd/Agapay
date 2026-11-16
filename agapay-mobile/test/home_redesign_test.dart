import 'package:agapay_mobile/core/ui.dart';
import 'package:agapay_mobile/screens/home/home_screen.dart';
import 'package:agapay_mobile/widgets/common/monitoring_cards.dart';
import 'package:agapay_mobile/widgets/common/water_depth_dial.dart';
import 'package:agapay_mobile/widgets/common/water_level_gauge.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'support/accounts.dart';

void main() {
  setUpAll(() async {
    for (final name in ['Inter', 'Outfit', 'JetBrainsMono']) {
      await (FontLoader(
        name,
      )..addFont(rootBundle.load('assets/fonts/$name.ttf'))).load();
    }
    await (FontLoader(
      'MaterialIcons',
    )..addFont(rootBundle.load('fonts/MaterialIcons-Regular.otf'))).load();
  });

  for (final width in [360.0, 412.0]) {
    for (final dark in [false, true]) {
      for (final scale in [1.0, 2.0]) {
        testWidgets('Home at ${width}dp, text $scale, dark=$dark', (
          tester,
        ) async {
          tester.view.physicalSize = Size(width, 900);
          tester.view.devicePixelRatio = 1;
          tester.platformDispatcher.textScaleFactorTestValue = scale;
          addTearDown(tester.view.resetPhysicalSize);
          addTearDown(tester.view.resetDevicePixelRatio);
          addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
          final app = fixtureController(
            monitoringChanges: {'observation_tier': 'WARNING'},
          );
          await app.login('resident@example.com', 'synthetic-password');
          await tester.pumpWidget(
            RepaintBoundary(
              key: const ValueKey('home-redesign-preview'),
              child: AppScope(
                controller: app,
                child: MaterialApp(
                  debugShowCheckedModeBanner: false,
                  theme: dark ? AppTheme.dark : AppTheme.light,
                  home: const Scaffold(body: HomeScreen()),
                ),
              ),
            ),
          );
          await tester.pump(const Duration(seconds: 1));
          expect(tester.takeException(), isNull);
          expect(find.byType(WaterDepthDial), findsOneWidget);
          expect(
            tester.widget<WaterLevelGauge>(find.byType(WaterLevelGauge)).level,
            95.8,
          );
          expect(find.byType(ChartCard), findsNWidgets(3));
          expect(find.text('Observed · WARNING'), findsOneWidget);
          expect(find.text('Water level'), findsOneWidget);
          expect(find.text('Depth forecast'), findsOneWidget);
          expect(find.text('Rainfall'), findsOneWidget);
          if (const bool.fromEnvironment('CAPTURE_HOME_REDESIGN') &&
              scale == 1) {
            await expectLater(
              find.byKey(const ValueKey('home-redesign-preview')),
              matchesGoldenFile(
                '../build/home-redesign/${width.toInt()}-${dark ? 'dark' : 'light'}-home.png',
              ),
            );
            await tester.ensureVisible(find.text('Water level'));
            await tester.pump(const Duration(milliseconds: 300));
            await expectLater(
              find.byKey(const ValueKey('home-redesign-preview')),
              matchesGoldenFile(
                '../build/home-redesign/${width.toInt()}-${dark ? 'dark' : 'light'}-charts.png',
              ),
            );
          }
          expect(tester.takeException(), isNull);
          await tester.pumpWidget(const SizedBox.shrink());
          app.dispose();
        });
      }
    }
  }
}
