// Development-only preview: synthetic AGAPAY feeds, push and SOS.
// The resident map uses real Google Maps and device GPS after a shelter tap.
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:agapay_mobile/core/ui.dart';
import 'package:agapay_mobile/navigation/main_navigation_shell.dart';
import 'package:agapay_mobile/navigation/app_routes.dart';
import 'package:agapay_mobile/screens/auth/login_screen.dart';
import 'package:agapay_mobile/screens/auth/register_screen.dart';
import 'package:agapay_mobile/screens/alerts/notification_history_screen.dart';
import '../test/support/accounts.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  if (!kDebugMode || appFlavor != 'development') {
    throw StateError('Synthetic Home preview is development debug only.');
  }
  final controller = fixtureController(
    forecastStatus: 'available',
    responseResources: previewShelterCapacity,
    monitoringChanges: {
      'observation_tier': 'WARNING',
      'station_name': 'San Vicente · sample station',
      'history': [
        for (var i = 0; i < 10; i++)
          {
            'sequence_no': i + 1,
            'water_depth_cm': 82.3 + i * 1.5,
            'sensor_quality': i == 4 ? 'invalid' : 'valid',
            'recorded_at': DateTime.now()
                .toUtc()
                .subtract(Duration(seconds: (9 - i) * 20))
                .toIso8601String(),
          },
      ],
    },
    rainActivityChanges: () => {
      'rain_activity': {
        'station_id': 'STATION_001',
        'incomplete_hour_mm': 2.8,
        'connected': true,
        'source_trusted': true,
        'last_received_at': DateTime.now().toUtc().toIso8601String(),
        'current_hour_start': DateTime.now()
            .toUtc()
            .copyWith(minute: 0, second: 0, millisecond: 0, microsecond: 0)
            .toIso8601String(),
        // This entire transport is synthetic and visibly labeled at app level.
        // Match the production response schema to exercise its eligibility gates.
        'data_source': 'physical_rain_gauge',
        'completed_hours': [
          for (var i = 0; i < 8; i++)
            {
              'timestamp_utc': DateTime.now()
                  .toUtc()
                  .subtract(Duration(hours: 8 - i))
                  .toIso8601String(),
              'rainfall_mm': [0.0, 0.7, 2.1, 4.2, 3.5, 1.4, 0.0, 2.8][i],
              'interval_seconds': 3600,
              'valid': true,
            },
        ],
      },
    },
  );
  await controller.login('resident@example.com', 'synthetic-preview');
  await controller.theme.setMode(ThemeMode.dark);
  runApp(ResidentPreviewApp(controller));
}

class ResidentPreviewApp extends StatelessWidget {
  const ResidentPreviewApp(this.controller, {super.key});
  final AppController controller;

  @override
  Widget build(BuildContext context) => AppScope(
    controller: controller,
    child: ListenableBuilder(
      listenable: Listenable.merge([controller, controller.theme]),
      builder: (context, _) => MaterialApp(
        debugShowCheckedModeBanner: false,
        title: 'AGAPAY synthetic UI preview',
        theme: AppTheme.light,
        darkTheme: AppTheme.dark,
        themeMode: controller.theme.mode,
        home: const MainNavigationShell(),
        routes: {
          AppRoutes.login: (_) => const LoginScreen(),
          AppRoutes.register: (_) => const RegisterScreen(),
          AppRoutes.main: (_) => controller.signedIn
              ? const MainNavigationShell()
              : const LoginScreen(),
          AppRoutes.notificationHistory: (_) =>
              const NotificationHistoryScreen(),
        },
        builder: (context, navigator) => Scaffold(
          body: SafeArea(
            bottom: false,
            child: Column(
              children: [
                Container(
                  color: context.colors.surfaceRaised,
                  padding: const EdgeInsets.only(left: 16, right: 4),
                  child: Row(
                    children: [
                      Expanded(
                        child: Text(
                          'Sample data · Live map\nNo emergency dispatch',
                          style: TextStyle(
                            fontSize: 11,
                            color: context.colors.text,
                          ),
                        ),
                      ),
                      IconButton(
                        icon: Icon(
                          context.colors.isDark
                              ? Icons.light_mode
                              : Icons.dark_mode,
                        ),
                        onPressed: () => controller.theme.setMode(
                          context.colors.isDark
                              ? ThemeMode.light
                              : ThemeMode.dark,
                        ),
                      ),
                    ],
                  ),
                ),
                Expanded(
                  child: MediaQuery.removePadding(
                    context: context,
                    removeTop: true,
                    child: navigator!,
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    ),
  );
}

/// Example capacity counts requested for UI review, never a live shelter claim.
List<Map<String, dynamic>> previewShelterCapacity() {
  final now = DateTime.now().toUtc();
  return [
    for (final (id, occupancy) in [('UCNHS', 100), ('UCU', 4)])
      {
        'id': id,
        'kind': 'shelter',
        'mode': 'Actual',
        'version': 1,
        'authority_id': 'SYNTHETIC_PREVIEW',
        'issuer_name': 'Sample data',
        'area_ids': ['PREVIEW'],
        'area_names': ['Sample area'],
        'source': 'UI fixture only',
        'verification': 'verified',
        'verified_at': now.toIso8601String(),
        'expires_at': now.add(const Duration(hours: 1)).toIso8601String(),
        'route_candidate': occupancy < 100,
        'data': {
          'name': id,
          'state': 'active',
          'capacity': 100,
          'occupancy': occupancy,
          'capacity_observed_at': now.toIso8601String(),
          'instructions': '',
          'contacts': <dynamic>[],
        },
      },
  ];
}
