
/*
  AETHERHOUND
  RF + Acoustic Covert Channel Detection
  Online Raspberry Pi Pico Simulation

  Active Buzzer: Seeed Grove SKU 107020000
  Feature: RF Threshold Hysteresis
*/

const int GREEN_LED = 14;
const int RED_LED = 15;
const int BUZZER = 16;

const int RF_SENSOR = 26;
const int SOUND_SENSOR = 27;

// RF detection thresholds
const int RF_THRESHOLD = 2500;
const int RF_CLEAR_THRESHOLD = 2300;

// RF threat state
bool rfThreatActive = false;

void setup() {

  Serial.begin(9600);

  pinMode(GREEN_LED, OUTPUT);
  pinMode(RED_LED, OUTPUT);
  pinMode(BUZZER, OUTPUT);

  pinMode(SOUND_SENSOR, INPUT);

  analogReadResolution(12);

  // Initial safe state
  digitalWrite(GREEN_LED, LOW);
  digitalWrite(RED_LED, LOW);
  digitalWrite(BUZZER, LOW);

  Serial.println("================================");
  Serial.println("       AETHERHOUND SYSTEM");
  Serial.println("================================");
  Serial.println("RF + ACOUSTIC MONITORING ACTIVE");
  Serial.println("RF HYSTERESIS ENABLED");
  Serial.println("Active Buzzer Initialized");
  Serial.println("--------------------------------");
}

void loop() {

  // Read sensor values
  int rfValue = analogRead(RF_SENSOR);
  int soundValue = digitalRead(SOUND_SENSOR);

  // RF threat analysis with hysteresis
  if (rfValue > RF_THRESHOLD) {
    rfThreatActive = true;
  }
  else if (rfValue < RF_CLEAR_THRESHOLD) {
    rfThreatActive = false;
  }

  bool rfThreat = rfThreatActive;
  bool acousticThreat = (soundValue == HIGH);

  // Display sensor readings
  Serial.print("RF Signal: ");
  Serial.print(rfValue);

  Serial.print(" | Acoustic Signal: ");
  Serial.println(soundValue);

  // Combined threat detection
  if (rfThreat || acousticThreat) {

    digitalWrite(GREEN_LED, LOW);
    digitalWrite(RED_LED, HIGH);
    digitalWrite(BUZZER, HIGH);

    Serial.println("WARNING: THREAT DETECTED!");

    if (rfThreat) {
      Serial.println("RF ANOMALY DETECTED");
    }

    if (acousticThreat) {
      Serial.println("ACOUSTIC ANOMALY DETECTED");
    }

  }
  else {

    digitalWrite(GREEN_LED, HIGH);
    digitalWrite(RED_LED, LOW);
    digitalWrite(BUZZER, LOW);

    Serial.println("STATUS: SYSTEM NORMAL");
  }

  Serial.println("--------------------------------");

  delay(500);
}
