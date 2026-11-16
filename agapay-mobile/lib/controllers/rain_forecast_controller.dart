import 'dart:async';
import 'package:flutter/foundation.dart';
import '../services/auth_api.dart';

DateTime _stamp(String value) {
  if (!RegExp(r'(Z|[+-]\d{2}:\d{2})$').hasMatch(value)) {
    throw const FormatException('Rain timestamp needs timezone');
  }
  return DateTime.parse(value).toUtc();
}

class RainOutlook {
  RainOutlook(Map<String, dynamic> json, String station) {
    stationId = json['station_id'] as String;
    checkedAt = _stamp(json['checked_at'] as String);
    if (stationId != station ||
        json['kind'] != 'provider_rain_forecast' ||
        !['available', 'unavailable'].contains(json['status'])) {
      throw const FormatException('Invalid rain forecast source');
    }
    available = json['status'] == 'available';
    windows = List<Map<String, dynamic>>.from(json['windows'] as List);
    if (!available) {
      if (windows.isNotEmpty) {
        throw const FormatException('Unavailable rain has values');
      }
      return;
    }
    fetchedAt = _stamp(json['fetched_at'] as String);
    validUntil = _stamp(json['valid_until'] as String);
    if (json['units'] != 'mm' ||
        windows.length != 3 ||
        fetchedAt!.isAfter(checkedAt) ||
        !validUntil!.isAfter(checkedAt) ||
        validUntil!.difference(fetchedAt!) > const Duration(minutes: 15)) {
      throw const FormatException('Expired or incomplete rain forecast');
    }
    DateTime? previousEnd;
    for (final row in windows) {
      final start = _stamp(row['start_at'] as String);
      final end = _stamp(row['end_at'] as String);
      final amount = row['precipitation_mm'],
          chance = row['probability_percent'];
      if (start.isBefore(checkedAt) ||
          end.difference(start) != const Duration(hours: 1) ||
          (previousEnd != null && start != previousEnd) ||
          amount is! num ||
          !amount.isFinite ||
          amount < 0 ||
          amount > 2000 ||
          chance is! num ||
          !chance.isFinite ||
          chance < 0 ||
          chance > 100) {
        throw const FormatException('Invalid forecast hour');
      }
      previousEnd = end;
    }
  }
  late final String stationId;
  late final bool available;
  late final DateTime checkedAt;
  DateTime? fetchedAt, validUntil;
  late final List<Map<String, dynamic>> windows;
}

class RainForecastController extends ChangeNotifier {
  RainForecastController(this.api);
  final AuthApi api;
  RainOutlook? data;
  String stationId = 'STATION_001';
  int? _owner;
  int _generation = 0;
  bool loading = false, _disposed = false, _foreground = true, _expired = true;
  Timer? _poll, _expiry;
  bool get available => _foreground && !_expired && data?.available == true;
  void _notify() {
    if (!_disposed) notifyListeners();
  }

  void _restart() {
    ++_generation;
    _poll?.cancel();
    _expiry?.cancel();
    data = null;
    loading = false;
    _expired = true;
    if (!_disposed && _foreground && _owner != null) {
      _poll = Timer.periodic(
        const Duration(minutes: 1),
        (_) => unawaited(refresh()),
      );
      unawaited(refresh());
    }
    _notify();
  }

  void setOwner(int? owner) {
    if (_owner == owner) return;
    _owner = owner;
    _restart();
  }

  void selectStation(String id) {
    if (stationId == id) return;
    stationId = id;
    _restart();
  }

  void setForeground(bool value) {
    if (_foreground == value) return;
    _foreground = value;
    _restart();
  }

  Future<void> refresh() async {
    if (_disposed || !_foreground || _owner == null || loading) return;
    final generation = ++_generation, station = stationId;
    final elapsed = Stopwatch()..start();
    loading = true;
    _notify();
    try {
      final raw = await api.request('rain-forecasts/$station');
      final next = RainOutlook(Map<String, dynamic>.from(raw as Map), station);
      if (_disposed || generation != _generation) return;
      data = next;
      _expired = true;
      _expiry?.cancel();
      if (next.available) {
        final remaining =
            next.validUntil!.difference(next.checkedAt) - elapsed.elapsed;
        if (remaining > Duration.zero) {
          _expired = false;
          _expiry = Timer(remaining, () {
            _expired = true;
            _notify();
          });
        }
      }
    } catch (_) {
      if (_disposed || generation != _generation) return;
      data = null;
      _expired = true;
      _expiry?.cancel();
    } finally {
      if (!_disposed && generation == _generation) {
        loading = false;
        _notify();
      }
    }
  }

  @override
  void dispose() {
    _disposed = true;
    ++_generation;
    _poll?.cancel();
    _expiry?.cancel();
    super.dispose();
  }
}
