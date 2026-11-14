import 'dart:async';
import 'package:geolocator/geolocator.dart';
import 'package:url_launcher/url_launcher.dart';
import '../../core/ui.dart';
import '../../models/shelter_destination.dart';
import '../../services/sos_location.dart';
import '../../widgets/maps/agapay_google_map.dart';
import '../../widgets/common/resource_instructions.dart';

class ShelterExplorer extends StatefulWidget {
  const ShelterExplorer({super.key, this.captureLocation = captureSosLocation});
  final Future<Position> Function() captureLocation;
  @override
  State<ShelterExplorer> createState() => _ShelterExplorerState();
}

class _ShelterExplorerState extends State<ShelterExplorer> {
  String? _selected, _scope, _error, _routeId;
  AgapayMapCoordinate? _origin;
  AgapayGoogleMapRouteUpdate? _route;
  int _request = 0;
  bool _locating = false;
  Timer? _clock;

  @override
  void initState() {
    super.initState();
    _clock = Timer.periodic(const Duration(seconds: 5), (_) {
      if (mounted) setState(() {});
    });
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final app = AppScope.of(context);
    final scope = '${app.user?.id}:${app.resources.areaId}';
    if (_scope != scope) {
      _scope = scope;
      _selected = null;
      _origin = null;
      _route = null;
      _error = null;
      _locating = false;
      ++_request;
    }
    if (!app.location) {
      _origin = null;
      _route = null;
      _locating = false;
      ++_request;
    }
  }

  @override
  void dispose() {
    ++_request;
    _clock?.cancel();
    super.dispose();
  }

  Future<void> _choose(ShelterDestination shelter) async {
    setState(() {
      _selected = shelter.id;
      _route = null;
      _origin = null;
      _error = null;
    });
    await _locate(shelter);
  }

  Future<void> _locate(ShelterDestination shelter) async {
    final app = AppScope.of(context);
    final ticket = ++_request, scope = _scope;
    final cached =
        !app.resources.isCurrent('shelter') || app.auth.offlineReader;
    if (!shelter.canNavigate(DateTime.now(), cached: cached)) {
      setState(() {
        _locating = false;
        _error = 'Shelter unavailable';
      });
      return;
    }
    if (!app.location) {
      setState(() {
        _locating = false;
        _error = 'Turn on location in Profile';
      });
      return;
    }
    setState(() {
      _locating = true;
      _route = null;
      _error = null;
    });
    try {
      final p = await widget.captureLocation();
      final age = DateTime.now().difference(p.timestamp);
      if (!p.latitude.isFinite ||
          !p.longitude.isFinite ||
          p.latitude.abs() > 90 ||
          p.longitude.abs() > 180 ||
          age > const Duration(minutes: 2) ||
          age < const Duration(seconds: -30)) {
        throw const FormatException('Location unavailable');
      }
      if (mounted &&
          ticket == _request &&
          _scope == scope &&
          _scope == '${app.user?.id}:${app.resources.areaId}' &&
          _selected == shelter.id &&
          app.location) {
        setState(() => _origin = AgapayMapCoordinate(p.latitude, p.longitude));
      }
    } catch (_) {
      if (mounted && ticket == _request && _scope == scope) {
        setState(
          () => _error = 'Location unavailable. Use the shelter address.',
        );
      }
    } finally {
      if (mounted && ticket == _request) setState(() => _locating = false);
    }
  }

  Future<void> _openMaps(ShelterDestination shelter) async {
    final origin = _origin;
    if (origin == null) return;
    final uri = Uri.https('www.google.com', '/maps/dir/', {
      'api': '1',
      'travelmode': 'walking',
      'origin': '${origin.latitude},${origin.longitude}',
      'destination': '${shelter.latitude},${shelter.longitude}',
    });
    try {
      final opened = await launchUrl(uri, mode: LaunchMode.externalApplication);
      if (!opened && mounted) setState(() => _error = 'Maps unavailable');
    } catch (_) {
      if (mounted) setState(() => _error = 'Maps unavailable');
    }
  }

