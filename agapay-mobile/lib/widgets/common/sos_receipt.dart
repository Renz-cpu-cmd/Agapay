import '../../core/ui.dart';
import '../../models/sos_request.dart';
import '../../controllers/monitoring_controller.dart';

String sosLocationAge(DateTime? value) {
  if (value == null) return 'Capture time unknown';
  if (value.isAfter(DateTime.now())) {
    return 'Capture time unconfirmed · device clock ahead';
  }
  return MonitoringController.ageLabel(
    DateTime.now().difference(value).inSeconds,
  );
}

class SosReceiptCard extends StatelessWidget {
  const SosReceiptCard({required this.item, this.onOpen, super.key});
  final SosRequest item;
  final VoidCallback? onOpen;
  @override
  Widget build(BuildContext context) {
    final sos = AppScope.of(context).sos;
    final current =
        !sos.fromCache &&
        sos.error == null &&
        sos.syncedAt != null &&
        !DateTime.now().isBefore(sos.syncedAt!) &&
        DateTime.now().difference(sos.syncedAt!).inSeconds <= 30;
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Semantics(
            header: true,
            child: tx('Request status', size: 20, weight: 700),
          ),
          tx(
            item.status == 'RESOLVED'
                ? 'RESOLVED'
                : item.officerReady
                ? (current ? 'APPROVED' : 'LAST KNOWN · APPROVED')
                : 'REQUEST RECEIVED',
            weight: 800,
            color: context.colors.link,
          ),
          Text(
            item.status == 'RESOLVED'
                ? 'Request closed'
                : item.officerReady
                ? (current
                      ? 'Admin confirmed an officer is ready'
                      : 'Officer readiness needs rechecking')
                : 'Waiting for an available officer',
          ),
          SelectableText('Request reference: ${item.requestId}'),
          Text('Received ${sosTime(item.createdAt)}'),
          Text('${current ? 'Status' : 'Last known'}: ${item.displayStatus}'),
          if (item.officerReady)
            Text('Confirmed ${sosTime(item.officerReadyConfirmedAt!)}'),
          if (!item.officerReady && item.acknowledgedAt != null)
            Text(
              'Review recorded: ${item.acknowledgedBy ?? 'Staff identity unavailable'} · ${sosTime(item.acknowledgedAt!)}',
            ),
          if (onOpen != null)
            TextButton(onPressed: onOpen, child: const Text('Timeline')),
        ],
      ),
    );
  }
}
