"""Provider rain outlook. Separate from measured rain and local depth forecasts."""
from datetime import datetime, timedelta, timezone
import math
import threading
import time
import httpx

PROVIDER = 'https://api.open-meteo.com/v1/forecast'
ATTRIBUTION = 'Weather data by Open-Meteo.com (CC BY 4.0)'


def format_outlook(raw, station_id, latitude, longitude, fetched_at, now):
    if now.tzinfo is None or fetched_at.tzinfo is None:
        raise ValueError('UTC-aware clock required')
    if not 0 <= (now - fetched_at).total_seconds() < 900:
        raise ValueError('Provider response expired')
    if raw.get('utc_offset_seconds') != 0:
        raise ValueError('Provider timezone mismatch')
    units = raw.get('hourly_units', {})
    if units.get('time') != 'unixtime' or units.get('precipitation') != 'mm' or units.get('precipitation_probability') != '%':
        raise ValueError('Provider units mismatch')
    hourly = raw['hourly']
    stamps, amounts, chances = [hourly[k] for k in ['time', 'precipitation', 'precipitation_probability']]
    if not len(stamps) == len(amounts) == len(chances) or len(stamps) > 200:
        raise ValueError('Provider series mismatch')
    if any(not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) for v in stamps):
        raise ValueError('Invalid provider times')
    if any(b - a != 3600 for a, b in zip(stamps, stamps[1:])):
        raise ValueError('Hourly forecast gaps or duplicates')
    windows = []
    for stamp, amount, chance in zip(stamps, amounts, chances):
        end = datetime.fromtimestamp(stamp, timezone.utc)
        start = end - timedelta(hours=1)
        if start < now:
            continue
        if any(not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) for v in [amount, chance]):
            raise ValueError('Missing provider value is not zero rain')
        if not 0 <= amount <= 2000 or not 0 <= chance <= 100:
            raise ValueError('Invalid rain forecast range')
        windows.append(dict(start_at=start.isoformat(), end_at=end.isoformat(), precipitation_mm=amount, probability_percent=chance))
        if len(windows) == 3:
            break
    if len(windows) != 3 or (datetime.fromisoformat(windows[0]['start_at']) - now).total_seconds() > 3600:
        raise ValueError('Three upcoming complete forecast hours unavailable')
    return dict(station_id=station_id, status='available', kind='provider_rain_forecast',
                checked_at=now.isoformat(), fetched_at=fetched_at.isoformat(),
                valid_until=(fetched_at + timedelta(minutes=15)).isoformat(),
                latitude=latitude, longitude=longitude, windows=windows,
                units='mm', source='Open-Meteo best_match', provider_model_run_at=None,
                attribution=ATTRIBUTION, attribution_url='https://open-meteo.com/',
                notice='Area rain forecast, not a gauge measurement or flood prediction.')


class RainForecastClient:
    def __init__(self, fetch=None, clock=None):
        self.fetch = fetch or self._fetch
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.cache = {}
        self.failures = {}
        self.lock = threading.Lock()

    @staticmethod
    def _fetch(latitude, longitude):
        with httpx.Client(timeout=6, follow_redirects=False, trust_env=False) as client:
            result = client.get(PROVIDER, params=dict(latitude=latitude, longitude=longitude,
                hourly='precipitation,precipitation_probability', forecast_hours=8,
                timeformat='unixtime', timezone='GMT'))
            result.raise_for_status()
            if len(result.content) > 100000:
                raise ValueError('Provider response too large')
            return result.json()

    def outlook(self, station_id, latitude, longitude):
        now = self.clock()
        unavailable = dict(station_id=station_id, status='unavailable', kind='provider_rain_forecast',
                           checked_at=now.isoformat(), windows=[], attribution=ATTRIBUTION,
                           attribution_url='https://open-meteo.com/',
                           notice='Area rain forecast, not a gauge measurement or flood prediction.')
        if (not isinstance(latitude, (int, float)) or not isinstance(longitude, (int, float))
                or not math.isfinite(latitude) or not math.isfinite(longitude)
                or not -90 <= latitude <= 90 or not -180 <= longitude <= 180):
            return {**unavailable, 'reason': 'Station coordinates unavailable.'}
        key = (latitude, longitude)
        with self.lock:
            try:
                cached = self.cache.get(key)
                if cached is None or not 0 <= time.monotonic() - cached[0] < 600:
                    if time.monotonic() - self.failures.get(key, -1e20) < 30:
                        return {**unavailable, 'reason': 'Rain forecast temporarily unavailable.'}
                    raw = self.fetch(latitude, longitude)
                    fetched = self.clock()
                    # Validate before caching. Failed data never refreshes expiry.
                    format_outlook(raw, station_id, latitude, longitude, fetched, fetched)
                    cached = (time.monotonic(), fetched, raw)
                    self.cache[key] = cached
                return format_outlook(cached[2], station_id, latitude, longitude, cached[1], self.clock())
            except (httpx.HTTPError, ValueError, KeyError, TypeError, OverflowError):
                self.cache.pop(key, None)
                self.failures[key] = time.monotonic()
                return {**unavailable, 'reason': 'Rain forecast temporarily unavailable.'}
