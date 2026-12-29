// Mạch mẫu dùng linh kiện số, máy hiện sóng và thiết bị đầu cuối cho khung dựng mạch: [tên, mạch, {nn, giay, ma, nhap}].
// nhap: chữ gõ sẵn vào thiết bị đầu cuối, {tên linh kiện hoặc "usb": [[giây, chữ]]}. Nạp trước dung_mach.js.
globalThis.machMau = [
  [T("Uno: LCD 16×2 và cảm biến DHT22", "Uno: 16×2 LCD and a DHT22 sensor"), `VDK U1 8,3 bo=uno
W 8,5 6,5
GND G1 6,5
NOI V5 8,3 t
NOI SDA 8,10 t
NOI SCL 8,11 t
LK U2 26,3 kieu=lcd dc=x27
W 26,3 23,3
GND G2 23,3
NOI V5 26,4 t
NOI SDA 26,5 t
NOI SCL 26,6 t
LK U3 26,13 kieu=dht a1=27.5 a2=64
NOI V5 26,13 t
W 16,14 26,14
W 26,15 23,15
GND G3 23,15`, { nn: "ino", giay: 5, ma: `#include <LiquidCrystal_I2C.h>
#include <DHT.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);
DHT dht(2, DHT22);

void setup() {
    Serial.begin(115200);
    lcd.init();
    lcd.backlight();
    dht.begin();
    lcd.print("Hello, FFA!");
}

void loop() {
    delay(2000);
    float t = dht.readTemperature(), h = dht.readHumidity();
    if (isnan(t)) {
        Serial.println("DHT22: no answer");
        return;
    }
    lcd.setCursor(0, 1);
    lcd.print(t, 1);
    lcd.print(" C  ");
    lcd.print(h, 1);
    lcd.print(" %");
    Serial.print(t, 1);
    Serial.print(" ");
    Serial.println(h, 1);
}
` }],
  [T("Uno: HC-SR04 đo khoảng cách, servo quay theo", "Uno: HC-SR04 distance drives a servo"), `VDK U1 8,3 bo=uno
W 8,5 6,5
GND G1 6,5
NOI V5 8,3 t
LK U2 26,4 kieu=sr04 a1=10 a2=60 ky=4
NOI V5 26,4 t
W 16,7 20,7 20,5 26,5
W 16,6 26,6
W 26,7 23,7
GND G2 23,7
LK U3 26,13 kieu=servo
W 26,13 23,13
GND G3 23,13
NOI V5 26,14 t
W 16,10 20,10 20,15 26,15`, { nn: "ino", giay: 5, ma: `#include <Servo.h>

const int TRIG = 9, ECHO = 10;
Servo servo;

void setup() {
    Serial.begin(115200);
    pinMode(TRIG, OUTPUT);
    pinMode(ECHO, INPUT);
    servo.attach(6);
}

void loop() {
    digitalWrite(TRIG, HIGH);
    delayMicroseconds(10);
    digitalWrite(TRIG, LOW);
    unsigned long us = pulseIn(ECHO, HIGH, 30000);
    float cm = us * 0.0343 / 2;
    servo.write(constrain(map((long)cm, 10, 60, 0, 180), 0, 180));
    Serial.print(cm, 1);
    Serial.println(" cm");
    delay(100);
}
` }],
  [T("ESP32-S3: OLED và cảm biến nghiêng MPU6050", "ESP32-S3: OLED and an MPU6050 tilt sensor"), `VDK U1 8,2 bo=s3
W 8,21 6,21
GND G1 6,21
NOI V33 8,2 t
NOI SDA 8,11 t
NOI SCL 8,14 t
LK U2 26,3 kieu=oled dc=x3c
W 26,3 23,3
GND G2 23,3
NOI V33 26,4 t
NOI SDA 26,5 t
NOI SCL 26,6 t
LK U3 26,14 kieu=mpu a1=-60 a2=60 ky=4
W 26,14 23,14
GND G3 23,14
NOI V33 26,15 t
NOI SDA 26,16 t
NOI SCL 26,17 t`, { nn: "py", giay: 2, ma: `from machine import I2C, Pin
from math import atan2, degrees
from ssd1306 import SSD1306_I2C
from time import sleep_ms

i2c = I2C(0, sda=Pin(8), scl=Pin(9), freq=400000)
print([hex(a) for a in i2c.scan()])
oled = SSD1306_I2C(128, 64, i2c)
i2c.writeto_mem(0x68, 0x6B, b"\\x00")

def read16(reg):
    hi, lo = i2c.readfrom_mem(0x68, reg, 2)
    v = hi << 8 | lo
    return v - 65536 if v > 32767 else v

while True:
    angle = degrees(atan2(read16(0x3D), read16(0x3F)))
    oled.fill(0)
    oled.text("Tilt: %.0f deg" % angle, 0, 0)
    oled.line(64, 40, 64 + int(angle / 2), 20, 1)
    oled.rect(0, 12, 128, 52, 1)
    oled.show()
    print("%.1f" % angle)
    sleep_ms(100)
` }],
  [T("Uno và thiết bị đầu cuối ảo qua UART", "Uno and a virtual terminal over UART"), `VDK U1 8,3 bo=uno D8=0
W 8,5 6,5
GND G1 6,5
R R1 19,8 23,8 R=220
D D1 23,8 23,12 nn=2 is=1.5e-19 nhan=LED
W 16,8 19,8
GND G2 23,12
LK VT1 28,15 kieu=vt baud=9600
W 16,15 28,15
W 16,16 28,16
LK OSC1 28,5 kieu=osc
W 28,5 26,5 26,15`, { nn: "ino", giay: 5, nhap: { VT1: [[1, "on\n"], [3, "off\n"]] }, ma: `const int LED = 8;

void setup() {
    pinMode(LED, OUTPUT);
    Serial.begin(9600);
    Serial.println("Type on or off");
}

void loop() {
    if (Serial.available()) {
        String cmd = Serial.readStringUntil('\\n');
        if (cmd == "on") digitalWrite(LED, HIGH);
        if (cmd == "off") digitalWrite(LED, LOW);
        Serial.print("LED ");
        Serial.println(digitalRead(LED) ? "ON" : "OFF");
    }
}
` }],
  [T("Máy hiện sóng: PWM và bộ lọc RC", "Oscilloscope: PWM and an RC filter"), `VDK U1 8,3 bo=uno D9=pwm:50:490
W 8,5 6,5
GND G1 6,5
R R1 20,7 24,7 R=10k
C C1 24,7 24,11 C=1u
W 16,7 20,7
GND G2 24,11
LK OSC1 30,6 kieu=osc
W 18,7 18,4 27,4 27,6 30,6
W 24,7 30,7`, { nn: "ino", giay: 1, ma: `void setup() {
    pinMode(9, OUTPUT);
}

void loop() {
    for (int i = 0; i < 64; i++) {
        analogWrite(9, 128 + 100 * sin(2 * PI * i / 64));
        delay(8);
    }
}
` }],
  [T("Blue Pill: tổng hợp sóng sin bằng DAC (DSP, DDS)", "Blue Pill: sine synthesis with a DAC (DSP, DDS)"), `VDK U1 8,3 bo=bluepill
W 8,21 6,21
GND G1 6,21
NOI V33 8,22 t
NOI SCL 8,16 t
NOI SDA 8,17 t
LK U2 22,6 kieu=dac dc=x60
W 22,6 20,6
GND G2 20,6
NOI V33 22,7 t
NOI SDA 22,8 t
NOI SCL 22,9 t
R R1 32,6 32,10 R=10k
GND G3 32,10
W 29,6 32,6
LK OSC1 35,5 kieu=osc
W 32,6 32,5 35,5
NOI SCL 35,6 t`, { nn: "ino", giay: 0.1, ma: `#include <Wire.h>

const float FS = 5000, FOUT = 100;
uint16_t table[256];
uint32_t phase = 0, step = FOUT / FS * 4294967296.0;

void setup() {
    for (int i = 0; i < 256; i++) table[i] = 2048 + 1900 * sin(2 * PI * i / 256);
    Wire.begin();
    Wire.setClock(400000);
}

void loop() {
    static unsigned long next = micros();
    while ((long)(micros() - next) < 0) {}
    next += 1000000 / FS;
    uint16_t v = table[phase >> 24];
    phase += step;
    Wire.beginTransmission(0x60);
    Wire.write(v >> 8);
    Wire.write(v & 255);
    Wire.endTransmission();
}
` }],
  [T("Uno: 74HC595 và LED 7 đoạn", "Uno: 74HC595 and a 7-segment display"), `VDK U1 8,3 bo=uno
W 8,5 6,5
GND G1 6,5
NOI V5 8,3 t
LK U2 22,4 kieu=hc595
W 16,5 19,5 19,4 22,4
W 16,3 21,3 21,5 22,5
W 16,6 22,6
W 22,7 21,7
GND G2 21,7
NOI V5 22,8 t
NOI V5 22,9 t
W 22,10 21,10
GND G3 21,10
LK U3 36,4 kieu=led7
W 29,4 36,4
W 29,5 36,5
W 29,6 36,6
W 29,7 36,7
W 29,8 36,8
W 29,9 36,9
W 29,10 36,10
W 29,11 36,11
R R1 34,14 34,18 R=100
W 36,12 34,12 34,14
GND G4 34,18`, { nn: "ino", giay: 5, ma: `const int DATA = 11, CLOCK = 13, LATCH = 10;
const byte DIGIT[] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};

void setup() {
    pinMode(DATA, OUTPUT);
    pinMode(CLOCK, OUTPUT);
    pinMode(LATCH, OUTPUT);
}

void loop() {
    for (int i = 0; i < 10; i++) {
        digitalWrite(LATCH, LOW);
        shiftOut(DATA, CLOCK, MSBFIRST, DIGIT[i]);
        digitalWrite(LATCH, HIGH);
        delay(400);
    }
}
` }],
  [T("ESP32-C3: đọc biến trở qua ADC MCP3004 (SPI)", "ESP32-C3: read a potentiometer through an MCP3004 (SPI)"), `VDK U1 8,3 bo=c3
W 8,10 6,10
GND G1 6,10
NOI V33 8,3 t
LK U2 30,5 kieu=adc
BT RV1 24,3 R=10k vtri=30
NOI V33 24,3 t
W 24,7 24,8
GND G2 24,8
W 28,5 30,5
W 30,6 30,7 30,8 28,8
GND G3 28,8
NOI V33 30,9 t
W 30,10 28,10
GND G4 28,10
NOI CLK 37,5
NOI DOUT 37,6
NOI DIN 37,7
NOI CS 37,8
NOI CLK 16,10
NOI DOUT 16,9
NOI DIN 16,8
NOI CS 16,7
LK OSC1 24,14 kieu=osc
NOI CS 24,14 t
NOI CLK 24,15 t
NOI DIN 24,16 t
NOI DOUT 24,17 t`, { nn: "py", giay: 0.1, ma: `from machine import SPI, Pin
from time import sleep_ms

cs = Pin(7, Pin.OUT, value=1)
spi = SPI(1, 500000, sck=Pin(4), miso=Pin(5), mosi=Pin(6))

def read(ch):
    rx = bytearray(3)
    cs(0)
    spi.write_readinto(bytes([1, (8 | ch) << 4, 0]), rx)
    cs(1)
    return (rx[1] & 3) << 8 | rx[2]

while True:
    raw = read(0)
    print(raw, "%.2f V" % (raw * 3.3 / 1024))
    sleep_ms(20)
` }],
  [T("ESP32-C5: ghi và đọc lại EEPROM 24C02", "ESP32-C5: write and read back a 24C02 EEPROM"), `VDK U1 8,3 bo=c5
W 8,16 6,16
GND G1 6,16
NOI V33 8,3 t
NOI SDA 8,6 t
NOI SCL 8,7 t
LK U2 24,5 kieu=eeprom
W 24,5 21,5
GND G2 21,5
NOI V33 24,6 t
NOI SDA 24,7 t
NOI SCL 24,8 t`, { nn: "py", giay: 0.1, ma: `from machine import I2C, Pin
from time import ticks_us, ticks_diff

i2c = I2C(0, sda=Pin(0), scl=Pin(1), freq=100000)
ADDR = 0x50

def wait_ready():
    t = ticks_us()
    while True:
        try:
            i2c.writeto(ADDR, b"")
            return ticks_diff(ticks_us(), t)
        except OSError:
            pass

data = b"FFA 2026"
i2c.writeto_mem(ADDR, 0, data)
print("write cycle:", wait_ready(), "us")
print(i2c.readfrom_mem(ADDR, 0, 8))
` }],
  [T("ESP32-S3: dải LED WS2812", "ESP32-S3: a WS2812 LED strip"), `VDK U1 8,2 bo=s3
W 8,21 6,21
GND G1 6,21
NOI V33 8,2 t
LK U2 22,15 kieu=ws
NOI V33 22,15 t
W 16,16 22,16
W 22,17 20,17
GND G2 20,17`, { nn: "py", giay: 2, ma: `from machine import Pin
from neopixel import NeoPixel
from time import sleep_ms

np = NeoPixel(Pin(48), 8)

def wheel(p):
    p %= 256
    if p < 85:
        return (255 - p * 3, p * 3, 0)
    if p < 170:
        p -= 85
        return (0, 255 - p * 3, p * 3)
    p -= 170
    return (p * 3, 0, 255 - p * 3)

k = 0
while True:
    for i in range(8):
        np[i] = wheel(k + i * 32)
    np.write()
    k += 8
    sleep_ms(50)
` }],
  [T("ESP32-C3: giải câu NMEA của GPS qua UART", "ESP32-C3: decode GPS NMEA over UART"), `VDK U1 8,3 bo=c3
W 8,10 6,10
GND G1 6,10
NOI V33 8,3 t
LK U2 24,5 kieu=gps baud=9600
NOI V33 24,5 t
W 16,4 20,4 20,6 24,6
W 24,7 22,7
GND G2 22,7
LK OSC1 24,12 kieu=osc
W 20,6 20,12 24,12`, { nn: "ino", giay: 5, ma: `void setup() {
    Serial.begin(115200);
    Serial1.begin(9600, SERIAL_8N1, 20, -1);
}

bool valid(const String &s) {
    int star = s.indexOf("*");
    if (s.charAt(0) != '$' || star < 0) return false;
    uint8_t sum = 0;
    for (int i = 1; i < star; i++) sum ^= s.charAt(i);
    return sum == strtol(s.c_str() + star + 1, nullptr, 16);
}

double degrees_(const String &f) {
    double v = atof(f.c_str());
    int d = v / 100;
    return d + (v - d * 100) / 60;
}

void loop() {
    if (!Serial1.available()) return;
    String s = Serial1.readStringUntil('\\n');
    if (!valid(s)) {
        Serial.println("bad checksum");
        return;
    }
    String f[10];
    int k = 0;
    for (unsigned i = 0; i < s.size() && k < 10; i++) s[i] == ',' ? (void)k++ : f[k].push_back(s[i]);
    Serial.printf("%s  %.5f %s  %.5f %s\\n", f[1].c_str(), degrees_(f[3]), f[4].c_str(), degrees_(f[5]), f[6].c_str());
}
` }],
  [T("Uno: động cơ DC qua MOSFET", "Uno: a DC motor through a MOSFET"), `VDK U1 8,3 bo=uno D3=pwm:60:490
W 8,5 6,5
GND G1 6,5
N M1 24,13 vt=2 k=2
W 16,13 24,13
R R1 20,13 20,17 R=10k
GND G2 20,17
W 26,15 26,16
GND G3 26,16
LK M2 30,6 kieu=dc R=4 k=0.01
W 30,10 26,10 26,11
V V1 38,5 38,12 dc=9
W 30,6 30,5 38,5
GND G4 38,12
D D1 26,10 26,5
W 26,5 30,5`, { nn: "ino", giay: 2, ma: `void setup() {
    pinMode(3, OUTPUT);
}

void loop() {
    analogWrite(3, 80);
    delay(700);
    analogWrite(3, 230);
    delay(700);
    analogWrite(3, 0);
    delay(600);
}
` }],
  [T("Blue Pill: đếm encoder quay bằng ngắt", "Blue Pill: count a rotary encoder with interrupts"), `VDK U1 8,3 bo=bluepill
W 8,21 6,21
GND G1 6,21
NOI V33 8,22 t
LK U2 24,11 kieu=enc vg=1.5 n=20
NOI V33 24,11 t
W 16,13 20,13 20,12 24,12
W 16,12 19,12 19,14 22,14 22,13 24,13
W 24,14 24,15
GND G2 24,15`, { nn: "ino", giay: 2, ma: `volatile long count = 0;

void onA() {
    digitalRead(PA1) == digitalRead(PA2) ? count = count - 1 : count = count + 1;
}

void setup() {
    Serial.begin(115200);
    pinMode(PA1, INPUT);
    pinMode(PA2, INPUT);
    attachInterrupt(digitalPinToInterrupt(PA1), onA, CHANGE);
}

void loop() {
    static long last = 0;
    delay(200);
    long c = count;
    Serial.print(c);
    Serial.print("  ");
    Serial.print((c - last) / 40.0 / 0.2 * 60, 0);
    Serial.println(" rpm");
    last = c;
}
` }],
  [T("Blue Pill: lập lịch ba tác vụ, đo độ rung", "Blue Pill: three scheduled tasks, measuring jitter"), `VDK U1 8,3 bo=bluepill
W 8,21 6,21
GND G1 6,21
LK OSC1 24,11 kieu=osc
W 16,14 20,14 20,11 24,11
W 16,13 21,13 21,12 24,12
W 16,12 19,12 19,16 23,16 23,13 24,13`, { nn: "ino", giay: 0.1, ma: `struct Task { int pin; unsigned long period, cost, next, worst; };
Task tasks[] = {{PA0, 1000, 200, 0, 0}, {PA1, 5000, 900, 0, 0}, {PA2, 20000, 4000, 0, 0}};

void setup() {
    Serial.begin(115200);
    for (Task &t : tasks) pinMode(t.pin, OUTPUT);
}

void loop() {
    for (Task &t : tasks) {
        unsigned long now = micros();
        if ((long)(now - t.next) < 0) continue;
        t.worst = max(t.worst, now - t.next);
        t.next += t.period;
        digitalWrite(t.pin, HIGH);
        delayMicroseconds(t.cost);
        digitalWrite(t.pin, LOW);
        break;
    }
    static bool done = false;
    if (!done && millis() >= 90) {
        done = true;
        for (Task &t : tasks) Serial.printf("period %lu us: worst delay %lu us\\n", t.period, t.worst);
    }
}
` }],
  [T("ESP32-C3: ngủ sâu để tiết kiệm pin", "ESP32-C3: deep sleep to save the battery"), `VDK U1 8,3 bo=c3 IO4=0
W 8,10 6,10
GND G1 6,10
R R1 20,10 24,10 R=330
D D1 24,10 24,14 nn=2 is=1.5e-19 nhan=LED
W 16,10 20,10
GND G2 24,14`, { nn: "py", giay: 10, ma: `from machine import Pin, RTC, deepsleep
from time import sleep_ms

rtc = RTC()
n = int(rtc.memory() or b"0") + 1
rtc.memory(str(n))

led = Pin(4, Pin.OUT, value=1)
print("wake", n)
sleep_ms(50)
led.value(0)
deepsleep(1950)
` }],
  [T("FPGA: bộ đếm, LUT4 và flip-flop", "FPGA: counter, LUT4 and flip-flop"), `V V1 4,5 4,10 vuong cao=3.3 thap=0 f=1k duty=0.5
GND G1 4,10
LK U1 10,5 kieu=dem
W 4,5 10,5
W 10,6 9,6
GND G2 9,6
LK U2 22,5 kieu=lut lut=x7e00 ff=1
W 16,5 22,5
W 16,6 22,6
W 16,7 22,7
W 16,8 22,8
W 22,9 20,9 20,12 7,12 7,5
R R1 32,5 32,9 R=10k
W 29,5 32,5
GND G3 32,9
LK OSC1 36,4 kieu=osc
W 32,5 32,4 36,4
W 7,5 7,3 34,3 34,5 36,5
W 18,5 18,10 34,10 34,6 36,6
W 19,8 19,11 35,11 35,7 36,7`, { giay: 0.032 }],
  [T("SDR: trộn xuống hai nhánh I và Q", "SDR: mixing down to I and Q"), `V V1 4,6 4,11 sin=1 f=11k dc=0
GND G1 4,11
V V2 10,16 10,20 sin=1 f=10k dc=0
GND G2 10,20
V V3 16,16 16,20 sin=1 f=10k dc=0 pha=1.5708
GND G3 16,20
MX X1 18,5 kh=1
MX X2 18,11 kh=1
W 4,6 4,5 18,5
W 14,5 14,11 18,11
W 10,16 10,7 18,7
W 16,16 16,13 18,13
R R1 24,6 28,6 R=10k
C C1 28,6 28,9 C=5n
GND G4 28,9
R R2 24,12 28,12 R=10k
C C2 28,12 28,15 C=5n
GND G5 28,15
W 22,6 24,6
W 22,12 24,12
LK OSC1 34,6 kieu=osc
W 28,6 34,6
W 28,12 31,12 31,7 34,7
W 4,5 4,3 32,3 32,8 34,8`, { giay: 0.004 }],
];
// Mẫu Rust chạy trên đúng mạch của một mẫu ở trên (tìm theo tên tiếng Anh hoặc tiếng Việt)
for (const [vi, en, goc, giay, ma, nhap] of [
  ["Rust, Uno: đọc lệnh từ cổng nối tiếp", "Rust, Uno: read commands from the serial port", "UART", 5, `use bo::prelude::*;
use std::fmt::Write;

fn main() -> ! {
    let mut led = Output::new(D8, Level::Low);
    let mut uart = Uart::new(0, 9600, -1, -1);
    let mut line = String::new();
    writeln!(uart, "Type on, off or toggle").unwrap();

    loop {
        let Some(byte) = uart.read_byte() else { continue };
        if byte != b'\\n' {
            line.push(byte as char);
            continue;
        }
        let answer = match line.trim() {
            "on" => { led.set_high(); "LED ON" }
            "off" => { led.set_low(); "LED OFF" }
            "toggle" => { led.toggle(); "LED toggled" }
            _ => "unknown command",
        };
        writeln!(uart, "{answer}").unwrap();
        line.clear();
    }
}
`, { VT1: [[1, "on\n"], [2, "hi\n"], [3, "off\n"]] }],
  ["Rust, ESP32-S3: driver MPU6050 viết trên trait I2c", "Rust, ESP32-S3: an MPU6050 driver over the I2c trait", "MPU6050", 2, `use bo::prelude::*;
use bo::embedded_hal::i2c::I2c as I2cBus;

/// Works on any chip whose I2C driver implements the embedded-hal trait.
struct Mpu6050<I2C> {
    i2c: I2C,
}

impl<I2C: I2cBus> Mpu6050<I2C> {
    const ADDR: u8 = 0x68;

    fn new(mut i2c: I2C) -> Result<Self, I2C::Error> {
        i2c.write(Self::ADDR, &[0x6B, 0x00])?; // leave sleep mode
        Ok(Self { i2c })
    }

    fn accel(&mut self) -> Result<[i16; 3], I2C::Error> {
        let mut b = [0; 6];
        self.i2c.write_read(Self::ADDR, &[0x3B], &mut b)?;
        Ok([0, 2, 4].map(|i| i16::from_be_bytes([b[i], b[i + 1]])))
    }
}

fn main() -> Result<(), I2cError> {
    let i2c = I2c::new(GPIO8, GPIO9, 400_000);
    let mut sensor = Mpu6050::new(i2c)?;
    loop {
        let [_, y, z] = sensor.accel()?;
        println!("{:.1}", (y as f32).atan2(z as f32).to_degrees());
        delay_ms(100);
    }
}
`],
  ["Rust, ESP32-C3: đọc ADC MCP3004 qua SPI", "Rust, ESP32-C3: read an MCP3004 ADC over SPI", "MCP3004", 0.1, `use bo::prelude::*;

fn read(spi: &mut impl SpiBus, cs: &mut impl OutputPin, channel: u8) -> u16 {
    let mut frame = [1, (8 | channel) << 4, 0];
    cs.set_low().unwrap();
    spi.transfer_in_place(&mut frame).unwrap();
    cs.set_high().unwrap();
    u16::from(frame[1] & 3) << 8 | u16::from(frame[2])
}

fn main() {
    let mut cs = Output::new(GPIO7, Level::High);
    let mut spi = Spi::new(GPIO4, GPIO5, GPIO6, 500_000, 0);
    loop {
        let raw = read(&mut spi, &mut cs, 0);
        println!("{raw} {:.2} V", f32::from(raw) * 3.3 / 1024.0);
        delay_ms(20);
    }
}
`],
  ["Rust, ESP32-C3: giải câu NMEA của GPS", "Rust, ESP32-C3: parse GPS NMEA sentences", "NMEA", 5, `use bo::prelude::*;

#[derive(Debug)]
enum NmeaError {
    NoChecksum,
    BadChecksum,
    MissingField,
}

fn check(line: &str) -> Result<&str, NmeaError> {
    let (body, sum) = line.strip_prefix('$').and_then(|s| s.split_once('*')).ok_or(NmeaError::NoChecksum)?;
    let sum = u8::from_str_radix(sum.trim(), 16).map_err(|_| NmeaError::NoChecksum)?;
    if body.bytes().fold(0, |a, b| a ^ b) == sum { Ok(body) } else { Err(NmeaError::BadChecksum) }
}

fn degrees(field: &str) -> Option<f64> {
    let v: f64 = field.parse().ok()?;
    let d = (v / 100.0).floor();
    Some(d + (v - d * 100.0) / 60.0)
}

fn position(line: &str) -> Result<(f64, f64), NmeaError> {
    let mut f = check(line)?.split(',').skip(3);
    let lat = f.next().and_then(degrees).ok_or(NmeaError::MissingField)?;
    let lon = f.nth(1).and_then(degrees).ok_or(NmeaError::MissingField)?;
    Ok((lat, lon))
}

fn main() {
    let mut gps = Uart::new(1, 9600, GPIO20, -1);
    let mut line = String::new();
    loop {
        match gps.read_byte() {
            Some(b'\\n') => {
                match position(&line) {
                    Ok((lat, lon)) => println!("{lat:.5} {lon:.5}"),
                    Err(e) => println!("{e:?}"),
                }
                line.clear();
            }
            Some(b) => line.push(b as char),
            None => {}
        }
    }
}
`],
  ["Rust, Blue Pill: ngắt và biến nguyên tử đếm encoder", "Rust, Blue Pill: count an encoder with an interrupt and atomics", "encoder", 2, `use bo::prelude::*;
use std::sync::atomic::{AtomicI32, Ordering};

static COUNT: AtomicI32 = AtomicI32::new(0);

extern "C" fn on_edge() {
    let a = Input::new(PA1, Pull::None).is_high();
    let b = Input::new(PA2, Pull::None).is_high();
    COUNT.fetch_add(if a == b { -1 } else { 1 }, Ordering::Relaxed);
}

fn main() {
    let mut a = Input::new(PA1, Pull::None);
    a.listen(Event::AnyEdge, on_edge);
    let mut last = 0;
    loop {
        delay_ms(200);
        let now = COUNT.load(Ordering::Relaxed);
        println!("{now} {:.0} rpm", (now - last) as f32 / 40.0 / 0.2 * 60.0);
        last = now;
    }
}
`],
  ["Rust, ESP32-S3: dải LED WS2812 chạy màu", "Rust, ESP32-S3: a rainbow on a WS2812 strip", "WS2812", 2, `use bo::prelude::*;

fn wheel(p: u8) -> [u8; 3] {
    match p {
        0..85 => [255 - p * 3, p * 3, 0],
        85..170 => [0, 255 - (p - 85) * 3, (p - 85) * 3],
        _ => [(p - 170) * 3, 0, 255 - (p - 170) * 3],
    }
}

fn main() {
    let mut start = 0u8;
    loop {
        let leds: [[u8; 3]; 8] = std::array::from_fn(|i| wheel(start.wrapping_add(i as u8 * 32)));
        ws2812_write(GPIO48, &leds);
        start = start.wrapping_add(8);
        delay_ms(50);
    }
}
`],
]) machMau.push([T(vi, en), machMau.find(([t]) => t.includes(goc))[1], { nn: "rs", giay, ma, nhap }]);

