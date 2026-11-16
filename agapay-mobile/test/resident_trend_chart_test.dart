import 'package:agapay_mobile/core/ui.dart';
import 'package:agapay_mobile/widgets/common/resident_trend_chart.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  final at = DateTime.utc(2026, 11, 14);
  test('chart uses elapsed time and rejects missing or reordered times', () {
    expect(
      residentChartPositions([
        at,
        at.add(const Duration(minutes: 1)),
        at.add(const Duration(minutes: 10)),
      ]),
      [0, .1, 1],
    );
    expect(residentChartPositions([at, null]), isNull);
    expect(residentChartPositions([at, at]), isNull);
    expect(
      residentChartPositions([at, at.subtract(const Duration(seconds: 1))]),
      isNull,
    );
    expect(residentChartTime(at), '08:00');
    expect(residentChartTime(at, seconds: true), '08:00:00');
  });
  for (final bars in [false, true]) {
    for (final dark in [false, true]) {
      testWidgets(
        'chart keeps zero distinct from missing, bars=$bars dark=$dark',
        (tester) async {
          tester.view.physicalSize = const Size(320, 600);
          tester.view.devicePixelRatio = 1;
          tester.platformDispatcher.textScaleFactorTestValue = 2;
          addTearDown(tester.view.resetPhysicalSize);
          addTearDown(tester.view.resetDevicePixelRatio);
          addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
          final semantics = tester.ensureSemantics();
          await tester.pumpWidget(
            MaterialApp(
              theme: dark ? AppTheme.dark : AppTheme.light,
              home: Scaffold(
                body: ResidentTrendChart(
                  values: const [0, null, 2.8],
                  times: [
                    at,
                    at.add(const Duration(hours: 1)),
                    at.add(const Duration(hours: 4)),
                  ],
                  unit: 'mm',
                  bars: bars,
                ),
              ),
            ),
          );
          expect(
            find.bySemanticsLabel(
              '08:00: 0.0 mm. 09:00: unavailable. 12:00: 2.8 mm',
            ),
            findsOneWidget,
          );
          expect(find.text('View timestamped data'), findsNothing);
          expect(tester.takeException(), isNull);
          semantics.dispose();
        },
      );
    }
  }
  testWidgets('invalid timestamps do not render a misleading chart', (
    tester,
  ) async {
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ResidentTrendChart(
            values: const [0, 1],
            times: [at, null],
            unit: 'cm',
          ),
        ),
      ),
    );
    expect(find.text('Time unavailable'), findsOneWidget);
  });
  testWidgets('hourly rain forecast labels retain interval meaning and zero', (
    tester,
  ) async {
    final semantics = tester.ensureSemantics();
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ResidentTrendChart(
            values: const [0, 1.2, 2.4],
            times: [
              at,
              at.add(const Duration(hours: 1)),
              at.add(const Duration(hours: 2)),
            ],
            timeLabels: const ['07–08', '08–09', '09–10'],
            unit: 'mm',
            bars: true,
            maximumGap: const Duration(hours: 1),
          ),
        ),
      ),
    );
    expect(
      find.bySemanticsLabel('07–08: 0.0 mm. 08–09: 1.2 mm. 09–10: 2.4 mm'),
      findsOneWidget,
    );
    expect(tester.takeException(), isNull);
    semantics.dispose();
  });
}
