import 'dart:math' as math;
import '../../core/ui.dart';

/// Resident charts retain real time spacing and leave missing intervals open.
List<double>? residentChartPositions(List<DateTime?> times) {
  if (times.isEmpty || times.any((t) => t == null)) return null;
  if (times.length == 1) return const [.5];
  final stamps = times.map((t) => t!.microsecondsSinceEpoch).toList();
  for (var i = 1; i < stamps.length; i++) {
    if (stamps[i] <= stamps[i - 1]) return null;
  }
  final span = stamps.last - stamps.first;
  return stamps.map((t) => (t - stamps.first) / span).toList();
}

String residentChartTime(DateTime value, {bool seconds = false}) {
  final at = value.toUtc().add(const Duration(hours: 8));
  return '${at.hour.toString().padLeft(2, '0')}:${at.minute.toString().padLeft(2, '0')}${seconds ? ':${at.second.toString().padLeft(2, '0')}' : ''}';
}

bool _showSeconds(List<DateTime?> times) {
  for (var i = 1; i < times.length; i++) {
    if (times[i]!.difference(times[i - 1]!) < const Duration(minutes: 1)) {
      return true;
    }
  }
  return false;
}

class ResidentTrendChart extends StatelessWidget {
  const ResidentTrendChart({
    required this.values,
    required this.times,
    required this.unit,
    this.bars = false,
    this.maximumGap = const Duration(minutes: 5),
    this.formatValue,
    this.timeLabels,
    super.key,
  });
  final List<double?> values;
  final List<DateTime?> times;
  final String unit;
  final bool bars;
  final Duration maximumGap;
  final String Function(double)? formatValue;
  final List<String>? timeLabels;

