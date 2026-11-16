import 'package:url_launcher/url_launcher.dart';
import '../../core/ui.dart';

class WeatherCredits extends StatelessWidget {
  const WeatherCredits({super.key});
  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      const SizedBox(height: 16),
      const Text('Weather data', style: TextStyle(fontWeight: FontWeight.w600)),
      const Text(
        'Hourly area forecasts by Open-Meteo, licensed CC BY 4.0. Forecast cards select the next complete forecast hours and round amounts for display. Gauge observations are separate.',
      ),
      TextButton(
        onPressed: () async {
          await launchUrl(
            Uri.parse('https://open-meteo.com/'),
            mode: LaunchMode.externalApplication,
          );
        },
        child: const Text('Open-Meteo'),
      ),
      TextButton(
        onPressed: () async {
          await launchUrl(
            Uri.parse('https://creativecommons.org/licenses/by/4.0/'),
            mode: LaunchMode.externalApplication,
          );
        },
        child: const Text('CC BY 4.0 licence'),
      ),
    ],
  );
}
