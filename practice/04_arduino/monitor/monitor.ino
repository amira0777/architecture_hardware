// Периодическое чтение A0 с усреднением по неперекрывающимся окнам.
constexpr uint8_t LED_OUT = 9, PIEZO_OUT = 8;
constexpr uint8_t WINDOW = 8;
constexpr uint32_t STEP_MS = 25;
uint32_t lastRead;
uint16_t sumCode = 0;
uint8_t countCode = 0;
bool ringing = false;

void setup() {
  Serial.begin(9600);
  pinMode(PIEZO_OUT, OUTPUT);
  pinMode(LED_OUT, OUTPUT);
  digitalWrite(LED_OUT, LOW);
  noTone(PIEZO_OUT);
  Serial.println("time_ms,raw,voltage,sensor_ok,alarm");
  lastRead = millis();
}

void publish(uint32_t t, uint16_t code) {
  const bool inRange = (code > 5) && (code < 1018);
  const float volts = code * (5.0f / 1023.0f);
  const bool alarm = inRange && volts > 3.0f;
  if (alarm != ringing) {
    ringing = alarm;
    digitalWrite(LED_OUT, ringing ? HIGH : LOW);
    if (ringing) tone(PIEZO_OUT, 1000);
    else noTone(PIEZO_OUT);
  }

  Serial.print(t);
  Serial.print(',');
  Serial.print(code);
  Serial.print(',');
  Serial.print(volts, 3);
  Serial.print(',');
  Serial.print(inRange ? 1 : 0);
  Serial.print(',');
  Serial.println(alarm ? 1 : 0);
}

void loop() {
  const uint32_t t = millis();
  if (t - lastRead < STEP_MS) return;
  lastRead = t;
  sumCode += analogRead(A0);
  if (++countCode == WINDOW) {
    publish(t, (sumCode + WINDOW / 2) / WINDOW);
    countCode = 0;
    sumCode = 0;
  }
}
