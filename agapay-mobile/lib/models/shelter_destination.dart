import 'response_resource.dart';

/// Owner-designated destinations. These pins do not assert live activation,
/// occupancy or road access; those facts come from the resource feed.
class ShelterDestination {
  const ShelterDestination({
    required this.id,
    required this.name,
    required this.fullName,
    required this.address,
    required this.latitude,
    required this.longitude,
    this.ownerValidatedCapacity,
    this.resource,
  });
  final String id, name, fullName, address;
  final double latitude, longitude;
  final ResponseResource? resource;
  // Owner validated these nominal capacities on 2026-11-15. This is not an
  // occupancy check; live availability still requires the reviewed staff feed.
  final int? ownerValidatedCapacity;

  // The only mapped gate on each OSM campus boundary, read 2026-11-14:
  // UCNHS: node/7669312027, UCU: node/6503317169. Owner chose main entrances.
  static const approved = [
    ShelterDestination(
      id: 'UCNHS',
      name: 'UCNHS',
      fullName: 'Urdaneta City National High School',
      address: 'High School Drive, San Vicente West',
      latitude: 15.9776252,
      longitude: 120.5628442,
      ownerValidatedCapacity: 300,
    ),
    ShelterDestination(
      id: 'UCU',
      name: 'UCU',
      fullName: 'Urdaneta City University',
      address: 'Urdaneta–Manaoag Road, San Vicente West',
      latitude: 15.9817381,
      longitude: 120.5601377,
      ownerValidatedCapacity: 200,
    ),
  ];

  static List<ShelterDestination> fromResources(List<ResponseResource> rows) {
    final matched = <String>{};
    final places = [
      for (final destination in approved)
        () {
          final row = rows.where((r) {
            final text = '${r.id} ${r.name}'.toUpperCase();
            return RegExp(
                  '(^|[^A-Z])${destination.id}([^A-Z]|\$)',
                ).hasMatch(text) ||
                text.contains(destination.fullName.toUpperCase());
          }).firstOrNull;
          if (row != null) matched.add(row.id);
          return ShelterDestination(
            id: destination.id,
            name: destination.name,
            fullName: destination.fullName,
            address: destination.address,
            latitude: destination.latitude,
            longitude: destination.longitude,
            ownerValidatedCapacity: destination.ownerValidatedCapacity,
            resource: row,
          );
        }(),
    ];
    // Additional published destinations remain usable; they never replace the
    // two owner-designated choices or their selected entrance pins.
    for (final row in rows.where((r) => !matched.contains(r.id))) {
      final p = row.data['point'];
      if (p is! Map) continue;
      final lat = p['latitude'], lng = p['longitude'];
      if (lat is! num ||
          lng is! num ||
          !lat.isFinite ||
          !lng.isFinite ||
          lat.abs() > 90 ||
          lng.abs() > 180) {
        continue;
      }
      places.add(
        ShelterDestination(
          id: row.id,
          name: row.name,
          fullName: row.name,
          address: row.data['address'] as String? ?? '',
          latitude: lat.toDouble(),
          longitude: lng.toDouble(),
          resource: row,
        ),
      );
    }
    return places;
  }

  bool canNavigate(DateTime now, {required bool cached}) =>
      resource == null ||
      (resource!.routeCandidate(now, cached: cached) &&
          resource!.capacityCurrent(now));

  int? _count(String key) {
    final value = resource?.data[key];
    return value is num &&
            value.isFinite &&
            value >= 0 &&
            value == value.roundToDouble()
        ? value.toInt()
        : null;
  }

  String get capacityLabel =>
      '${_count('occupancy') ?? '—'}/${_count('capacity') ?? ownerValidatedCapacity ?? '—'}';

  String status(DateTime now, {required bool cached}) {
    final row = resource;
    if (row == null) return 'Unconfirmed';
    if (cached ||
        row.verification(now) != 'verified' ||
        !row.capacityCurrent(now)) {
      return 'Unconfirmed';
    }
    if (_count('occupancy') == null || _count('capacity') == null) {
      return 'Unconfirmed';
    }
    return switch (row.state) {
      'full' => 'Unavailable',
      'inactive' => 'Unavailable',
      'active' =>
        row.routeCandidate(now, cached: false)
            ? _count('occupancy') != null && _count('capacity') != null
                  ? 'Available'
                  : 'Unconfirmed'
            : 'Unavailable',
      _ => 'Unavailable',
    };
  }
}
