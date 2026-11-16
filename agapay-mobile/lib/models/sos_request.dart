class SosRequest {
  SosRequest.fromJson(Map<String, dynamic> json)
    : id = json['id'] as int,
      version = json['version'] as int? ?? 1,
      requestId = json['request_id'] as String,
      practice = json['practice'] != false,
      officerReadyConfirmed = json['officer_ready_confirmed'] == true,
      officerReadyConfirmedBy = json['officer_ready_confirmed_by'] as String?,
      officerReadyConfirmedAt = _date(json['officer_ready_confirmed_at']),
      hasResponseDrill = json['has_response_drill'] == true,
      status = json['status'] as String,
      location = json['location'] as String,
      message = json['message'] as String,
      latitude = (json['latitude'] as num?)?.toDouble(),
      longitude = (json['longitude'] as num?)?.toDouble(),
      locationSource = json['location_source'] as String,
      accuracyM = (json['accuracy_m'] as num?)?.toDouble(),
      locationRecordedAt = _date(json['location_recorded_at']),
      createdAt = DateTime.parse(json['created_at'] as String),
      acknowledgedBy = json['acknowledged_by_name'] as String?,
      acknowledgedAt = _date(json['acknowledged_at']),
      resolvedBy = json['resolved_by_name'] as String?,
      resolvedAt = _date(json['resolved_at']),
      resolutionNote = json['resolution_note'] as String?;
  final int id, version;
  final bool practice, officerReadyConfirmed, hasResponseDrill;
  final String? officerReadyConfirmedBy;
  final DateTime? officerReadyConfirmedAt;
  bool get officerReady =>
      officerReadyConfirmed &&
      officerReadyConfirmedBy?.isNotEmpty == true &&
      officerReadyConfirmedAt != null;
  String get displayStatus => status == 'RESOLVED'
      ? 'Resolved'
      : officerReady
      ? 'Approved'
      : status == 'ACKNOWLEDGED'
      ? 'Under review'
      : 'Pending';
  final String requestId, status, location, message;
  final String locationSource;
  final double? latitude, longitude;
  final double? accuracyM;
  final DateTime? locationRecordedAt;
  final DateTime createdAt;
  final String? acknowledgedBy, resolvedBy, resolutionNote;
  final DateTime? acknowledgedAt, resolvedAt;
  static DateTime? _date(dynamic value) =>
      value == null ? null : DateTime.parse(value as String);
}

String sosTime(DateTime value) {
  final local = value.toLocal();
  String two(int n) => n.toString().padLeft(2, '0');
  return '${local.year}-${two(local.month)}-${two(local.day)} ${two(local.hour)}:${two(local.minute)}';
}
