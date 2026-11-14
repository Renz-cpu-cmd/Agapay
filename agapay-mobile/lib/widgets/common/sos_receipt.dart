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
          tx('REQUEST RECEIVED', weight: 800, color: context.colors.link),
          const Text('Received by AGAPAY · dispatch unconfirmed'),
          SelectableText('Request reference: ${item.requestId}'),
          Text('Received ${sosTime(item.createdAt)}'),
          Text('${current ? 'Status' : 'Last known'}: ${item.status}'),
          if (item.acknowledgedAt != null)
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