  @override
  Widget build(BuildContext context) {
    // Keep the resident view focused on recent readings, without aggregating
    // or inventing any intermediate values. Staff retain the full feed on web.
    final offset = math.max(0, values.length - 12);
    final recent = values.skip(offset).toList();
    final stamps = times.length == values.length
        ? times.skip(offset).toList()
        : <DateTime?>[];
    final positions = residentChartPositions(stamps);
    final labels = timeLabels?.length == values.length
        ? timeLabels!.skip(offset).toList()
        : null;
    final valid = recent.whereType<double>().where((v) => v.isFinite).toList();
    final format = formatValue ?? (double v) => v.toStringAsFixed(1);
    if (valid.isEmpty ||
        positions == null ||
        (timeLabels != null && labels == null)) {
      return Padding(
        padding: const EdgeInsets.symmetric(vertical: 22),
        child: Text(
          valid.isEmpty ? 'No readings yet' : 'Time unavailable',
          textAlign: TextAlign.center,
          style: TextStyle(color: context.colors.muted),
        ),
      );
    }
    final scale = MediaQuery.textScalerOf(context).scale(1).clamp(1.0, 2.0);
    final semantics = [
      for (var i = 0; i < recent.length; i++)
        '${labels?[i] ?? residentChartTime(stamps[i]!, seconds: _showSeconds(stamps))}: ${recent[i] == null || !recent[i]!.isFinite ? 'unavailable' : '${format(recent[i]!)} $unit'}',
    ].join('. ');
    return Column(
      crossAxisAlignment: CrossAxisAlignment.end,
      children: [
        tx('$unit · PHT', size: 11, color: context.colors.muted),
        const SizedBox(height: 8),
        Semantics(
          label: semantics,
          child: ExcludeSemantics(
            child: LayoutBuilder(
              builder: (context, box) => SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                child: CustomPaint(
                  size: Size(
                    math.max(box.maxWidth, recent.length * 64.0 * scale),
                    120 + 80 * scale,
                  ),
                  painter: _ResidentTrendPainter(
                    values: recent,
                    times: stamps,
                    positions: positions,
                    color: context.colors.link,
                    text: context.colors.text,
                    muted: context.colors.muted,
                    surface: context.colors.surface,
                    bars: bars,
                    scale: scale,
                    maximumGap: maximumGap,
                    format: format,
                    direction: Directionality.of(context),
                    timeLabels: labels,
                  ),
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }
}

class _ResidentTrendPainter extends CustomPainter {
  _ResidentTrendPainter({
    required this.values,
    required this.times,
    required this.positions,
    required this.color,
    required this.text,
    required this.muted,
    required this.surface,
    required this.bars,
    required this.scale,
    required this.maximumGap,
    required this.format,
    required this.direction,
    this.timeLabels,
  });
  final List<double?> values;
  final List<DateTime?> times;
  final List<double> positions;
  final Color color, text, muted, surface;
  final bool bars;
  final double scale;
  final Duration maximumGap;
  final String Function(double) format;
  final TextDirection direction;
  final List<String>? timeLabels;

  @override
  void paint(Canvas canvas, Size size) {
    final valid = values.whereType<double>().where((v) => v.isFinite).toList();
    final minimum = valid.reduce(math.min), maximum = valid.reduce(math.max);
    final margin = math.max(1.0, (maximum - minimum) * .3);
    final low = bars ? 0.0 : math.max(0.0, minimum - margin);
    final high = math.max(low + 1, maximum + margin);
    final top = 32 * scale, bottom = size.height - 34 * scale;
    final inset = 28 * scale;
    Offset point(int i) => Offset(
      inset + positions[i] * (size.width - 2 * inset),
      bottom - ((values[i]! - low) / (high - low)) * (bottom - top),
    );
    void drawSegment(List<Offset> points) {
      if (points.isEmpty) return;
      final path = Path()..moveTo(points.first.dx, points.first.dy);
      for (final p in points.skip(1)) {
        path.lineTo(p.dx, p.dy);
      }
      if (points.length > 1) {
        final area = Path.from(path)
          ..lineTo(points.last.dx, bottom)
          ..lineTo(points.first.dx, bottom)
          ..close();
        canvas.drawPath(
          area,
          Paint()
            ..shader = LinearGradient(
              begin: Alignment.topCenter,
              end: Alignment.bottomCenter,
              colors: [
                color.withValues(alpha: .2),
                color.withValues(alpha: .01),
              ],
            ).createShader(Rect.fromLTRB(0, top, size.width, bottom)),
        );
        canvas.drawPath(
          path,
          Paint()
            ..color = color
            ..strokeWidth = 2.5
            ..style = PaintingStyle.stroke
            ..strokeCap = StrokeCap.round,
        );
      }
      for (final p in points) {
        canvas.drawCircle(p, 5, Paint()..color = surface);
        canvas.drawCircle(p, 3.5, Paint()..color = color);
      }
    }

    var segment = <Offset>[];
    for (var i = 0; i < values.length; i++) {
      final value = values[i];
      if (value == null || !value.isFinite) {
        drawSegment(segment);
        segment = [];
        continue;
      }
      if (i > 0 && times[i]!.difference(times[i - 1]!) > maximumGap) {
        drawSegment(segment);
        segment = [];
      }
      final p = point(i);
      if (bars) {
        if (value == 0) {
          canvas.drawCircle(Offset(p.dx, bottom), 3, Paint()..color = color);
        } else {
          canvas.drawRRect(
            RRect.fromRectAndRadius(
              Rect.fromLTRB(p.dx - 7, p.dy, p.dx + 7, bottom),
              const Radius.circular(7),
            ),
            Paint()..color = color,
          );
        }
      } else {
        segment.add(p);
      }
    }
    if (!bars) drawSegment(segment);

    var previousLabel = -double.infinity;
    final crossesDate =
        times.first!.toUtc().add(const Duration(hours: 8)).day !=
        times.last!.toUtc().add(const Duration(hours: 8)).day;
    for (var i = 0; i < values.length; i++) {
      final x = inset + positions[i] * (size.width - 2 * inset);
      if (x - previousLabel < 52 * scale && i != values.length - 1) continue;
      // Prefer the last time label when a cluster would overlap it.
      if (i != values.length - 1 &&
          positions.last * (size.width - 2 * inset) + inset - x < 52 * scale) {
        continue;
      }
      previousLabel = x;
      final value = values[i];
      final known = value != null && value.isFinite;
      _label(
        canvas,
        known ? format(value) : '—',
        Offset(x, known ? point(i).dy - 25 * scale : bottom - 25 * scale),
        text,
        13 * scale,
        size.width,
      );
      final at = times[i]!.toUtc().add(const Duration(hours: 8));
      _label(
        canvas,
        timeLabels?[i] ??
            '${residentChartTime(times[i]!, seconds: _showSeconds(times))}${crossesDate ? '\n${at.month}/${at.day}' : ''}',
        Offset(x, bottom + 12),
        muted,
        11 * scale,
        size.width,
      );
    }
  }

  void _label(
    Canvas canvas,
    String value,
    Offset at,
    Color color,
    double fontSize,
    double width,
  ) {
    final painter = TextPainter(
      text: TextSpan(
        text: value,
        style: TextStyle(
          color: color,
          fontSize: fontSize,
          fontFamily: 'Inter',
          height: 1.2,
        ),
      ),
      textAlign: TextAlign.center,
      textDirection: direction,
    )..layout();
    painter.paint(
      canvas,
      Offset(
        (at.dx - painter.width / 2).clamp(
          0,
          math.max(0, width - painter.width),
        ),
        at.dy,
      ),
    );
    painter.dispose();
  }

  @override
  bool shouldRepaint(_ResidentTrendPainter old) =>
      old.values != values ||
      old.times != times ||
      old.color != color ||
      old.text != text ||
      old.muted != muted ||
      old.surface != surface ||
      old.scale != scale ||
      old.bars != bars ||
      old.maximumGap != maximumGap ||
      old.timeLabels != timeLabels ||
      old.format != format ||
      old.direction != direction;
}
