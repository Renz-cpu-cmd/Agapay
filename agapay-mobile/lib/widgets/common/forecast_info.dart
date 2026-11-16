import '../../core/ui.dart';

class ForecastInfoButton extends StatelessWidget {
  const ForecastInfoButton({this.localDepth = false, super.key});
  final bool localDepth;
  @override
  Widget build(BuildContext context) => IconButton(
    tooltip: 'Forecast details',
    icon: const Icon(Icons.info_outline, size: 20),
    onPressed: () => showModalBottomSheet<void>(
      context: context,
      builder: (context) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Forecast details',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
              ),
              const SizedBox(height: 12),
              Text(
                localDepth
                    ? 'Live Station 1 sensor readings are the model input. With enough history, the model also uses the recent rate of change. Alerts use measured depth.'
                    : 'Depth forecasts appear after model review. Alerts use measured depth.',
              ),
              const SizedBox(height: 8),
              const Text(
                'The current Station 1 model is not approved for resident flood warnings.',
              ),
            ],
          ),
        ),
      ),
    ),
  );
}
