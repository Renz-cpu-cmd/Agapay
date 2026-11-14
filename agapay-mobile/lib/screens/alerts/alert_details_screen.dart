import '../../core/ui.dart';
import '../../widgets/common/hybrid_trend_panels.dart';
import '../../widgets/common/monitoring_cards.dart';
import 'community_alert_detail_screen.dart';
import '../exercises/exercise_test_alert_screen.dart';

class AlertDetailsScreen extends StatelessWidget {
  const AlertDetailsScreen({super.key});
  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    if (app.exerciseAlert != null) return const ExerciseTestAlertScreen();
    if (app.communityAlerts.selectedId != null) {
      return const CommunityAlertDetailScreen();
    }
    final station = app.monitoring.primary, view = app.monitoring.primaryView;
    final fresh = view?.depth.fresh == true;
    final depth = view?.depth.value;
    final level = fresh && depth != null
        ? station!.observationLevel
        : AlertLevel.unknown;
    final episode =
        AlertLevel.values
            .where((v) => v.label == station?.activeHazardTier)
            .firstOrNull ??
        AlertLevel.unknown;
    return PageContent(
      children: [
        PageHeading(
          'Alert details',
          station?.name ?? 'No station',
          onBack: app.closeDetails,
        ),
        Panel(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              AlertSeverityBadge(
                level: episode,
                label: station?.activeHazardTier == null
                    ? 'No recorded alert'
                    : 'Active alert: ${episode.label}',
              ),
              const SizedBox(height: 22),
              tx(
                depth == null ? '— cm' : '${depth.toStringAsFixed(1)} cm',
                size: 44,
                display: true,
                weight: 600,
              ),
              tx(
                fresh
                    ? 'Observed · ${level.label}'
                    : depth == null
                    ? 'No current reading'
                    : 'Last known',
                size: 13,
                color: context.colors.muted,
              ),
              if (station != null)
                tx(
                  'Updated ${app.monitoring.measurementAgeLabel(station)}',
                  size: 12,
                  color: context.colors.muted,
                ),
              const SizedBox(height: 16),
              tx(
                !fresh
                    ? 'Check local advisories.'
                    : episode.index > level.index &&
                          episode != AlertLevel.unknown
                    ? '${episode.label} alert remains active.'
                    : level.action,
                size: 14,
              ),
            ],
          ),
        ),
        gap,
        const WaterDepthTrendPanel(),
        gap,
        const HybridForecastTrendPanel(),
        gap,
        ActionButton(
          'Shelters',
          onPressed: () => app.navigate(AppTab.map, evacuation: true),
        ),
        gap,
        ActionButton(
          'SOS',
          color: context.colors.red,
          onPressed: () => app.navigate(AppTab.sos),
        ),
      ],
    );
  }
}
