import '../../core/ui.dart';
import '../alerts/delivery_evidence_screen.dart';
import '../../core/release_configuration.dart';
import '../../widgets/common/resident_decisions.dart';
import '../../widgets/common/official_notices.dart';
import '../exercises/exercise_screen.dart';
import '../../widgets/common/hybrid_trend_panels.dart';
import '../../widgets/common/water_level_gauge.dart';
import '../../widgets/common/water_depth_dial.dart';
import '../../widgets/common/unverified_station_banner.dart';
import '../../widgets/common/monitoring_cards.dart';
import '../../widgets/common/rain_forecast_panel.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});
  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    final station = app.monitoring.primary;
    final view = app.monitoring.primaryView;
    // A8: coverage, calibration and origin of the rain-gauge figure, from API metadata.
    final rain = view?.station.rainPresentation;
    final usingMonitoring = station != null && view?.depth.value != null;
    final fresh = view?.depth.fresh == true;
    final level = usingMonitoring
        ? station.observationLevel
        : AlertLevel.unknown;
    // R4: an unreviewed/ineligible station's tier is shown as a measurement, never
    // as an operational instruction (fail-closed on missing review fields).
    final unverified =
        showStationVerificationNotices &&
        usingMonitoring &&
        !station.operationallyVerified;
    final waterDepth = view?.depth.value;
    final sourceLabel = station?.sourceClass == 'simulator'
        ? 'Synthetic data'
        : fresh
        ? 'Updated'
        : waterDepth == null
        ? 'No reading'
        : 'Last known';
    final trend = !fresh
        ? '— UNKNOWN TREND'
        : switch (station?.trend) {
            'rising_rapidly' => '↑ RAPIDLY RISING',
            'rising' => '↗ RISING',
            'falling' => '↘ FALLING',
            'stable' => '→ STABLE',
            _ => '— UNKNOWN TREND',
          };
    return PageContent(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 16),
      children: [
        const _HomeHeader(),
        const SizedBox(height: 18),
        if (unverified) ...[const UnverifiedStationBanner(), gap],
        StationStatusCard(
          badge: AlertSeverityBadge(
            level: level,
            current: fresh,
            label: fresh
                ? level == AlertLevel.unknown
                      ? 'Observed · tier unavailable'
                      : 'Observed · ${level.label}'
                : waterDepth == null
                ? 'UNKNOWN'
                : 'Last known · ${level.label}',
          ),
          title: fresh
              ? level == AlertLevel.unknown
                    ? 'Observed water depth'
                    : unverified
                    ? 'Observed water depth · unverified station'
                    : level.description
              : waterDepth == null
              ? 'No valid reading'
              : 'Last known water depth',
          description: fresh
              ? level == AlertLevel.unknown
                    ? 'Check local advisories.'
                    : unverified
                    ? 'Unverified · check local advisories'
                    : level.action
              : 'Check local advisories.',
          onDetails: app.showAlert,
          onShelters: () => app.navigate(AppTab.map, evacuation: true),
        ),
        const SizedBox(height: 16),
        if (app.notices.current.items.isNotEmpty) ...[
          const OfficialNoticesPanel(compact: true),
          const SizedBox(height: 16),
        ],
        PrimaryMeasurementCard(
          stationName: station?.name ?? 'No station selected',
          measurement: LayoutBuilder(
            builder: (context, constraints) {
              final dialSize = 166 * MediaQuery.textScalerOf(context).scale(1);
              final dial = SizedBox(
                width: dialSize.clamp(0, constraints.maxWidth),
                child: WaterDepthDial(
                  depth: waterDepth,
                  trend: trend,
                  level: level,
                  prominent: true,
                ),
              );
              final gauge = WaterLevelGauge(
                waterDepth,
                height: 166,
                advisory: station?.thresholdAdvisoryCm,
                warning: station?.thresholdWarningCm,
                critical: station?.thresholdEvacuateCm,
                maximum: (station?.thresholdEvacuateCm ?? 100) * 1.2,
              );
              if (constraints.maxWidth < 116 + dialSize) {
                return Column(
                  children: [dial, const SizedBox(height: 18), gauge],
                );
              }
              return Row(
                children: [
                  Expanded(child: Center(child: dial)),
                  const SizedBox(width: 16),
                  gauge,
                ],
              );
            },
          ),
          freshness: FreshnessIndicator(
            label: sourceLabel,
            fresh: fresh,
            detail: station == null
                ? 'Waiting for data'
                : app.monitoring.measurementAgeLabel(station),
          ),
        ),
        const SizedBox(height: 16),
        LayoutBuilder(
          builder: (context, constraints) {
            final rainfall = MetricCard(
              label: rain?.title ?? 'RAINFALL',
              value: view?.rain.value == null
                  ? '— mm'
                  : '${view!.rain.value!.toStringAsFixed(1)} mm',
              icon: Icons.water_drop_outlined,
              details: tx(
                view?.rain.fresh == true
                    ? (rain?.badge ?? 'Latest interval')
                    : view?.rain.value == null
                    ? 'No reading'
                    : 'Last known',
                size: 12,
                color: context.colors.muted,
              ),
            );
            final stationCard = MetricCard(
              label: 'STATION',
              value: switch (view?.heartbeat.status) {
                'online' => 'Online',
                'maintenance' => 'Maintenance',
                'inactive' => 'Inactive',
                'no_data' => 'No data',
                'offline' => 'Offline',
                'unconfirmed' => 'Unconfirmed',
                _ => 'No data',
              },
              valueSize: 18,
              icon: Icons.sensors_rounded,
              details: station == null
                  ? null
                  : tx(station.name, size: 12, color: context.colors.muted),
            );
            if (constraints.maxWidth < 300 ||
                MediaQuery.textScalerOf(context).scale(14) > 20) {
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [rainfall, const SizedBox(height: 12), stationCard],
              );
            }
            return IntrinsicHeight(
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Expanded(child: rainfall),
                  const SizedBox(width: 12),
                  Expanded(child: stationCard),
                ],
              ),
            );
          },
        ),
        if (view?.hazardState == 'unresolved') ...[
          const SizedBox(height: 12),
          tx(
            'Active alert: ${station?.activeHazardTier ?? 'UNKNOWN'}',
            size: 12,
            color: context.colors.red,
          ),
        ],
        const SizedBox(height: 24),
        const SectionHeader('Recent readings', icon: Icons.insights_rounded),
        const SizedBox(height: 16),
        const WaterDepthTrendPanel(homePresentation: true),
        const SizedBox(height: 16),
        const HybridForecastTrendPanel(homePresentation: true),
        const SizedBox(height: 16),
        const RainForecastPanel(),
        const SizedBox(height: 16),
        const RainfallActivityPanel(homePresentation: true),
        gap,
        if (ReleaseConfiguration.exercisesAvailable)
          TextButton(
            onPressed: () => Navigator.of(context).push<void>(
              MaterialPageRoute(builder: (_) => const ExerciseScreen()),
            ),
            child: const Text('Practice'),
          ),
      ],
    );
  }
}