// Mạch mẫu chạy tệp firmware thật (static/firmware/)
{
  const BP = "VDK U1 6,3 bo=bluepill\nW 6,21 3,21 3,22\nGND G1 3,22\nW 14,6 18,6\nR R1 18,6 22,6 R=150\nD D1 22,6 22,10 nn=2 is=1.5e-19 nhan=LED\nGND G2 22,10\nW 14,14 18,14\nSW B1 18,14 18,18 tu=0.3 den=0.6 nay=8m ky=1\nGND G3 18,18\nW 6,8 4,8\nNOI TX 4,8\nW 6,9 4,9\nNOI RX 4,9\nLK VT1 28,16 kieu=vt baud=115200\nNOI TX 28,16 t\nNOI RX 28,17 t";
  for (const [vi, en, ma, giay] of [
    ["Firmware thật, STM32: HAL của ST ở 72 MHz", "Real firmware, STM32: ST HAL at 72 MHz", "bp_hal", 2],
    ["Firmware thật, STM32: FreeRTOS có hàng đợi và mutex", "Real firmware, STM32: FreeRTOS with a queue and a mutex", "bp_freertos", 2],
    ["Firmware thật, STM32: Rust với Embassy", "Real firmware, STM32: Rust with Embassy", "bp_embassy", 2],
    ["Firmware thật, STM32: HardFault và watchdog", "Real firmware, STM32: HardFault and watchdog", "bp_loi", 2],
  ]) machMau.push([T(vi, en), BP, { nn: "fw", giay, ma }]);
}

