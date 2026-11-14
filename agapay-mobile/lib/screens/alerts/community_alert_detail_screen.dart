import '../../widgets/common/unverified_station_banner.dart';
import '../../core/ui.dart';
import '../../models/community_alert.dart';
import '../../navigation/app_routes.dart';
import 'community_alert_widgets.dart';

class CommunityAlertDetailScreen extends StatelessWidget {
  const CommunityAlertDetailScreen({super.key});
  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    final controller = app.communityAlerts;
    final resource = controller.detail;
    final detail = resource.data;
    return PageContent(
      children: [
        PageHeading(
          'Sensor alert details',
          'Persistent community episode',
          onBack: app.closeDetails,
        ),
        if (resource.loading) tx('Loading community alerts…'),
        if (resource.error != null) ...[
          tx('Alert service is currently unavailable.'),
          TextButton(
            onPressed: () => controller.openDetail(
              controller.selectedId!,
              offset: controller.transitionOffset,
            ),
            child: const Text('Retry details'),
          ),
        ],
        if (detail != null) ...[
          CommunityEpisodeSummary(episode: detail.episode),
          gap,
          Panel(
            child: tx(
              showStationVerificationNotices && !detail.episode.isOperational
                  // R4: never phrase an unverified record as an instruction.
                  ? 'Unverified station · check local advisories.'
                  : detail.episode.isResolved
                  ? 'Resolved · past peak shown'
                  : detail.episode.severity == AlertLevel.evacuate
                  ? 'Evacuation level reached. Follow official instructions.'
                  : 'Prepare supplies. Follow local advisories.',
              size: 13,
            ),
          ),
          gap,
          tx(
            'Sensor tiers are not official LGU evacuation orders.',
            size: 11,
            color: context.colors.muted,
          ),
          gap,
          caption('SEVERITY TIMELINE'),
          gap,
          for (final transition in detail.transitions.items) ...[
            Panel(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  tx(
                    '${transition.previousSeverity.label} → ${transition.newSeverity.label}',
                    weight: 600,
                    color: transition.newSeverity.textColor,
                  ),
                  tx(
                    '${transition.waterDepthCm.toStringAsFixed(1)} cm · ${communityAlertTime(transition.transitionedAt)}',
                    size: 11,
                  ),
                ],
              ),
            ),
            gap,
          ],
          if (detail.transitions.items.isEmpty)
            tx('No transitions on this page.'),
          CommunityPagination(
            offset: controller.transitionOffset,
            total: detail.transitions.total,
            loading: resource.loading,
            onPage: (offset) =>
                controller.openDetail(detail.episode.id, offset: offset),
          ),
          gap,
          tx('Last recorded reading', size: 11, color: context.colors.muted),
          gap,
          tx('Confirm shelter access before traveling.', size: 12),
          gap,
          ActionButton(
            'VIEW EVACUATION MAP',
            onPressed: () {
              app.navigate(AppTab.map, evacuation: true);
              if (ModalRoute.of(context)?.settings.name ==
                  AppRoutes.notificationHistory) {
                Navigator.of(context).pop();
              }
            },
          ),
        ],
      ],
    );
  }
}