class _HomeHeader extends StatelessWidget {
  const _HomeHeader();
  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  const AgapayLogo(size: 32),
                  const SizedBox(width: 9),
                  Expanded(
                    child: tx(
                      'AGAPAY',
                      display: true,
                      weight: 700,
                      size: 23,
                      spacing: -.45,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 2),
              InkWell(
                key: const ValueKey('home-area-selector'),
                onTap: () => showModalBottomSheet<void>(
                  context: context,
                  isScrollControlled: true,
                  showDragHandle: true,
                  builder: (_) => const SafeArea(
                    child: SingleChildScrollView(
                      padding: EdgeInsets.all(16),
                      child: ResidentAreaPanel(),
                    ),
                  ),
                ),
                child: Row(
                  children: [
                    Icon(
                      Icons.location_on,
                      size: 12,
                      color: context.colors.muted,
                    ),
                    const SizedBox(width: 6),
                    Expanded(
                      child: tx(
                        app.preferences.residentAreaName ??
                            app.preferences.residentAreaId ??
                            'Choose area',
                        size: 11,
                        color: context.colors.muted,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
        const SizedBox(width: 8),
        Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            for (final action in [(AppTab.alerts, 'bell', 'Notifications')])
              Padding(
                padding: const EdgeInsets.only(left: 8),
                child: Semantics(
                  label: action.$3,
                  button: true,
                  child: InkWell(
                    onTap: () => Navigator.push(
                      context,
                      MaterialPageRoute<void>(
                        builder: (_) => const DeliveryEvidenceScreen(),
                      ),
                    ),
                    borderRadius: BorderRadius.circular(12),
                    child: Container(
                      width: 48,
                      height: 48,
                      decoration: BoxDecoration(
                        color: context.colors.surface,
                        border: Border.all(color: context.colors.border),
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: Center(child: SvgIcon(action.$2, size: 20)),
                    ),
                  ),
                ),
              ),
          ],
        ),
      ],
    );
  }
}
