import 'dart:async';
import '../../core/ui.dart';

class DeliveryEvidenceScreen extends StatefulWidget {
  const DeliveryEvidenceScreen({super.key});
  @override
  State<DeliveryEvidenceScreen> createState() => _DeliveryEvidenceScreenState();
}

class _DeliveryEvidenceScreenState extends State<DeliveryEvidenceScreen> {
  int? _owner;
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final app = AppScope.of(context);
    if (_owner != app.user?.id) {
      _owner = app.user?.id;
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted) unawaited(app.deliveries.refresh());
      });
    }
  }

  String time(dynamic value) => value is String
      ? (DateTime.tryParse(value)?.toLocal().toString() ?? 'Unknown time')
      : 'Unknown time';
  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context), feed = app.deliveries;
    return Scaffold(
      appBar: AppBar(title: const Text('Notifications')),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            SwitchListTile(
              contentPadding: EdgeInsets.zero,
              title: const Text('Read receipts'),
              subtitle: Text(
                app.notificationRegistration.capabilitySupported
                    ? 'Optional · record when alerts arrive or open. Turning off stops new receipts.'
                    : 'Unavailable on this build',
              ),
              value: feed.consent?['enabled'] == true,
              onChanged:
                  feed.consent != null &&
                      !feed.saving &&
                      !feed.conflicted &&
                      !app.auth.offlineReader &&
                      app.notificationRegistration.capabilitySupported
                  ? (value) => unawaited(feed.changeConsent(value))
                  : null,
            ),
            if (feed.receipts.warning != null) const Text('Receipts pending'),
            if (feed.error != null) const Text('Notifications unavailable'),
            if (feed.conflicted)
              const Text('History changed. Refresh and review.'),
            TextButton(
              onPressed: feed.loading ? null : () => unawaited(feed.refresh()),
              child: Text(feed.loading ? 'Updating…' : 'Refresh'),
            ),
            if (!feed.loading && feed.error == null && feed.items.isEmpty)
              const Text('No notifications yet.'),
            ...feed.items.map((item) {
              final stages = (item['receipt_stages'] as List? ?? [])
                  .whereType<Map>()
                  .toList();
              return Card(
                child: Padding(
                  padding: const EdgeInsets.all(14),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Text(
                        '${item['severity']} · ${item['station_id']}',
                        style: Theme.of(context).textTheme.titleSmall,
                      ),
                      Text(time(item['queued_at'])),
                      Text(
                        stages.any((row) => row['stage'] == 'ACKNOWLEDGED')
                            ? 'Read'
                            : stages.any((row) => row['stage'] == 'OPENED')
                            ? 'Opened'
                            : stages.any((row) => row['stage'] == 'RECEIVED')
                            ? 'Received on phone'
                            : 'Phone receipt unconfirmed',
                      ),
                      if (item['expired'] == true) const Text('Expired'),
                      if (item['can_acknowledge'] == true)
                        TextButton(
                          onPressed:
                              feed.saving ||
                                  feed.conflicted ||
                                  app.auth.offlineReader
                              ? null
                              : () => unawaited(
                                  feed.acknowledge(
                                    item['id'] as int,
                                    item['version'] as int,
                                  ),
                                ),
                          child: const Text('Mark as read'),
                        ),
                    ],
                  ),
                ),
              );
            }),
            if (feed.nextBefore != null)
              TextButton(
                onPressed: feed.loading
                    ? null
                    : () => unawaited(feed.refresh(before: feed.nextBefore)),
                child: const Text('Older notifications'),
              ),
          ],
        ),
      ),
    );
  }
}
