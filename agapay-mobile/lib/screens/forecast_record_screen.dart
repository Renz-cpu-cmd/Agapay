import 'dart:async';
import '../core/ui.dart';
import '../models/prediction.dart';
import '../widgets/common/resident_trend_chart.dart';

class ForecastRecordScreen extends StatefulWidget {
  const ForecastRecordScreen({required this.id, super.key});
  final String id;
  @override
  State<ForecastRecordScreen> createState() => _ForecastRecordScreenState();
}

class _ForecastRecordScreenState extends State<ForecastRecordScreen> {
  int? owner;
  int generation = 0;
  Prediction? data;
  bool current = false;
  String? error;
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final app = AppScope.of(context);
    if (owner != app.user?.id) {
      owner = app.user?.id;
      data = null;
      ++generation;
      if (owner != null) unawaited(load());
    }
  }

  Future<void> load() async {
    final app = AppScope.of(context);
    final ticket = ++generation;
    try {
      final raw = await app.auth.request('forecasts/${widget.id}') as Map;
      final product = Prediction.fromPublishedJson(
        (raw['product'] as Map).cast<String, dynamic>(),
      );
      if (product.publication['forecast_id'] != widget.id) {
        throw const FormatException('Wrong forecast record');
      }
      if (mounted && ticket == generation) {
        setState(() {
          data = product;
          current =
              raw['current'] == true &&
              product.validUntil!.isAfter(
                DateTime.parse(raw['read_at'] as String),
              );
          error = null;
        });
      }
    } catch (_) {
      if (mounted && ticket == generation) {
        setState(() {
          data = null;
          error = 'Forecast unavailable.';
        });
      }
    }
  }

  @override
  void dispose() {
    ++generation;
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final product = data;
    return Scaffold(
      appBar: AppBar(title: const Text('Forecast')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (error != null) Text(error!),
          if (product != null) ...[
            Text(current ? 'Estimate' : 'Past forecast · no longer current'),
            ResidentTrendChart(
              values: product.points.map((p) => p.waterDepthCm).toList(),
              times: product.points.map((p) => p.targetAt).toList(),
              unit: 'cm',
              maximumGap: const Duration(minutes: 31),
              formatValue: (value) => forecastDepth(
                value,
                (product.publication['uncertainty']?['display_resolution_cm']
                            as num?)
                        ?.toDouble() ??
                    1,
              ),
            ),
          ],
          TextButton(
            onPressed: () => unawaited(load()),
            child: const Text('Refresh'),
          ),
        ],
      ),
    );
  }
}
