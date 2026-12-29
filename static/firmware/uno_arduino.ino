// The classic "blink without delay", compiled with the official Arduino core.
const int LED = 13;
const unsigned long PERIOD = 300;
unsigned long previous = 0;
bool on = false;

void setup() {
  Serial.begin(9600);
  pinMode(LED, OUTPUT);
  Serial.println("Type a letter");
}

void loop() {
  unsigned long now = millis();
  if (now - previous >= PERIOD) {      // correct even when millis() wraps around
    previous = now;
    on = !on;
    digitalWrite(LED, on);
  }
  if (Serial.available()) {            // still answers at once: nothing blocks the loop
    char c = Serial.read();
    Serial.print("You typed ");
    Serial.println(c);
  }
}
