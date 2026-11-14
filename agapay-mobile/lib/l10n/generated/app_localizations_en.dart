// ignore: unused_import
import 'package:intl/intl.dart' as intl;
import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for English (`en`).
class AppLocalizationsEn extends AppLocalizations {
  AppLocalizationsEn([String locale = 'en']) : super(locale);

  @override
  String get operationalLanguage => 'English';

  @override
  String get translationUnavailable => 'English only';

  @override
  String get residentArea => 'Your area';

  @override
  String get profileLocality => 'Barangay';

  @override
  String get selectedStation => 'Selected station';

  @override
  String get languageRequest => 'Request a language';

  @override
  String get unknownDescription => 'No current reading';

  @override
  String get normalDescription => 'Below advisory level';

  @override
  String get advisoryDescription => 'Advisory level reached';

  @override
  String get warningDescription => 'Warning level reached';

  @override
  String get evacuateDescription => 'Evacuation level reached';

  @override
  String get unknownAction => 'Check local advisories.';

  @override
  String get normalAction => 'Stay updated.';

  @override
  String get advisoryAction => 'Prepare emergency supplies.';

  @override
  String get warningAction => 'Prepare to evacuate.';

  @override
  String get evacuateAction => 'Follow official evacuation instructions.';

  @override
  String get practiceSos => 'Test SOS · no dispatch';

  @override
  String get deliveryPolicy =>
      'Off stops new push alerts, including critical alerts.';

  @override
  String get locationChoice => 'Location sharing';

  @override
  String get locationPolicy => 'Location sharing is optional.';
}
