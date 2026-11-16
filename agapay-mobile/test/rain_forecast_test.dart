import 'dart:async';
import 'package:flutter_test/flutter_test.dart';
import 'package:agapay_mobile/controllers/rain_forecast_controller.dart';
import 'package:agapay_mobile/services/auth_api.dart';

Map<String, dynamic> fixture() => {
  'station_id': 'STATION_001',
  'kind': 'provider_rain_forecast',
  'status': 'available',
  'units': 'mm',
  'checked_at': '2026-11-15T15:30:00Z',
  'fetched_at': '2026-11-15T15:29:00Z',
  'valid_until': '2026-11-15T15:44:00Z',
  'windows': [
    for (final hour in [16, 17, 18])
      <String, dynamic>{
        'start_at': '2026-11-15T$hour:00:00Z',
        'end_at': '2026-11-15T${hour + 1}:00:00Z',
        'precipitation_mm': 0.0,
        'probability_percent': 0,
      },
  ],
};

class Api extends AuthApi {
  Completer<dynamic>? pending;
  @override
  Future<dynamic> request(
    String path, {
    String method = 'GET',
    Map<String, dynamic>? body,
    bool authenticated = true,
  }) async => pending == null ? fixture() : pending!.future;
}

void main() {
  test(
    'zero forecast is valid; missing values, wrong station and naive times rejected',
    () {
      expect(
        RainOutlook(fixture(), 'STATION_001').windows.first['precipitation_mm'],
        0,
      );
      final missing = fixture();
      (missing['windows'] as List).first['precipitation_mm'] = null;
      expect(() => RainOutlook(missing, 'STATION_001'), throwsFormatException);
      expect(() => RainOutlook(fixture(), 'OTHER'), throwsFormatException);
      final naive = fixture()..['checked_at'] = '2026-11-15T15:30:00';
      expect(() => RainOutlook(naive, 'STATION_001'), throwsFormatException);
    },
  );
  test('past intervals and expired data are rejected', () {
    final expired = fixture()..['valid_until'] = '2026-11-15T15:29:00Z';
    expect(() => RainOutlook(expired, 'STATION_001'), throwsFormatException);
    final past = fixture();
    (past['windows'] as List).first['start_at'] = '2026-11-15T15:00:00Z';
    expect(() => RainOutlook(past, 'STATION_001'), throwsFormatException);
  });
  test(
    'logout invalidates an in-flight rain response and clears data',
    () async {
      final api = Api()..pending = Completer<dynamic>();
      final c = RainForecastController(api);
      c.setOwner(1);
      c.setOwner(null);
      api.pending!.complete(fixture());
      await Future<void>.delayed(Duration.zero);
      expect(c.data, isNull);
      expect(c.available, false);
      c.dispose();
    },
  );
  test(
    'backgrounding removes current values; foreground can refresh',
    () async {
      final c = RainForecastController(Api());
      c.setOwner(1);
      await Future<void>.delayed(Duration.zero);
      expect(c.available, true);
      c.setForeground(false);
      expect(c.available, false);
      expect(c.data, isNull);
      c.setForeground(true);
      await Future<void>.delayed(Duration.zero);
      expect(c.available, true);
      c.dispose();
    },
  );
}
