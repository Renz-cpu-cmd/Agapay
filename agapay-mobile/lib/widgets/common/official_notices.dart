import '../../core/ui.dart';
import '../../models/official_notice.dart';
import '../../models/community_alert.dart';
import '../../controllers/monitoring_controller.dart';

class OfficialNoticesPanel extends StatefulWidget {
  const OfficialNoticesPanel({this.compact = false, super.key});
  final bool compact;
  @override
  State<OfficialNoticesPanel> createState() => _OfficialNoticesPanelState();
}

class _OfficialNoticesPanelState extends State<OfficialNoticesPanel> {
  bool _history = false;
  String? _scope;
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final app = AppScope.of(context);
    final scope = '${app.user?.id}:${app.notices.areaId}';
    if (_scope != scope) {
      _scope = scope;
      _history = false;
    }
  }

  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context), reader = app.notices;
    final feed = _history ? reader.history : reader.current;
    final confirmed = reader.confirmed(feed);
    final now = reader.now();
    final rows = _history
        ? feed.items
        : feed.items
              .where((n) => n.supersededBy == null && now.isBefore(n.expiresAt))
              .toList();
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Semantics(
            header: true,
            child: tx(
              widget.compact ? 'Area advisories' : 'Area advisories',
              size: 20,
              weight: 700,
            ),
          ),
          if (!widget.compact && reader.areaId != null)
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                ChoiceChip(
                  label: const Text('Current'),
                  backgroundColor: context.colors.surface,
                  selectedColor: context.colors.surfaceRaised,
                  labelStyle: TextStyle(color: context.colors.text),
                  checkmarkColor: context.colors.text,
                  side: BorderSide(
                    color: !_history
                        ? context.colors.link
                        : context.colors.border,
                  ),
                  selected: !_history,
                  onSelected: (_) => setState(() => _history = false),
                ),
                ChoiceChip(
                  label: const Text('History'),
                  backgroundColor: context.colors.surface,
                  selectedColor: context.colors.surfaceRaised,
                  labelStyle: TextStyle(color: context.colors.text),
                  checkmarkColor: context.colors.text,
                  side: BorderSide(
                    color: _history
                        ? context.colors.link
                        : context.colors.border,
                  ),
                  selected: _history,
                  onSelected: (_) {
                    setState(() => _history = true);
                    reader.refresh(past: true, offset: 0);
                  },
                ),
                TextButton(
                  onPressed: feed.loading
                      ? null
                      : () => reader.refresh(past: _history),
                  child: const Text('Refresh'),
                ),
              ],
            ),
          if (reader.areaId == null)
            const Text('Choose your area.')
          else ...[
            if (feed.loading) const Text('Updating…'),
            if (feed.error != null) Text(feed.error!),
            if (feed.checkedAt != null)
              Text(
                '${confirmed ? "Updated" : "Last known"} · ${MonitoringController.ageLabel(now.difference(feed.checkedAt!).inSeconds.clamp(0, 2147483647))}',
              ),
            if (!feed.loading && rows.isEmpty)
              Text(
                confirmed
                    ? (_history
                          ? 'No past advisories.'
                          : 'No current advisories.')
                    : 'Advisories unavailable.',
              ),
            for (final notice in widget.compact ? rows.take(3) : rows)
              Padding(
                padding: const EdgeInsets.only(top: 16),
                child: NoticeCard(
                  notice: notice,
                  confirmed: confirmed,
                  now: now,
                ),
              ),
            if (widget.compact) ...[
              if (rows.length > 3 || feed.hasMore)
                const Text('More advisories available.'),
              TextButton(
                onPressed: () => app.navigate(AppTab.alerts),
                child: const Text('All advisories'),
              ),
            ] else ...[
              if (_history || feed.hasMore)
                Wrap(
                  spacing: 8,
                  children: [
                    if (_history)
                      TextButton(
                        onPressed: feed.loading || reader.historyOffset == 0
                            ? null
                            : () => reader.refresh(
                                past: true,
                                offset: reader.historyOffset - 50,
                              ),
                        child: const Text('Previous'),
                      ),
                    TextButton(
                      onPressed: feed.loading || !feed.hasMore
                          ? null
                          : () {
                              final nextOffset = _history
                                  ? reader.historyOffset + 50
                                  : 0;
                              setState(() => _history = true);
                              reader.refresh(past: true, offset: nextOffset);
                            },
                      child: const Text('More'),
                    ),
                  ],
                ),
            ],
          ],
        ],
      ),
    );
  }
}

class NoticeCard extends StatelessWidget {
  const NoticeCard({
    required this.notice,
    required this.confirmed,
    required this.now,
    super.key,
  });
  final OfficialNotice notice;
  final bool confirmed;
  final DateTime now;
  @override
  Widget build(BuildContext context) {
    final n = notice, lifecycle = n.lifecycle(now);
    final actionable =
        confirmed && lifecycle == 'effective' && n.status == 'Actual';
    final change = n.messageType == 'Cancel'
        ? 'CANCELLED'
        : n.messageType == 'Update'
        ? 'UPDATED'
        : 'ISSUED';
    return Container(
      decoration: BoxDecoration(
        border: Border(left: BorderSide(color: context.colors.link, width: 3)),
      ),
      padding: const EdgeInsets.only(left: 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            '${confirmed ? "" : "LAST KNOWN · "}${n.status == "Actual" ? "" : "${n.status.toUpperCase()} · "}${n.kind} · $lifecycle',
            style: const TextStyle(fontWeight: FontWeight.bold),
          ),
          tx('$change · ${n.headline}', size: 18, weight: 700),
          Text(n.issuer),
          Text(n.areaNames.join(', ')),
          const SizedBox(height: 8),
          Text(
            actionable ? 'Instructions' : 'Past instruction · $lifecycle',
            style: const TextStyle(fontWeight: FontWeight.bold),
          ),
          Text(n.instruction),
          Text(
            'Effective ${communityAlertTime(n.effectiveAt)} · Expires ${communityAlertTime(n.expiresAt)}',
          ),
        ],
      ),
    );
  }
}
