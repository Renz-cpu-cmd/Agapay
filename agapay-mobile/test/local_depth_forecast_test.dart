import 'dart:async';
import 'package:flutter_test/flutter_test.dart';
import 'package:agapay_mobile/controllers/forecast_controller.dart';
import 'package:agapay_mobile/services/auth_api.dart';
import 'support/predictions.dart';

Map<String, dynamic> localFixture() {
  final p = predictionFixture(status: 'available', source: 'model');
  for (final field in [
    'forecast_id',
    'deployment_version',
    'configuration_hash',
    'model_card_id',
    'reference_datum',
    'data_cutoff',
    'measurement_source',
    'ingress_identity',
    'registry_version',
    'uncertainty',
  ]) {
    p.remove(field);
  }
  p['preview_allowed'] = false;
  final points = p['forecasts'] as List;
  for (var i = 0; i < 3; i++) {
    points[i]['water_depth_cm'] = 3.8 - i * .5;
    points[i]['lower_depth_cm'] = null;
    points[i]['upper_depth_cm'] = null;
  }
  return {
    'kind': 'local_depth_forecast',
    'scope': 'local_defense',
    'station_id': 'STATION_001',
    'source_class': 'physical_bench',
    'configuration_hash': 'a' * 64,
    'publication_eligible': false,
    'station1_qualified': false,
    'prediction': p,
  };
}

class LocalApi extends AuthApi {
  Map<String, dynamic>? reply;
  String? path;
  Completer<dynamic>? pending;
  @override
  Future<dynamic> request(
    String path, {
    String method = 'GET',
    Map<String, dynamic>? body,
    bool authenticated = true,
  }) async {
    this.path = path;
    return pending == null ? reply ?? localFixture() : pending!.future;
  }
}

void main() {
  test(
    'local output rejects future, stale and mismatched horizon timestamps',
    () async {
      for (final fault in [
        'future',
        'stale',
        'horizon',
        'ttl',
        'basis',
        'version',
      ]) {
        final api = LocalApi()..reply = localFixture();
        final p = api.reply!['prediction'] as Map<String, dynamic>;
        final input = DateTime.parse(p['input_last_recorded_at'] as String);
        switch (fault) {
          case 'future':
            p['generated_at'] = input
                .add(const Duration(seconds: 1))
                .toIso8601String();
          case 'stale':
            p['input_last_recorded_at'] = input
                .subtract(const Duration(minutes: 3))
                .toIso8601String();
          case 'horizon':
            (p['forecasts'] as List).first['target_at'] = input
                .add(const Duration(minutes: 31))
                .toIso8601String();
          case 'ttl':
            p['valid_until'] = input
                .add(const Duration(seconds: 61))
                .toIso8601String();
          case 'basis':
            p['timestamp_basis'] = 'synthetic';
          case 'version':
            p['model_version'] = 'unknown-model';
        }
        final c = ForecastController(api, localDefense: true);
        await c.setOwner(1);
        expect(c.available, false, reason: fault);
        expect(c.data, isNull, reason: fault);
        c.dispose();
      }
    },
  );
  test(
    'explicit local build reads live model route without publication or samples',
    () async {
      final api = LocalApi();
      final c = ForecastController(api, localDefense: true);
      await c.setOwner(1);
      expect(api.path, 'defense-depth-forecasts/STATION_001');
      expect(c.available, true, reason: c.error);
      expect(c.data!.points.first.waterDepthCm, 3.8);
      expect(c.previewAllowed, false);
      await c.setPreview(true);
      expect(c.preview, false);
      c.dispose();
    },
  );
  test(
    'local view rejects false qualification and wrong station metadata',
    () async {
      for (final field in [
        'publication_eligible',
        'station1_qualified',
        'station_id',
      ]) {
        final api = LocalApi()..reply = localFixture();
        api.reply![field] = field == 'station_id' ? 'OTHER' : true;
        final c = ForecastController(api, localDefense: true);
        await c.setOwner(1);
        expect(c.available, false);
        expect(c.data, isNull);
        c.dispose();
      }
    },
  );
  test(
    'local result arriving after logout cannot restore the depth chart',
    () async {
      final api = LocalApi()..pending = Completer<dynamic>();
      final c = ForecastController(api, localDefense: true);
      final waiting = c.setOwner(1);
      await c.setOwner(null);
      api.pending!.complete(localFixture());
      await waiting;
      expect(c.data, isNull);
      expect(c.available, false);
      c.dispose();
    },
  );
}
