import '../../core/ui.dart';
import 'resource_instructions.dart';

class OfflineReaderBanner extends StatefulWidget {
  const OfflineReaderBanner({super.key});
  @override
  State<OfflineReaderBanner> createState() => _OfflineReaderBannerState();
}

class _OfflineReaderBannerState extends State<OfflineReaderBanner> {
  bool _busy = false;
  String? _error;
  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context);
    if (!app.signedIn) return const SizedBox.shrink();
    if (!app.auth.offlineReader && !app.auth.hasCachedReads) {
      return app.auth.cacheWarning == null
          ? const SizedBox.shrink()
          : Material(
              color: context.colors.surfaceRaised,
              child: Padding(
                padding: const EdgeInsets.all(8),
                child: tx(
                  'OFFLINE SAVING UNAVAILABLE · ${app.auth.cacheWarning}',
                  size: 11,
                ),
              ),
            );
    }
    return Material(
      color: context.colors.surfaceRaised,
      child: Padding(
        padding: const EdgeInsets.all(8),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          mainAxisSize: MainAxisSize.min,
          children: [
            tx(
              app.auth.offlineReader
                  ? 'Offline · saved view'
                  : 'Updates unavailable · last known',
              size: 12,
              weight: 800,
            ),
            if (_error != null)
              tx(_error!, size: 11, color: context.colors.red),
            Wrap(
              spacing: 8,
              children: [
                TextButton(
                  onPressed: _busy
                      ? null
                      : () async {
                          setState(() {
                            _busy = true;
                            _error = null;
                          });
                          try {
                            await app.verifyConnection();
                            await Future.wait([
                              app.monitoring.refresh(),
                              app.resources.refresh(),
                              app.sos.refresh(),
                              app.communityAlerts.refreshActive(),
                            ]);
                          } catch (_) {
                            if (mounted) {
                              setState(
                                () => _error = 'Connection unavailable.',
                              );
                            }
                          } finally {
                            if (mounted) setState(() => _busy = false);
                          }
                        },
                  child: Text(_busy ? 'Checking…' : 'Reconnect'),
                ),
                TextButton(
                  onPressed: () => showModalBottomSheet<void>(
                    context: context,
                    isScrollControlled: true,
                    builder: (_) => AppScope(
                      controller: app,
                      child: const SafeArea(
                        child: SingleChildScrollView(
                          child: PreparednessPanel(),
                        ),
                      ),
                    ),
                  ),
                  child: const Text('Saved preparedness'),
                ),
                if (app.communityAlerts.lastReadId != null)
                  TextButton(
                    onPressed: () =>
                        app.showCommunityAlert(app.communityAlerts.lastReadId!),
                    child: const Text('Continue saved episode'),
                  ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
