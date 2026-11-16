import '../../core/ui.dart';
import 'resident_trend_chart.dart';

String _hour(String at) {
  final time = DateTime.parse(at).toUtc().add(const Duration(hours: 8));
  return '${time.hour.toString().padLeft(2, '0')}:${time.minute.toString().padLeft(2, '0')}';
}

class RainForecastPanel extends StatelessWidget {
  const RainForecastPanel({super.key});
  @override
  Widget build(BuildContext context) {
    final forecast = AppScope.of(context).rainForecast;
    return ListenableBuilder(
      listenable: forecast,
      builder: (context, _) {
        final data = forecast.data;
        return Panel(
          padding: 14,
          radius: 14,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Row(
                children: [
                  Expanded(child: caption('RAIN FORECAST')),
                  TextButton(
                    onPressed: forecast.loading ? null : forecast.refresh,
                    child: Text(forecast.loading ? 'Checking…' : 'Refresh'),
                  ),
                ],
              ),
              if (forecast.available) ...[
                tx(
                  'Upcoming hours · PHT',
                  size: 12,
                  color: context.colors.muted,
                ),
                const SizedBox(height: 10),
                ResidentTrendChart(
                  values: [
                    for (final row in data!.windows)
                      (row['precipitation_mm'] as num).toDouble(),
                  ],
                  times: [
                    for (final row in data.windows)
                      DateTime.parse(row['end_at'] as String),
                  ],
                  timeLabels: [
                    for (final row in data.windows)
                      '${_hour(row['start_at'] as String).substring(0, 2)}–${_hour(row['end_at'] as String).substring(0, 2)}',
                  ],
                  unit: 'mm',
                  bars: true,
                  maximumGap: const Duration(hours: 1),
                ),
                LayoutBuilder(
                  builder: (context, constraints) => Wrap(
                    spacing: 12,
                    runSpacing: 12,
                    children: [
                      for (final row in data.windows)
                        SizedBox(
                          width: ((constraints.maxWidth - 24) / 3).clamp(
                            (90 * MediaQuery.textScalerOf(context).scale(1)).clamp(0.0, constraints.maxWidth),
                            constraints.maxWidth,
                          ),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              tx(
                                '${_hour(row['start_at'] as String).substring(0, 2)}–${_hour(row['end_at'] as String).substring(0, 2)}',
                                size: 11,
                              ),
                              tx(
                                '${row['probability_percent']}% rain chance',
                                size: 11,
                              ),
                            ],
                          ),
                        ),
                    ],
                  ),
                ),
                const SizedBox(height: 8),
                tx(
                  'Updated ${_hour(data.fetchedAt!.toIso8601String())} PHT',
                  size: 11,
                  color: context.colors.muted,
                ),
              ] else
                tx('Rain forecast unavailable', size: 13),
            ],
          ),
        );
      },
    );
  }
}
