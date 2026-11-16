import 'dart:async';
import 'package:agapay_mobile/core/ui.dart';
import 'package:agapay_mobile/models/response_resource.dart';
import 'package:agapay_mobile/models/shelter_destination.dart';
import 'package:agapay_mobile/screens/map/shelter_explorer.dart';
import 'package:agapay_mobile/widgets/maps/agapay_google_map.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:geolocator/geolocator.dart';
import 'support/accounts.dart';
import 'response_resources_test.dart' show resource;

Position fix(double latitude, {DateTime? at}) => Position(
  latitude: latitude,
  longitude: 120.565,
  timestamp: at ?? DateTime.now(),
  accuracy: 8,
  altitude: 0,
  altitudeAccuracy: 0,
  heading: 0,
  headingAccuracy: 0,
  speed: 0,
  speedAccuracy: 0,
);

Future<AppController> mount(
  WidgetTester tester,
  Future<Position> Function() capture, {
  bool dark = false,
  double scale = 1,
}) async {
  tester.view.physicalSize = const Size(360, 900);
  tester.view.devicePixelRatio = 1;
  tester.platformDispatcher.textScaleFactorTestValue = scale;
  addTearDown(tester.view.resetPhysicalSize);
  addTearDown(tester.view.resetDevicePixelRatio);
  addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
  final app = fixtureController();
  await app.login('resident@example.com', 'shelter-test');
  await tester.pumpWidget(
    AppScope(
      controller: app,
      child: MaterialApp(
        theme: dark ? AppTheme.dark : AppTheme.light,
        home: Scaffold(
          body: SingleChildScrollView(
            child: ShelterExplorer(captureLocation: capture),
          ),
        ),
      ),
    ),
  );
  await tester.pump();
  return app;
}

AgapayGoogleMap map(WidgetTester tester) =>
    tester.widget(find.byType(AgapayGoogleMap));
Future<void> finish(WidgetTester tester, AppController app) async {
  expect(tester.takeException(), isNull);
  await tester.pumpWidget(const SizedBox.shrink());
  app.dispose();
}