// ESP32: ngủ sâu bằng C++, Wi-Fi và MQTT trong mạng ảo (mangAo ở chay_mach.js)
{
  // chân 4 của DevKitM-1 nối LED
  const MACH_C3 = "VDK U1 6,3 bo=c3\nW 6,10 4,10\nGND G1 4,10\nW 14,10 18,10\nR R1 18,10 22,10 R=150\nD D1 22,10 22,14 nn=2 is=1.5e-19 nhan=LED\nGND G2 22,14";
  machMau.push(
    [T("ESP32-C3: ngủ sâu bằng C++, biến trong RTC", "ESP32-C3: deep sleep in C++ with an RTC variable"), MACH_C3, { nn: "ino", giay: 5, ma: `RTC_DATA_ATTR int wakes = 0;                 // kept during deep sleep
int normal = 0;                              // lost: deep sleep powers RAM off

const int LED = 4;

void setup() {
  Serial.begin(115200);
  wakes++;
  normal++;
  bool timer = esp_sleep_get_wakeup_cause() == ESP_SLEEP_WAKEUP_TIMER;
  Serial.printf("wake %d, normal %d, %s\\n", wakes, normal, timer ? "timer" : "power on");

  pinMode(LED, OUTPUT);
  digitalWrite(LED, HIGH);
  delay(100);

  esp_sleep_enable_timer_wakeup(900 * 1000ULL);   // microseconds
  esp_deep_sleep_start();                         // never returns: the chip restarts at setup()
}

void loop() {}
` }],
    [T("ESP32-C3: gửi số đo qua Wi-Fi bằng HTTP", "ESP32-C3: send a reading over Wi-Fi with HTTP"), MACH_C3, { nn: "ino", giay: 5, ma: `#include <HTTPClient.h>
#include <WiFi.h>

const char *SSID_NAME = "FFA-Lab", *PASSWORD = "hocnhung123";   // the virtual network of this page

bool connectWifi(uint32_t limit) {
  WiFi.mode(WIFI_STA);
  WiFi.begin(SSID_NAME, PASSWORD);
  uint32_t start = millis();
  while (WiFi.status() != WL_CONNECTED) {
    if (millis() - start > limit) return false;   // never wait forever
    delay(100);
  }
  return true;
}

void setup() {
  Serial.begin(115200);
  if (!connectWifi(5000)) {
    Serial.println("no Wi-Fi");
    return;
  }
  Serial.println(WiFi.localIP());

  HTTPClient http;
  http.begin("http://api.ffa.test/readings");
  http.addHeader("Content-Type", "application/json");
  int code = http.POST("{\\"temperature\\": 27.5}");
  Serial.printf("POST %d %s\\n", code, http.getString().c_str());
  http.end();

  http.begin("http://api.ffa.test/readings");
  code = http.GET();
  Serial.printf("GET %d %s\\n", code, http.getString().c_str());
  http.end();
}

void loop() { delay(1000); }
` }],
    [T("ESP32-C3: điều khiển LED qua MQTT", "ESP32-C3: control an LED over MQTT"), MACH_C3, { nn: "ino", giay: 5, ma: `#include <PubSubClient.h>
#include <WiFi.h>

const int LED = 4;
WiFiClient net;
PubSubClient mqtt(net);

void onMessage(char *topic, byte *data, unsigned int length) {
  bool on = length == 2 && memcmp(data, "on", 2) == 0;     // data has no ending zero
  digitalWrite(LED, on);
  mqtt.publish("ffa/led/state", on ? "on" : "off", true);
  Serial.printf("%s = %.*s\\n", topic, (int)length, (char *)data);
}

void setup() {
  Serial.begin(115200);
  pinMode(LED, OUTPUT);
  WiFi.begin("FFA-Lab", "hocnhung123");
  mqtt.setServer("mqtt.ffa.test", 1883);
  mqtt.setCallback(onMessage);
}

void loop() {
  static uint32_t next = 0;
  if (WiFi.status() == WL_CONNECTED && !mqtt.connected() && millis() >= next) {
    next = millis() + 2000;                                // wait between attempts
    if (mqtt.connect("lamp-1")) mqtt.subscribe("ffa/led/set");
    else Serial.printf("MQTT error %d\\n", mqtt.state());
  }
  mqtt.loop();
  delay(10);
}
` }],
    [T("ESP32-C3: MicroPython với Wi-Fi, HTTP và MQTT", "ESP32-C3: MicroPython with Wi-Fi, HTTP and MQTT"), MACH_C3, { nn: "py", giay: 5, ma: `from time import sleep_ms, ticks_diff, ticks_ms

import network
import requests
from machine import Pin
from umqtt.simple import MQTTClient

led = Pin(4, Pin.OUT)
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect("FFA-Lab", "hocnhung123")

start = ticks_ms()
while not wlan.isconnected():
    if ticks_diff(ticks_ms(), start) > 5000:
        raise SystemExit("no Wi-Fi")
    sleep_ms(100)
print(wlan.ifconfig()[0])

reply = requests.get("http://api.ffa.test/weather")
print(reply.status_code, reply.json()["temperature"])
reply.close()


def on_message(topic, data):
    led.value(data == b"on")
    print(topic, data)


mqtt = MQTTClient("lamp-2", "mqtt.ffa.test")
mqtt.set_callback(on_message)
mqtt.connect()
mqtt.subscribe(b"ffa/led/set")
while True:
    mqtt.check_msg()
    sleep_ms(20)
` }],
  );
}
