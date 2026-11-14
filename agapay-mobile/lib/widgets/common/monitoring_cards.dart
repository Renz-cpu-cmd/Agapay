import '../../core/ui.dart';

/// Presentation only: callers supply the existing controller's status and text.
class AlertSeverityBadge extends StatelessWidget {
  const AlertSeverityBadge({
    required this.level,
    required this.label,
    this.current = true,
    super.key,
  });
  final AlertLevel level;
  final String label;
  final bool current;

  @override
  Widget build(BuildContext context) {
    final accent = current
        ? context.colors.resolve(level.textColor)
        : context.colors.muted;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        color: accent.withValues(alpha: .08),
        border: Border.all(color: accent.withValues(alpha: .35)),
        borderRadius: BorderRadius.circular(10),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Dot(accent, size: 7),
          const SizedBox(width: 8),
          Flexible(
            child: tx(label, size: 12, weight: 700, height: 1.4, color: accent),
          ),
        ],
      ),
    );
  }
}

class SectionHeader extends StatelessWidget {
  const SectionHeader(
    this.title, {
    this.subtitle,
    this.icon,
    this.trailing,
    super.key,
  });
  final String title;
  final String? subtitle;
  final IconData? icon;
  final Widget? trailing;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (icon != null) ...[
            Icon(icon, size: 20, color: context.colors.link),
            const SizedBox(width: 9),
          ],
          Expanded(
            child: Semantics(
              header: true,
              child: tx(title, size: 14, display: true, weight: 700),
            ),
          ),
        ],
      ),
      if (subtitle != null) ...[
        const SizedBox(height: 5),
        tx(subtitle!, size: 12, color: context.colors.muted),
      ],
      if (trailing != null) ...[const SizedBox(height: 6), trailing!],
    ],
  );
}

class FreshnessIndicator extends StatelessWidget {
  const FreshnessIndicator({
    required this.label,
    required this.detail,
    required this.fresh,
    super.key,
  });
  final String label, detail;
  final bool fresh;

  @override
  Widget build(BuildContext context) => Container(
    width: double.infinity,
    padding: const EdgeInsets.all(12),
    decoration: BoxDecoration(
      color: context.colors.background.withValues(alpha: .65),
      borderRadius: BorderRadius.circular(12),
    ),
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Icon(
          fresh ? Icons.check_circle_outline : Icons.schedule,
          size: 17,
          color: fresh ? context.colors.green : context.colors.muted,
        ),
        const SizedBox(width: 8),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              tx(label, size: 11, weight: 700),
              const SizedBox(height: 3),
              tx(detail, size: 11, color: context.colors.muted),
            ],
          ),
        ),
      ],
    ),
  );
}

class PrimaryMeasurementCard extends StatelessWidget {
  const PrimaryMeasurementCard({
    required this.stationName,
    required this.measurement,
    required this.freshness,
    this.footer,
    super.key,
  });
  final String stationName;
  final Widget measurement, freshness;
  final Widget? footer;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(18),
    decoration: BoxDecoration(
      gradient: LinearGradient(
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
        colors: context.colors.isDark
            ? const [Color(0xff0c2549), Color(0xff00112e)]
            : const [Color(0xffeaf2ff), Colors.white],
      ),
      border: Border.all(color: context.colors.link.withValues(alpha: .3)),
      borderRadius: BorderRadius.circular(24),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        SectionHeader(
          'WATER DEPTH',
          subtitle: stationName,
          icon: Icons.waves_rounded,
        ),
        const SizedBox(height: 22),
        measurement,
        const SizedBox(height: 18),
        freshness,
        if (footer != null) ...[const SizedBox(height: 16), footer!],
      ],
    ),
  );
}

class StationStatusCard extends StatelessWidget {
  const StationStatusCard({
    required this.badge,
    required this.title,
    required this.description,
    required this.onDetails,
    this.onShelters,
    super.key,
  });
  final Widget badge;
  final String title, description;
  final VoidCallback onDetails;
  final VoidCallback? onShelters;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.fromLTRB(16, 14, 16, 4),
    decoration: BoxDecoration(
      color: context.colors.surface,
      border: Border.all(color: context.colors.border),
      borderRadius: BorderRadius.circular(18),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        badge,
        const SizedBox(height: 10),
        tx(title, display: true, size: 18, weight: 600, height: 1.35),
        const SizedBox(height: 5),
        tx(description, size: 12, color: context.colors.secondary),
        Wrap(
          spacing: 18,
          children: [
            TextButton(
              style: TextButton.styleFrom(
                padding: EdgeInsets.zero,
                alignment: Alignment.centerLeft,
              ),
              onPressed: onDetails,
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Flexible(
                    child: tx(
                      'Details',
                      size: 12,
                      weight: 700,
                      color: context.colors.link,
                    ),
                  ),
                  const SizedBox(width: 6),
                  Icon(
                    Icons.arrow_forward_rounded,
                    size: 16,
                    color: context.colors.link,
                  ),
                ],
              ),
            ),
            if (onShelters != null)
              TextButton.icon(
                onPressed: onShelters,
                icon: const Icon(Icons.location_on_outlined, size: 18),
                label: const Text('Shelters'),
              ),
          ],
        ),
      ],
    ),
  );
}

class MetricCard extends StatelessWidget {
  const MetricCard({
    required this.label,
    required this.value,
    required this.icon,
    this.valueSize = 22,
    this.details,
    super.key,
  });
  final String label, value;
  final IconData icon;
  final double valueSize;
  final Widget? details;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(14),
    decoration: BoxDecoration(
      color: context.colors.surface,
      borderRadius: BorderRadius.circular(18),
      border: Border.all(color: context.colors.border),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Icon(icon, size: 22, color: context.colors.link),
        const SizedBox(height: 10),
        tx(label, size: 11, weight: 600, color: context.colors.secondary),
        const SizedBox(height: 6),
        tx(value, size: valueSize, display: true, weight: 700, height: 1.2),
        if (details != null) ...[const SizedBox(height: 8), details!],
      ],
    ),
  );
}

/// A consistent home chart surface; chart values and painters remain unchanged.
class ChartCard extends StatelessWidget {
  const ChartCard({required this.child, super.key});
  final Widget child;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(16),
    decoration: BoxDecoration(
      color: context.colors.surface,
      borderRadius: BorderRadius.circular(20),
      border: Border.all(color: context.colors.border),
    ),
    child: child,
  );
}
