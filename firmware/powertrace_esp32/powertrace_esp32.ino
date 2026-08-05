#include <ArduinoJson.h>

constexpr uint8_t VOLTAGE_PIN = 34;
constexpr uint8_t CURRENT_PIN = 35;
constexpr uint16_t SAMPLE_RATE_HZ = 1000;

// Replace these values with calibration from the complete sensor circuit.
constexpr float VOLTS_PER_COUNT = 0.00806f;
constexpr float AMPS_PER_COUNT = 0.00250f;
constexpr float CURRENT_ZERO_COUNT = 2048.0f;

void setup() {
  Serial.begin(921600);
  analogReadResolution(12);
}

void loop() {
  const uint32_t started = micros();
  StaticJsonDocument<128> sample;
  const int voltageRaw = analogRead(VOLTAGE_PIN);
  const int currentRaw = analogRead(CURRENT_PIN);
  sample["micros"] = started;
  sample["voltage"] = voltageRaw * VOLTS_PER_COUNT;
  sample["current"] = (currentRaw - CURRENT_ZERO_COUNT) * AMPS_PER_COUNT;
  serializeJson(sample, Serial);
  Serial.println();
  const uint32_t period = 1000000UL / SAMPLE_RATE_HZ;
  const uint32_t elapsed = micros() - started;
  if (elapsed < period) delayMicroseconds(period - elapsed);
}