  @override
  Widget build(BuildContext context) {
    final app = AppScope.of(context), registry = app.resources;
    final now = DateTime.now();
    final cached = !registry.isCurrent('shelter') || app.auth.offlineReader;
    final places = ShelterDestination.fromResources(
      registry.items['shelter'] ?? [],
    );
    final selected = places.where((s) => s.id == _selected).firstOrNull;
    final center = selected ?? places.first;
    final eligible = selected?.canNavigate(now, cached: cached) == true;
    _routeId = selected != null && eligible && app.location && _origin != null
        ? '${selected.id}:${selected.resource?.raw['version'] ?? 'entrance'}:${_origin!.latitude}:${_origin!.longitude}:$_request'
        : null;
    final route = _route?.id == _routeId ? _route : null;
    final roads = registry.items['road'] ?? [];

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            for (final shelter in places)
              _ShelterChoice(
                shelter: shelter,
                status: shelter.status(now, cached: cached),
                key: ValueKey('shelter-choice-${shelter.id}'),
                selected: shelter.id == _selected,
                onPressed: () => unawaited(_choose(shelter)),
              ),
          ],
        ),
        const SizedBox(height: 8),
        tx(
          'Your location → Google Maps',
          size: 11,
          color: context.colors.muted,
        ),
        gap,
        ClipRRect(
          borderRadius: BorderRadius.circular(16),
          child: SizedBox(
            height: 360,
            child: AgapayGoogleMap(
              center: AgapayMapCoordinate(center.latitude, center.longitude),
              fitAll: selected == null,
              selectedMarkerId: selected?.id,
              markers: [
                for (final s in places)
                  AgapayGoogleMapMarker(
                    id: s.id,
                    title: '${s.name} · ${s.status(now, cached: cached)}',
                    position: AgapayMapCoordinate(s.latitude, s.longitude),
                    color: s.id == _selected
                        ? context.colors.link
                        : context.colors.muted,
                    glyph: 'S',
                    selected: s.id == _selected,
                  ),
                if (_origin != null && app.location)
                  AgapayGoogleMapMarker(
                    id: 'resident-origin',
                    title: 'You',
                    position: _origin!,
                    color: context.colors.green,
                    glyph: '●',
                  ),
              ],
              overlays: [
                for (final road in roads)
                  AgapayGoogleMapPolyline(
                    id: road.id,
                    title: '${road.name} · ${road.state}',
                    points: [
                      for (final p in road.data['geometry'] as List)
                        AgapayMapCoordinate(
                          (p['latitude'] as num).toDouble(),
                          (p['longitude'] as num).toDouble(),
                        ),
                    ],
                    color:
                        road.verification(now) == 'verified' &&
                            registry.isCurrent('road') &&
                            !app.auth.offlineReader &&
                            road.state != 'reopened'
                        ? '#ef4444'
                        : '#eab308',
                  ),
              ],
              route: _routeId == null
                  ? null
                  : AgapayGoogleMapRoute(
                      id: _routeId!,
                      origin: _origin!,
                      destination: AgapayMapCoordinate(
                        selected!.latitude,
                        selected.longitude,
                      ),
                    ),
              onMarkerTap: (id) {
                final shelter = places.where((s) => s.id == id).firstOrNull;
                if (shelter != null) unawaited(_choose(shelter));
              },
              onRouteUpdate: (result) {
                if (mounted &&
                    result.id == _routeId &&
                    _scope == '${app.user?.id}:${registry.areaId}') {
                  setState(() => _route = result);
                }
              },
            ),
          ),
        ),
        gap,
        if (selected == null)
          tx('Choose a shelter', size: 16, weight: 600)
        else ...[
          tx(selected.name, size: 20, weight: 700),
          if (ShelterDestination.approved.any((s) => s.id == selected.id))
            tx('Main entrance', size: 12, color: context.colors.muted),
          if (selected.status(now, cached: cached) == 'Unconfirmed')
            tx('Directions only · availability unconfirmed', size: 12),
          if (_locating) tx('Locating…', size: 14),
          if (!_locating &&
              _routeId != null &&
              (route == null || route.status == 'loading'))
            tx('Finding route…', size: 14),
          if (route?.status == 'ready')
            tx(
              '${route!.distanceMeters == null ? '—' : '${route.distanceMeters!.round()} m'} · ${route.durationSeconds == null ? '—' : '${(route.durationSeconds! / 60).ceil()} min'}',
              size: 22,
              weight: 600,
            ),
          if (route?.status == 'error')
            tx('Route unavailable.', size: 14, color: context.colors.red),
          if (_error != null) tx(_error!, size: 12, color: context.colors.red),
          tx(
            'Walking route · road conditions unconfirmed',
            size: 11,
            color: context.colors.muted,
          ),
          Wrap(
            spacing: 8,
            runSpacing: 4,
            children: [
              TextButton.icon(
                onPressed: eligible && !_locating
                    ? () => unawaited(_locate(selected))
                    : null,
                icon: const Icon(Icons.my_location, size: 18),
                label: Text(selected.resource == null ? 'Directions only' : 'Update location'),
              ),
              TextButton.icon(
                onPressed: eligible && _origin != null && app.location
                    ? () => unawaited(_openMaps(selected))
                    : null,
                icon: const Icon(Icons.directions_walk, size: 18),
                label: const Text('Open Maps'),
              ),
            ],
          ),
          tx(selected.address, size: 12),
          if (selected.resource case final resource?
              when resource.raw['verified_at'] != null &&
                  resource.verification(now) != 'unverified' &&
                  resource.verification(now) != 'withdrawn') ...[
            if (resource.data['instructions'] case final String instructions
                when instructions.isNotEmpty)
              tx(instructions, size: 12),
            for (final contact in resource.data['contacts'] as List? ?? [])
              SelectableText('${contact['name']}: ${contact['contact']}'),
          ],
          if (route?.warnings.isNotEmpty == true)
            ExpansionTile(
              title: const Text('Route notes'),
              children: [for (final warning in route!.warnings) Text(warning)],
            ),
        ],
        if (roads.isNotEmpty) ...[
          gap,
          ExpansionTile(
            key: const PageStorageKey('shelter-road-updates'),
            title: Text('Road updates · ${roads.length}'),
            children: [
              for (final road in roads)
                ResourceInstructions(
                  resource: road,
                  cached: !registry.isCurrent('road') || app.auth.offlineReader,
                ),
            ],
          ),
        ],
        if ((registry.totals['shelter'] ?? 0) > 100) _pages('shelter'),
        if ((registry.totals['road'] ?? 0) > 100) _pages('road'),
        Align(
          alignment: Alignment.centerRight,
          child: TextButton(
            onPressed: registry.busy ? null : () => registry.refresh(),
            child: const Text('Refresh'),
          ),
        ),
      ],
    );
  }

  Widget _pages(String kind) {
    final registry = AppScope.of(context).resources;
    final offset = registry.offsets[kind] ?? 0;
    return Wrap(
      spacing: 8,
      children: [
        TextButton(
          onPressed: registry.busy || offset == 0
              ? null
              : () => registry.refresh(kind: kind, offset: offset - 100),
          child: const Text('Previous'),
        ),
        Text('Page ${offset ~/ 100 + 1}'),
        TextButton(
          onPressed:
              registry.busy || offset + 100 >= (registry.totals[kind] ?? 0)
              ? null
              : () => registry.refresh(kind: kind, offset: offset + 100),
          child: const Text('Next'),
        ),
      ],
    );
  }
}

class _ShelterChoice extends StatelessWidget {
  const _ShelterChoice({
    required this.shelter,
    required this.status,
    required this.selected,
    required this.onPressed,
    super.key,
  });
  final ShelterDestination shelter;
  final String status;
  final bool selected;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) => Semantics(
    selected: selected,
    child: OutlinedButton(
      onPressed: onPressed,
      style: OutlinedButton.styleFrom(
        padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 12),
        backgroundColor: selected
            ? context.colors.link.withValues(alpha: .12)
            : context.colors.surface,
        side: BorderSide(
          color: selected ? context.colors.link : context.colors.border,
        ),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          tx(
            shelter.name,
            size: 16,
            weight: 700,
            color: selected ? context.colors.link : context.colors.text,
          ),
          tx(
            status,
            size: 12,
            weight: 600,
            color: switch (status) {
              'Available' => context.colors.green,
              'Unavailable' => context.colors.red,
              _ => context.colors.muted,
            },
          ),
          tx(shelter.capacityLabel, size: 23, display: true, weight: 600),
        ],
      ),
    ),
  );
}
