// Local defense point-only format. Kept separate from the published v1 contract.
#pragma once
#include "transport_policy.h"
#include "forecast_message.h"
#if AGAPAY_LOCAL_OLED_FORECAST
namespace forecast {
inline bool hexIdentity(const char* value) {
  if (value == nullptr || strlen(value) != 64) return false;
  for (const char* c = value; *c; ++c) if (!((*c >= '0' && *c <= '9') || (*c >= 'a' && *c <= 'f'))) return false;
  return true;
}

inline oled::ForecastView parseLocal(const uint8_t* payload, size_t length, const char* stationId,
                                     const char* configHash, uint32_t nowMs, int64_t utcNowS, float installationHeightCm) {
  if (payload == nullptr || length == 0 || length > MAX_MESSAGE_BYTES) return reject(nowMs, "bad message");
  JsonDocument doc;
  if (deserializeJson(doc, payload, length) != DeserializationError::Ok) return reject(nowMs, "bad message");
  if ((doc["v"] | 0) != 2 || strcmp(doc["station_id"] | "", stationId) != 0 ||
      strcmp(doc["scope"] | "", "local_defense") != 0 || strcmp(doc["source_class"] | "", "physical_bench") != 0 ||
      !doc["advisory_only"].is<bool>() || !doc["advisory_only"].as<bool>() ||
      !doc["publication_eligible"].is<bool>() || doc["publication_eligible"].as<bool>() ||
      !doc["station1_qualified"].is<bool>() || doc["station1_qualified"].as<bool>()) return reject(nowMs, "local scope");
  if (!hexIdentity(configHash) || strcmp(doc["config"] | "", configHash) != 0) return reject(nowMs, "config mismatch");
  if (!isfinite(installationHeightCm) || installationHeightCm <= 0 || installationHeightCm > 1000) return reject(nowMs, "config mismatch");
  // Local point messages require synchronized UTC; an old queued message cannot
  // gain a fresh lifetime merely because the ESP32 has just reconnected.
  if (utcNowS < SYNCED_EPOCH_S) return reject(nowMs, "clock syncing");
  const int64_t published = doc["published_at"] | static_cast<int64_t>(0);
  if (published <= 0 || published > utcNowS + 5 || utcNowS - published > 60) return reject(nowMs, "clock mismatch");
  const char* status = doc["status"] | "";
  static const char* const KNOWN[] = {"available", "unavailable", "not_trained", "insufficient_data", "stale_data", "invalid_data", "service_error"};
  bool known = false;
  for (const char* candidate : KNOWN) known = known || strcmp(candidate, status) == 0;
  if (!known) return reject(nowMs, "bad message");
  oled::ForecastView view;
  view.localPointForecast = true; view.publishedUtc = published; view.receivedMs = nowMs;
  strncpy(view.status, status, sizeof(view.status) - 1);
  if (strcmp(status, "available") != 0) {
    if (!doc["points"].isNull()) return reject(nowMs, "bad message");
    view.state = oled::ForecastState::NOT_AVAILABLE;
    return view;
  }
  const int64_t input = doc["input_at"] | static_cast<int64_t>(0);
  const int64_t generated = doc["generated_at"] | static_cast<int64_t>(0);
  const int64_t until = doc["valid_until"] | static_cast<int64_t>(0);
  int64_t ttl = doc["ttl_s"] | static_cast<int64_t>(0);
  if (!hexIdentity(doc["model"] | "") || input <= 0 || input > generated || generated > published ||
      until <= utcNowS || until <= published || until > input + 120 || until > generated + 60 ||
      published - input > 120 || ttl <= 0 || ttl > 60 || ttl > until - published) return reject(nowMs, "expired or invalid");
  if (until - utcNowS < ttl) ttl = until - utcNowS;
  JsonArrayConst points = doc["points"].as<JsonArrayConst>();
  if (points.isNull() || points.size() != 3) return reject(nowMs, "bad message");
  static const int horizons[] = {30, 60, 90};
  for (JsonArrayConst point : points) {
    auto& out = view.points[view.count];
    const int horizon = point[0] | 0;
    if (point.size() != 3 || horizon != horizons[view.count] || !depthOk(point[1], out.depthCm) || out.depthCm > installationHeightCm ||
        (point[2] | static_cast<int64_t>(0)) != input + horizon * 60) return reject(nowMs, "bad message");
    out.horizonMin = static_cast<uint8_t>(horizon); ++view.count;
  }
  view.state = oled::ForecastState::AVAILABLE;
  view.lifetimeMs = static_cast<uint32_t>(ttl) * 1000UL;
  return view;
}
} // namespace forecast
#endif