void main() {
  test(
    'owner destinations use campus gates without inventing live availability',
    () {
      final places = ShelterDestination.fromResources([]);
      expect(places.map((s) => s.name), ['UCNHS', 'UCU']);
      expect(places.first.latitude, 15.9776252);
      expect(places.last.longitude, 120.5601377);
      expect(places.map((s) => s.capacityLabel), ['—/300', '—/200']);
      expect(
        places.every(
          (s) => s.status(DateTime.now(), cached: true) == 'Unconfirmed',
        ),
        isTrue,
      );
      for (final state in ['inactive', 'full']) {
        final raw = resource(state: state)..['id'] = 'UCU';
        final ucu = ShelterDestination.fromResources([
          ResponseResource.fromJson(raw),
        ]).last;
        expect(ucu.canNavigate(DateTime.now(), cached: false), isFalse);
      }
      final raw = resource()..['id'] = 'UCU';
      final ucu = ShelterDestination.fromResources([
        ResponseResource.fromJson(raw),
      ]).last;
      expect(ucu.canNavigate(DateTime.now(), cached: true), isFalse);
    },
  );

  test(
    'known nominal capacity never implies checked occupancy or availability',
    () {
      final raw = resource()..['id'] = 'UCU';
      (raw['data'] as Map)['capacity'] = 200;
      (raw['data'] as Map)['occupancy'] = null;
      final shelter = ShelterDestination.fromResources([
        ResponseResource.fromJson(raw),
      ]).last;
      expect(shelter.capacityLabel, '—/200');
      expect(shelter.status(DateTime.now(), cached: false), 'Unconfirmed');
      expect(shelter.canNavigate(DateTime.now(), cached: false), isFalse);
    },
  );

  test(
    'stale or future occupancy cannot claim availability or create a shelter route',
    () {
      final now = DateTime.now();
      for (final at in [
        now.subtract(const Duration(minutes: 31)),
        now.add(const Duration(minutes: 1)),
      ]) {
        final raw = resource()..['id'] = 'UCU';
        (raw['data'] as Map)['capacity_observed_at'] = at
            .toUtc()
            .toIso8601String();
        final shelter = ShelterDestination.fromResources([
          ResponseResource.fromJson(raw),
        ]).last;
        expect(shelter.status(now, cached: false), 'Unconfirmed');
        expect(shelter.canNavigate(now, cached: false), isFalse);
        expect(shelter.capacityLabel, '5/20');
      }
    },
  );

  for (final dark in [false, true]) {
    for (final scale in [1.0, 2.0]) {
      testWidgets(
        'capacity is above map and a full shelter cannot route, dark=$dark scale=$scale',
        (tester) async {
          var captures = 0;
          final app = await mount(
            tester,
            () async {
              captures++;
              return fix(15.976);
            },
            dark: dark,
            scale: scale,
          );
          final rows = [
            for (final (id, occupancy) in [('UCNHS', 100), ('UCU', 4)])
              ResponseResource.fromJson({
                ...resource(),
                'id': id,
                'data': {
                  ...resource()['data'] as Map,
                  'name': id,
                  'capacity': 100,
                  'occupancy': occupancy,
                  'capacity_observed_at': DateTime.now()
                      .toUtc()
                      .toIso8601String(),
                },
              }),
          ];
          app.resources.items['shelter'] = rows;
          app.resources.cached['shelter'] = false;
          app.resources.checkedAt['shelter'] = DateTime.now();
          app.resources.errors.remove('shelter');
          app.notifyListeners();
          await tester.pump();
          expect(find.text('Available'), findsOneWidget);
          expect(find.text('Unavailable'), findsOneWidget);
          expect(
            tester.getTopLeft(find.text('4/100')).dy,
            lessThan(tester.getTopLeft(find.byType(AgapayGoogleMap)).dy),
          );
          expect(
            tester.getTopLeft(find.text('100/100')).dy,
            lessThan(tester.getTopLeft(find.byType(AgapayGoogleMap)).dy),
          );
          await tester.tap(find.byKey(const ValueKey('shelter-choice-UCNHS')));
          await tester.pump();
          expect(captures, 0);
          expect(map(tester).route, isNull);
          await tester.tap(find.byKey(const ValueKey('shelter-choice-UCU')));
          await tester.pump();
          expect(captures, 1);
          expect(map(tester).route, isNotNull);
          await finish(tester, app);
        },
      );
      testWidgets(
        'tap shelter traces from captured location, dark=$dark scale=$scale',
        (tester) async {
          var captures = 0;
          final app = await mount(
            tester,
            () async {
              captures++;
              return fix(15.976);
            },
            dark: dark,
            scale: scale,
          );
          expect(map(tester).route, isNull);
          expect(map(tester).markers.map((m) => m.id), ['UCNHS', 'UCU']);
          await tester.tap(find.byKey(const ValueKey('shelter-choice-UCU')));
          await tester.pump();
          final route = map(tester).route!;
          expect(captures, 1);
          expect(route.origin.latitude, 15.976);
          expect(route.destination.latitude, 15.9817381);
          expect(route.travelMode, 'WALKING');
          expect(map(tester).selectedMarkerId, 'UCU');
          map(tester).onRouteUpdate!(
            AgapayGoogleMapRouteUpdate(
              id: route.id,
              status: 'ready',
              distanceMeters: 850,
              durationSeconds: 660,
            ),
          );
          await tester.pump();
          expect(find.text('850 m · 11 min'), findsOneWidget);
          expect(find.text('Unconfirmed'), findsNWidgets(2));
          expect(
            find.text('Use GPS for generic walking directions'),
            findsNothing,
          );
          await tester.ensureVisible(find.text('Open Maps'));
          expect(tester.takeException(), isNull);
          await finish(tester, app);
        },
      );
    }
  }

  testWidgets(
    'changing shelters ignores an earlier location response and route callback',
    (tester) async {
      final first = Completer<Position>(), second = Completer<Position>();
      var captures = 0;
      final app = await mount(
        tester,
        () => ++captures == 1 ? first.future : second.future,
      );
      await tester.tap(find.byKey(const ValueKey('shelter-choice-UCNHS')));
      await tester.pump();
      await tester.tap(find.byKey(const ValueKey('shelter-choice-UCU')));
      await tester.pump();
      first.complete(fix(15.971));
      await tester.pump();
      expect(map(tester).route, isNull);
      second.complete(fix(15.975));
      await tester.pump();
      final oldRoute = map(tester).route!;
      final oldCallback = map(tester).onRouteUpdate!;
      expect(oldRoute.origin.latitude, 15.975);
      await tester.tap(find.byKey(const ValueKey('shelter-choice-UCNHS')));
      await tester.pump();
      oldCallback(
        AgapayGoogleMapRouteUpdate(
          id: oldRoute.id,
          status: 'ready',
          distanceMeters: 1,
          durationSeconds: 1,
        ),
      );
      await tester.pump();
      expect(map(tester).route!.destination.latitude, 15.9776252);
      expect(find.text('1 m · 1 min'), findsNothing);
      await finish(tester, app);
    },
  );

  testWidgets(
    'location failure keeps shelter map and address without a fake origin',
    (tester) async {
      final app = await mount(tester, () async => throw Exception('denied'));
      await tester.tap(find.byKey(const ValueKey('shelter-choice-UCU')));
      await tester.pump();
      expect(map(tester).route, isNull);
      expect(
        map(tester).markers.where((m) => m.id == 'resident-origin'),
        isEmpty,
      );
      expect(
        find.text('Location unavailable. Use the shelter address.'),
        findsOneWidget,
      );
      expect(
        find.text(ShelterDestination.approved.last.address),
        findsOneWidget,
      );
      await finish(tester, app);
    },
  );

  testWidgets('known full shelters do not capture GPS', (tester) async {
    var calls = 0;
    final app = await mount(tester, () async {
      calls++;
      return fix(15.975);
    });
    final full = resource(state: 'full')..['id'] = 'UCU';
    (full['data'] as Map)['capacity_observed_at'] = DateTime.now()
        .toUtc()
        .toIso8601String();
    app.resources.items['shelter'] = [ResponseResource.fromJson(full)];
    app.resources.cached['shelter'] = false;
    app.resources.errors.remove('shelter');
    app.resources.checkedAt['shelter'] = DateTime.now();
    app.notifyListeners();
    await tester.pump();
    await tester.tap(find.byKey(const ValueKey('shelter-choice-UCU')));
    await tester.pump();
    expect(calls, 0);
    expect(map(tester).route, isNull);
    expect(find.text('Unavailable'), findsOneWidget);
    await finish(tester, app);
  });

  testWidgets(
    'an old GPS fix is rejected instead of tracing from a stale location',
    (tester) async {
      final app = await mount(
        tester,
        () async => fix(
          15.975,
          at: DateTime.now().subtract(const Duration(minutes: 3)),
        ),
      );
      await tester.tap(find.byKey(const ValueKey('shelter-choice-UCNHS')));
      await tester.pump();
      expect(map(tester).route, isNull);
      expect(
        find.text('Location unavailable. Use the shelter address.'),
        findsOneWidget,
      );
      await finish(tester, app);
    },
  );

  testWidgets('turning location off prevents capture and clears the route', (
    tester,
  ) async {
    var calls = 0;
    final app = await mount(tester, () async {
      calls++;
      return fix(15.975);
    });
    await tester.tap(find.byKey(const ValueKey('shelter-choice-UCU')));
    await tester.pump();
    expect(map(tester).route, isNotNull);
    await app.updateSettings(location: false);
    await tester.pump();
    expect(map(tester).route, isNull);
    expect(
      map(tester).markers.where((m) => m.id == 'resident-origin'),
      isEmpty,
    );
    await tester.tap(find.byKey(const ValueKey('shelter-choice-UCNHS')));
    await tester.pump();
    expect(calls, 1);
    expect(find.text('Turn on location in Profile'), findsOneWidget);
    await finish(tester, app);
  });

  testWidgets('signing out discards a pending location result', (tester) async {
    final pending = Completer<Position>();
    final app = await mount(tester, () => pending.future);
    await tester.tap(find.byKey(const ValueKey('shelter-choice-UCU')));
    await tester.pump();
    await app.logout();
    await tester.pump();
    pending.complete(fix(15.975));
    await tester.pump();
    expect(map(tester).route, isNull);
    expect(
      map(tester).markers.where((m) => m.id == 'resident-origin'),
      isEmpty,
    );
    await finish(tester, app);
  });
}
