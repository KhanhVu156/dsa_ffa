// Khung dựng mạch: người học đặt linh kiện và nối dây trên lưới. Bản gốc của mạch là chữ (cùng cú pháp với mach.js), hình và kết quả đều dựng từ chữ đó.
const dungMach = (() => {
  const RONG = 44, CAO = 24, U = 20, TOI_DA = 120, KHOA = "nhap-dung-mach";
  const so = (ten, dv, them = {}) => ({ ten, dv, min: 0, ...them });
  const F = so(T("Tần số", "Frequency"), "Hz"), BAT = { min: -Infinity }, KHONG = { min: -1e-12 };
  const PHAN = { max: 100 }, KY = so(T("Đi rồi về trong (0: đứng yên)", "There and back in (0: fixed)"), "s", KHONG), BAUD = { ten: "Baud", dv: "", chon: ["1200", "4800", "9600", "19200", "38400", "57600", "115200"].map((v) => [v, v]) };
  const dcI2c = (...ds) => ({ ten: T("Địa chỉ I2C", "I2C address"), dv: "", chon: ds.map((v) => ["x" + v, "0x" + v.toUpperCase()]) });
  // Linh kiện số của linh_kien.js: [chữ đầu của tên, giá trị lúc mới đặt, các ô sửa được]
  const SO_ = {
    osc: ["OSC"], vt: ["VT", { baud: "9600" }, { baud: BAUD }],
    lcd: ["U", { dc: "x27" }, { dc: dcI2c("27", "26", "25", "3f", "3e") }], oled: ["U", { dc: "x3c" }, { dc: dcI2c("3c", "3d") }], led7: ["U"], ws: ["U"],
    servo: ["M"], dc: ["M", { R: "4", k: "10m" }, { R: so(T("Điện trở cuộn dây", "Winding resistance"), "Ω"), k: so(T("Hằng số sức điện động", "Back-EMF constant"), "V·s/rad") }],
    mpu: ["U", { a1: "-30", a2: "30", ky: "4" }, { a1: so(T("Nghiêng từ", "Tilt from"), "°", { min: -91, max: 91 }), a2: so(T("tới", "to"), "°", { min: -91, max: 91 }), ky: KY }],
    sr04: ["U", { a1: "10", a2: "60", ky: "4" }, { a1: so(T("Vật cách từ", "Object from"), "cm", { min: 1, max: 1000 }), a2: so(T("tới", "to"), "cm", { min: 1, max: 1000 }), ky: KY }],
    dht: ["U", { a1: "27.5", a2: "64" }, { a1: so(T("Nhiệt độ", "Temperature"), "°C", { min: -41, max: 81 }), a2: so(T("Độ ẩm", "Humidity"), "%", { min: -1e-9, max: 100.1 }) }],
    enc: ["U", { vg: "1", n: "20" }, { vg: so(T("Tốc độ quay", "Speed"), T("vòng/s", "rev/s"), { min: -200, max: 200 }), n: so(T("Xung mỗi vòng", "Pulses per turn"), "", { max: 5000 }) }],
    gps: ["U", { baud: "9600" }, { baud: BAUD }], eeprom: ["U"], dac: ["U", { dc: "x60" }, { dc: dcI2c("60", "61") }], adc: ["U"], hc595: ["U"],
    and: ["U"], or: ["U"], nand: ["U"], nor: ["U"], xor: ["U"], not: ["U"], dff: ["U"], dem: ["U"],
    lut: ["U", { lut: "x8000", ff: "0" }, { lut: { ten: T("Bảng tra (hex 16 bit)", "Truth table (16-bit hex)"), dv: "", hex: 1 }, ff: { ten: "Flip-flop", dv: "", chon: [["0", T("Không, ra thẳng", "No, combinational")], ["1", T("Có, chốt theo CLK", "Yes, clocked")]] } }],
  };
  // loai: dòng lệnh của mach.js; hai: có hai chân kéo được; d: giá trị lúc mới đặt; o: các ô sửa được. min: phải lớn hơn (không kể hai đầu với duty)
  const MAY = {
    R: { loai: "R", ten: T("Điện trở", "Resistor"), hai: 1, d: { R: "1k" }, o: { R: so(T("Điện trở", "Resistance"), "Ω") } },
    C: { loai: "C", ten: T("Tụ điện", "Capacitor"), hai: 1, d: { C: "1u" }, o: { C: so(T("Điện dung", "Capacitance"), "F") } },
    L: { loai: "L", ten: T("Cuộn cảm", "Inductor"), hai: 1, d: { L: "10m" }, o: { L: so(T("Điện cảm", "Inductance"), "H") } },
    V: { loai: "V", ten: T("Nguồn DC", "DC source"), hai: 1, d: { dc: "9" }, o: { dc: so(T("Điện áp", "Voltage"), "V", BAT) } },
    VS: { loai: "V", ten: T("Nguồn sin", "Sine source"), hai: 1, d: { sin: "5", f: "1k", dc: "0" }, o: { sin: so(T("Biên độ", "Amplitude"), "V"), f: F, dc: so(T("Điện áp nền", "Offset"), "V", BAT), pha: so(T("Pha", "Phase"), "rad", { ...BAT, tuy: 1 }) } },
    VAM: { loai: "V", ten: T("Nguồn AM/FM", "AM/FM source"), hai: 1, d: { sin: "1", f: "10k", dc: "0", am: "0.5", df: "0", fm: "500" }, o: { sin: so(T("Biên độ sóng mang", "Carrier amplitude"), "V"), f: so(T("Tần số sóng mang", "Carrier frequency"), "Hz"), am: so(T("Độ sâu AM (0–1)", "AM depth (0–1)"), "", { min: -1e-9, max: 1.001 }), df: so(T("Độ lệch FM", "FM deviation"), "Hz", KHONG), fm: so(T("Tần số tin", "Message frequency"), "Hz"), dc: so(T("Điện áp nền", "Offset"), "V", BAT) } },
    VX: { loai: "V", ten: T("Nguồn xung", "Square source"), hai: 1, d: { vuong: true, cao: "5", thap: "0", f: "1k", duty: "0.5" }, o: { cao: so(T("Mức cao", "High level"), "V", BAT), thap: so(T("Mức thấp", "Low level"), "V", BAT), f: F, duty: so(T("Phần thời gian ở mức cao", "Duty cycle"), "", { max: 1 }) } },
    I: { loai: "I", ten: T("Nguồn dòng", "Current source"), hai: 1, d: { dc: "1m" }, o: { dc: so(T("Dòng điện", "Current"), "A", BAT) } },
    SW: { loai: "SW", tien: "S", ten: T("Công tắc", "Switch"), hai: 1, d: { dong: true }, o: {} },
    BTN: { loai: "SW", tien: "B", ten: T("Nút nhấn", "Push button"), hai: 1, d: { tu: "0.5", den: "1", nay: "0", ky: "0" }, o: { tu: so(T("Bấm lúc", "Press at"), "s", KHONG), den: so(T("Nhả lúc", "Release at"), "s"), nay: so(T("Dội phím trong", "Bounce for"), "s", KHONG), ky: so(T("Lặp lại mỗi (0: một lần)", "Repeat every (0: once)"), "s", KHONG) } },
    CB: { loai: "CB", tien: "RV", ten: T("Cảm biến (điện trở)", "Resistive sensor"), hai: 1, d: { R: "10k", R2: "10k", ky: "0" }, o: { R: so(T("Điện trở lúc đầu", "Starting resistance"), "Ω"), R2: so(T("Đổi dần tới", "Drifts to"), "Ω"), ky: so(T("Đi rồi về trong (0: đứng yên)", "There and back in (0: fixed)"), "s", KHONG) } },
    BT: { loai: "BT", tien: "RV", ten: T("Biến trở", "Potentiometer"), d: { R: "10k", vtri: "50" }, o: { R: so(T("Điện trở toàn phần", "Total resistance"), "Ω"), vtri: so(T("Vị trí con chạy", "Wiper position"), "%", { min: -1e-9, max: 100.001 }) } },
    MX: { loai: "MX", tien: "X", ten: T("Bộ trộn (nhân)", "Mixer (multiplier)"), d: { kh: "1" }, o: { kh: so(T("Hệ số nhân", "Gain"), "1/V") } },
    RL: { loai: "RL", tien: "K", ten: T("Rơ-le", "Relay"), d: { R: "70", L: "50m", dc: "5" }, o: { dc: so(T("Điện áp cuộn dây", "Coil voltage"), "V"), R: so(T("Điện trở cuộn dây", "Coil resistance"), "Ω"), L: so(T("Điện cảm cuộn dây", "Coil inductance"), "H") } },
    D: { loai: "D", ten: T("Diode", "Diode"), hai: 1, d: {}, o: {} },
    LED: { loai: "D", ten: "LED", hai: 1, d: { nn: "2", is: "1.5e-19", nhan: "LED" }, o: {} },
    Q: { loai: "Q", ten: "NPN", d: { bf: "100" }, o: { bf: so("β", "") } },
    QP: { loai: "QP", tien: "Q", ten: "PNP", d: { bf: "100" }, o: { bf: so("β", "") } },
    N: { loai: "N", tien: "M", ten: "NMOS", d: { vt: "2", k: "50m" }, o: { vt: so(T("Điện áp ngưỡng", "Threshold voltage"), "V"), k: so("k", "A/V²") } },
    P: { loai: "P", tien: "M", ten: "PMOS", d: { vt: "2", k: "50m" }, o: { vt: so(T("Điện áp ngưỡng (độ lớn)", "Threshold voltage (magnitude)"), "V"), k: so("k", "A/V²") } },
    OA: { loai: "OA", tien: "U", ten: "Op-amp", d: { vs: "12" }, o: { vs: so(T("Ngõ ra tới tối đa ±", "Output limit ±"), "V") } },
    GND: { loai: "GND", ten: T("Đất (0 V)", "Ground (0 V)"), d: {}, o: {} },
    NUT: { loai: "NUT", tien: "N", ten: T("Điểm đo", "Probe"), d: {}, o: {} },
    NOI: { loai: "NOI", tien: "NET", ten: T("Nhãn nối", "Net label"), d: {}, o: {} },
    ...Object.fromEntries(Object.entries(SO_).map(([k, [tien, d, o]]) => [k, { loai: "LK", tien, ten: { ...machVe.TEN_LK(), vt: T("Đầu cuối ảo", "Virtual terminal"), lcd: "LCD 16×2", oled: "OLED", eeprom: "EEPROM 24C02", dac: "DAC MCP4725", adc: "ADC MCP3004", mpu: "MPU6050", lut: T("LUT4 (FPGA)", "LUT4 (FPGA)") }[k] ?? k.toUpperCase(), d: { kieu: k, ...d }, o: o ?? {} }])),
    ...Object.fromEntries(Object.entries(boMach.BO).map(([k, b]) => [k, { loai: "VDK", tien: "U", ten: b.ten.replace(/-DevKit.*/, ""), d: { bo: k }, o: {} }])),
  };
  // Thanh linh kiện chia nhóm
  const NHOM = [[T("Cơ bản", "Basic"), ["R", "C", "L", "BT", "D", "LED", "SW", "BTN", "RL", "GND", "NUT", "NOI"]], [T("Nguồn, bán dẫn", "Sources, transistors"), ["V", "VS", "VX", "VAM", "I", "Q", "QP", "N", "P", "OA", "MX", "GND", "NOI"]],
    [T("Bo và máy đo", "Boards, instruments"), [...Object.keys(boMach.BO), "osc", "vt", "NUT", "GND", "NOI"]], [T("Hiển thị, động cơ", "Displays, motors"), ["lcd", "oled", "led7", "ws", "servo", "dc", "GND", "NOI"]],
    [T("Cảm biến", "Sensors"), ["CB", "sr04", "dht", "mpu", "enc", "gps", "GND", "NOI"]], [T("Logic, FPGA, bộ nhớ", "Logic, FPGA, memory"), ["and", "or", "nand", "nor", "xor", "not", "dff", "dem", "lut", "hc595", "eeprom", "dac", "adc", "GND", "NOI"]]];
  // Các chế độ đặt được cho một chân ở khung dựng mạch
  const CHE = [["", T("Chưa dùng", "Unused")], ["1", T("Ra mức 1", "Output high")], ["0", T("Ra mức 0", "Output low")], ["pwm", "PWM"], ["vao", T("Vào, thả nổi", "Input, floating")], ["len", T("Vào, kéo lên", "Input, pull-up")], ["xuong", T("Vào, kéo xuống", "Input, pull-down")], ["adc", T("Đo điện áp (ADC)", "Analog in (ADC)")]];
  const SUA_DUOC = new Set(["R", "C", "L", "dc", "sin", "f", "cao", "thap", "duty", "nn", "is", "vt", "k", "la", "bf", "va", "vs", "ic", "pha", "tu", "den", "nay", "ky", "R2", "am", "df", "fm", "kh", "vtri", "a1", "a2", "vg", "n", "baud", "ff"]), CO = new Set(["vuong", "dong", "trai", "dao", "t"]);
  const VI_DU = [
    [T("Mạch chia áp", "Voltage divider"), "V V1 6,4 6,12 dc=12\nR R1 16,4 16,8 R=2k\nR R2 16,8 16,12 R=1k\nW 6,4 16,4\nW 6,12 16,12\nGND G1 6,12\nNUT ra 16,8"],
    [T("Tụ nạp và xả (RC)", "Charging a capacitor (RC)"), "V V1 6,4 6,12 vuong cao=5 thap=0 f=100 duty=0.5\nR R1 10,4 14,4 R=1k\nC C1 20,4 20,12 C=1u\nW 6,4 10,4\nW 14,4 20,4\nW 6,12 20,12\nGND G1 6,12\nNUT vao 6,4\nNUT ra 20,4"],
    [T("Chỉnh lưu có tụ lọc", "Rectifier with smoothing"), "V V1 6,4 6,12 sin=10 f=50 dc=0\nD D1 10,4 14,4\nC C1 18,4 18,12 C=100u\nR R1 24,4 24,12 R=1k\nW 6,4 10,4\nW 14,4 24,4\nW 6,12 24,12\nGND G1 6,12\nNUT vao 6,4\nNUT ra 24,4"],
    [T("Transistor bật tắt LED", "Transistor switching an LED"), "V V1 4,4 4,16 dc=9\nSW S1 8,6 8,10 dong\nR R2 8,14 12,14 R=10k\nQ Q1 14,14 bf=100\nR R1 16,4 16,8 R=330\nD D1 16,8 16,12 nn=2 is=1.5e-19 nhan=LED\nW 4,4 16,4\nW 8,4 8,6\nW 8,10 8,14\nW 12,14 14,14\nW 4,16 16,16\nGND G1 4,16"],
    [T("Op-amp khuếch đại đảo", "Inverting op amp"), "V V1 4,10 4,16 sin=0.5 f=1k dc=0\nR R1 8,10 12,10 R=1k\nOA U1 16,11 vs=12\nR R2 14,6 20,6 R=10k\nW 4,10 8,10\nW 12,10 16,10\nW 14,10 14,6\nW 20,6 20,11\nW 16,12 16,16\nW 4,16 16,16\nGND G1 4,16\nNUT vao 4,10\nNUT ra 20,11"],
    [T("Mạch RLC dao động tắt dần", "Damped RLC oscillation"), "V V1 6,4 6,12 vuong cao=5 thap=0 f=100 duty=0.5\nR R1 10,4 14,4 R=20\nL L1 16,4 20,4 L=10m\nC C1 24,4 24,12 C=1u\nW 6,4 10,4\nW 14,4 16,4\nW 20,4 24,4\nW 6,12 24,12\nGND G1 6,12\nNUT ra 24,4"],
    [T("Arduino Uno: nháy LED", "Arduino Uno: blink an LED"), "VDK U1 6,3 bo=uno D8=1\nR R1 18,8 22,8 R=220\nD D1 22,8 22,12 nn=2 is=1.5e-19 nhan=LED\nW 14,8 18,8\nW 6,5 3,5 3,6\nGND G1 3,6\nGND G2 22,12", { nn: "ino", giay: 5, ma: `const int LED = 8;

void setup() {
    pinMode(LED, OUTPUT);
    pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
    digitalWrite(LED, HIGH);
    digitalWrite(LED_BUILTIN, LOW);
    delay(500);
    digitalWrite(LED, LOW);
    digitalWrite(LED_BUILTIN, HIGH);
    delay(500);
}
` }],
    [T("Arduino Uno: nút nhấn bị dội", "Arduino Uno: a bouncing button"), "VDK U1 6,3 bo=uno D8=0 D2=len\nR R1 18,8 22,8 R=220\nD D1 22,8 22,12 nn=2 is=1.5e-19 nhan=LED\nSW B1 18,14 18,18 tu=0.3 den=0.6 nay=8m ky=1\nW 14,8 18,8\nW 14,14 18,14\nW 6,5 3,5 3,6\nGND G1 3,6\nGND G2 22,12\nGND G3 18,18", { nn: "ino", giay: 5, ma: T(`// Mỗi lần bấm thì LED đổi trạng thái. Đặt CHO = 0 để thấy nút dội làm đếm sai.
const int NUT = 2, LED = 8;
const unsigned long CHO = 20;
int mucCu = HIGH, oDinh = HIGH, dem = 0;
unsigned long luc = 0;

void setup() {
    Serial.begin(115200);
    pinMode(NUT, INPUT_PULLUP);
    pinMode(LED, OUTPUT);
}

void loop() {
    int muc = digitalRead(NUT);
    if (muc != mucCu) {
        mucCu = muc;
        luc = millis();
    }
    if (millis() - luc >= CHO && muc != oDinh) {
        oDinh = muc;
        if (oDinh == LOW) {
            dem++;
            digitalWrite(LED, dem % 2);
            Serial.print("Lan bam: ");
            Serial.println(dem);
        }
    }
}
`, `// Each press toggles the LED. Set WAIT = 0 to see the bounce break the count.
const int BUTTON = 2, LED = 8;
const unsigned long WAIT = 20;
int last = HIGH, stable = HIGH, count = 0;
unsigned long since = 0;

void setup() {
    Serial.begin(115200);
    pinMode(BUTTON, INPUT_PULLUP);
    pinMode(LED, OUTPUT);
}

void loop() {
    int level = digitalRead(BUTTON);
    if (level != last) {
        last = level;
        since = millis();
    }
    if (millis() - since >= WAIT && level != stable) {
        stable = level;
        if (stable == LOW) {
            count++;
            digitalWrite(LED, count % 2);
            Serial.print("Press: ");
            Serial.println(count);
        }
    }
}
`) }],
    [T("STM32 Blue Pill: cảm biến chỉnh độ sáng", "STM32 Blue Pill: a sensor sets the brightness"), "VDK U1 6,3 bo=bluepill PB0=pwm:50:1k PA0=adc\nR R1 16,6 20,6 R=100\nD D1 20,6 20,10 nn=2 is=1.5e-19 nhan=LED\nCB RV1 26,10 26,14 R=30k R2=1k ky=4\nR R2 26,14 26,18 R=10k\nW 14,6 16,6\nW 14,14 26,14\nW 6,22 4,22 4,1 26,1 26,10\nW 6,21 2,21 2,22\nGND G1 2,22\nGND G2 20,10\nGND G3 26,18", { nn: "ino", giay: 5, ma: `void setup() {
    Serial.begin(115200);
    analogReadResolution(12);
    pinMode(PB0, OUTPUT);
}

void loop() {
    int x = analogRead(PA0);
    analogWrite(PB0, map(x, 0, 4095, 0, 255));
    Serial.print("PA0 = ");
    Serial.println(x);
    delay(100);
}
` }],
    [T("ESP32-S3: đọc cảm biến, vượt ngưỡng thì báo", "ESP32-S3: read a sensor and raise an alarm"), "VDK U1 6,3 bo=s3 IO48=1 IO1=adc\nR R1 16,17 20,17 R=150\nD D1 20,17 20,21 nn=2 is=1.5e-19 nhan=LED\nCB RV1 26,1 26,5 R=30k R2=8k ky=4\nR R2 26,5 26,9 R=10k\nW 14,17 16,17\nW 14,5 26,5\nW 6,3 4,3 4,1 26,1\nW 6,22 3,22 3,23\nGND G1 3,23\nGND G2 20,21\nGND G3 26,9", { nn: "py", giay: 5, ma: `from machine import ADC, Pin
from time import sleep_ms

sensor = ADC(Pin(1), atten=ADC.ATTN_11DB)
led = Pin(48, Pin.OUT)

while True:
    mv = sensor.read_uv() // 1000
    led.value(mv > 1200)
    print(mv, "mV")
    sleep_ms(100)
` }],
    [T("ESP32-C3: rơ-le qua transistor", "ESP32-C3: a relay through a transistor"), "VDK U1 6,3 bo=c3 IO4=1\nR R1 16,10 20,10 R=1k\nQ Q1 22,10 bf=100\nRL K1 24,4 R=70 L=50m dc=5\nD D1 20,8 20,4\nV V1 36,4 36,12 dc=12\nR R2 28,8 28,12 R=100\nW 14,10 16,10\nW 20,10 22,10\nW 24,8 20,8\nW 20,4 24,4\nW 6,9 4,9 4,1 24,1 24,4\nW 28,4 36,4\nW 28,12 36,12\nW 6,10 3,10 3,11\nGND G1 3,11\nGND G2 24,12\nGND G3 28,12", { nn: "py", giay: 2, ma: `from machine import Pin
from time import sleep

relay = Pin(4, Pin.OUT)

while True:
    relay.on()
    sleep(0.5)
    relay.off()
    sleep(0.5)
` }],
    [T("ESP32-C5: ngắt từ nút nhấn", "ESP32-C5: interrupt from a button"), "VDK U1 6,3 bo=c5 IO24=1 IO5=len\nR R1 18,5 22,5 R=150\nD D1 22,5 22,9 nn=2 is=1.5e-19 nhan=LED\nSW B1 18,9 18,13 tu=0.4 den=0.7 nay=0 ky=1\nW 14,5 18,5\nW 14,9 18,9\nW 6,16 3,16 3,17\nGND G1 3,17\nGND G2 22,9\nGND G3 18,13", { nn: "py", giay: 5, ma: `from machine import Pin, Timer

led = Pin(24, Pin.OUT, value=0)
button = Pin(5, Pin.IN, Pin.PULL_UP)
count = 0

def pressed(pin):
    global count
    count += 1
    led.toggle()
    print("press", count)

button.irq(handler=pressed, trigger=Pin.IRQ_FALLING)
Timer(0).init(period=1000, mode=Timer.PERIODIC, callback=lambda t: print("1 s"))
` }],
    ...(globalThis.machMau ?? []),
  ];

  const chu = (p) => [p.loai, p.loai === "W" ? "" : p.ten, ...p.diem.map((q) => q.join()), ...Object.entries(p.d).map(([k, v]) => (v === true ? k : `${k}=${v}`))].filter(Boolean).join(" ");
  const kieu = (p) => (p.loai === "VDK" ? p.d.bo : p.loai === "LK" ? p.d.kieu : p.loai === "V" && p.d.am !== undefined ? "VAM" : p.loai === "SW" && p.d.den ? "BTN" : p.loai === "V" ? (p.d.sin ? "VS" : p.d.vuong ? "VX" : "V") : p.loai === "D" && p.d.nhan ? "LED" : p.loai);
  const soCua = (s) => { const m = /^([-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?)([fpnumkMG]?)$/.exec(s); return m ? +m[1] * ({ f: 1e-15, p: 1e-12, n: 1e-9, u: 1e-6, m: 1e-3, k: 1e3, M: 1e6, G: 1e9 }[m[2]] ?? 1) : NaN; };
  // Chữ người dùng gõ hoặc nhận qua liên kết -> danh sách linh kiện; ném lỗi có số dòng nếu có gì lạ
  function doc(vb) {
    const ds = [], ten = new Set();
    vb.split("\n").forEach((dong, i) => {
      const [loai, ...tu] = dong.trim().split(/\s+/);
      if (!loai) return;
      const loi = (s) => { throw new Error(T("Dòng ", "Line ") + `${i + 1}: ${s}`); };
      if (ds.length >= TOI_DA) loi(T(`tối đa ${TOI_DA} dòng`, `at most ${TOI_DA} lines`));
      const p = { loai, ten: "", diem: [], d: {} };
      for (const w of tu) {
        const m = /^(\d+),(\d+)$/.exec(w), [k, v] = w.split("=");
        if (m) { if (+m[1] > RONG || +m[2] > CAO) loi(T("toạ độ nằm ngoài lưới", "point outside the grid")); p.diem.push([+m[1], +m[2]]); }
        else if (loai === "VDK" && v !== undefined && (k === "bo" ? Object.hasOwn(boMach.BO, v) : Object.hasOwn(boMach.BO, p.d.bo ?? "") && boMach.hopChan(boMach.BO[p.d.bo], k, v))) p.d[k] = v;
        else if (loai === "LK" && k === "kieu" && Object.hasOwn(SO_, v ?? "")) p.d.kieu = v;
        else if (loai === "LK" && (k === "dc" || k === "lut") && /^x[0-9a-f]{1,4}$/.test(v)) p.d[k] = v;
        else if (v !== undefined && loai !== "VDK" && SUA_DUOC.has(k) && Number.isFinite(soCua(v))) p.d[k] = v;
        else if (v !== undefined && k === "nhan" && /^\w{1,12}$/.test(v)) p.d.nhan = v;
        else if (v === undefined && CO.has(w)) p.d[w] = true;
        else if (v === undefined && !p.ten && !p.diem.length && /^[A-Za-z]\w{0,9}$/.test(w)) p.ten = w;
        else loi(T(`không hiểu “${w}”`, `cannot read “${w}”`));
      }
      if (loai === "W") { if (p.diem.length < 2 || p.ten) loi(T("dây cần ít nhất hai điểm", "a wire needs at least two points")); ds.push(p); return; }
      const c = MAY[loai === "VDK" ? p.d.bo : loai === "LK" ? p.d.kieu : loai];
      if (p.d.kieu === "osc" && ds.some((q) => q.d.kieu === "osc")) loi(T("mỗi mạch chỉ đặt được một máy hiện sóng", "only one oscilloscope per circuit"));
      if (loai === "VDK" && ds.some((q) => q.loai === "VDK")) loi(T("mỗi mạch chỉ đặt được một bo", "only one board per circuit"));
      if (!c || c.loai !== loai) loi(T(`không có linh kiện “${loai}”`, `no component “${loai}”`));
      if (p.diem.length !== (c.hai ? 2 : 1) || c.hai && String(p.diem[0]) === String(p.diem[1])) loi(T(`linh kiện này cần ${c.hai ? "hai điểm khác nhau" : "một điểm"}`, `this component needs ${c.hai ? "two different points" : "one point"}`));
      if (!p.ten || ten.has(p.ten) && loai !== "NOI") loi(T("thiếu tên hoặc tên bị trùng", "missing or repeated name"));
      ten.add(p.ten);
      if (loai === "SW" && p.d.den) for (const k of ["tu", "nay", "ky"]) p.d[k] ??= "0";
      for (const [k, o] of Object.entries(MAY[kieu(p)].o)) { if (!(k in p.d) && k !== "duty" && !o.tuy && !(k === "dc" && p.d.sin)) loi(T("thiếu ", "missing ") + k + "="); if (k in p.d && !hop(o, p.d[k])) loi(k + T(" ngoài khoảng cho phép", " out of range")); }
      ds.push(p);
    });
    return ds;
  }
  const hop = (o, v) => { if (o.hex) return /^x[0-9a-f]{1,4}$/.test(v); if (o.chon) return o.chon.some(([g]) => g === v); const x = soCua(v); return Number.isFinite(x) && x > o.min && x < (o.max ?? Infinity) && Math.abs(x) < 1e12; };
  const chan = (p) => (p.loai === "W" ? [p.diem[0], p.diem.at(-1)] : mach.doc(chu(p)).pt[0].diem);
  const duong = (a, b) => (a[0] === b[0] || a[1] === b[1] ? [a, b] : [a, [b[0], a[1]], b]);
  const trong = ([x, y]) => x >= 0 && y >= 0 && x <= RONG && y <= CAO;

  // maChay.mau = {mach, nn, giay, ma}: mở đúng mạch và mã này (nhúng trong bài học), không đọc và không ghi bản nháp của người học
  function dung(goc, maChay) {
    const mauBai = maChay.mau;
    let ds = [], cu = [], moi = [], chon = -1, congCu = "chon", doc_ = false, keo = null, dau = null, may = null, veLai = () => {};
    const $ = (s) => goc.querySelector(s), nut = (chuHien, ham, lop = "btn-control min-h-9 px-4 py-1.5") => { const b = Object.assign(document.createElement("button"), { type: "button", className: lop, textContent: chuHien }); b.addEventListener("click", ham); return b; };
    goc.innerHTML = `<div class="dm-thanh" role="toolbar" aria-label="${T("Linh kiện", "Components")}"></div><div class="dm-khung"></div>`;
    const thanh = $(".dm-thanh"), khung = $(".dm-khung"), oNhom = Object.assign(document.createElement("div"), { className: "mach-o dm-nhom" });
    thanh.before(oNhom);
    oNhom.setAttribute("role", "group"); oNhom.setAttribute("aria-label", T("Nhóm linh kiện", "Component groups"));
    // ---------- Thanh linh kiện ----------
    const hinhNut = (k) => {
      if (k === "chon") return '<path d="M14,8 L14,30 L20,24 L24,33 L28,31 L24,22 L32,22 Z" fill="currentColor"/>';
      if (k === "W") return machVe.net("M4,30 H20 V10 H40") + '<circle cx="4" cy="30" r="3" fill="currentColor"/><circle cx="40" cy="10" r="3" fill="currentColor"/>';
      if (MAY[k].loai === "VDK") return `${machVe.net("M10,6 H54 V34 H10 Z " + Array.from({ length: 6 }, (_, i) => `M${14.5 + i * 7},2 V6 M${14.5 + i * 7},34 V38`).join(" "))}<text x="32" y="25" text-anchor="middle" font-size="13" font-weight="700" fill="currentColor">${{ uno: "UNO", bluepill: "F103", s3: "S3", c3: "C3", c5: "C5" }[k]}</text>`;
      if (k === "NOI") return `${machVe.net("M8,20 H22")}<circle cx="8" cy="20" r="3" fill="currentColor"/><text x="26" y="25" font-size="14" font-weight="700" fill="currentColor">SDA</text>`;
      const c = MAY[k], tam = { loai: c.loai, ten: "", diem: c.hai ? [[0, 1], [4, 1]] : [[1, k === "GND" ? 1 : 2]], d: { ...c.d } }, p = mach.doc(chu({ ...tam, ten: "x" })).pt[0];
      return `<g>${machVe.ve1(p, 0).replace(/<text[^]*?<\/text>/g, "")}</g>`;
    };
    const khungNho = (k) => (k === "chon" ? "4 0 40 40" : k === "W" ? "-6 0 56 40" : MAY[k].hai ? "10 -2 60 44" : k === "OA" ? "10 -8 100 96" : k === "GND" ? "0 10 40 36" : k === "NOI" ? "0 0 60 40" : MAY[k].loai === "MX" ? "15 20 90 90" : MAY[k].loai === "BT" ? "-20 30 140 100" : MAY[k].loai === "LK" ? (([w, h]) => `20 ${20} ${w} ${h + 16}`)([linhKien.LK[k].rong * U, linhKien.LK[k].cao * U]) : MAY[k].loai === "RL" ? "0 -2 120 124" : MAY[k].loai === "VDK" ? "4 -2 56 44" : k === "NUT" ? "10 30 20 20" : "10 -8 66 96");
    for (const [k, ten] of [["chon", T("Chọn, di chuyển", "Select, move")], ["W", T("Dây nối", "Wire")], ...Object.entries(MAY).map(([k, c]) => [k, c.ten])]) {
      const b = nut("", () => datCongCu(k), "dm-lk");
      b.dataset.lk = k;
      b.innerHTML = `<svg viewBox="${khungNho(k)}" aria-hidden="true">${hinhNut(k)}</svg><span>${machVe.thoat(ten)}</span>`;
      thanh.append(b);
    }
    const moNhom = (n) => { [...oNhom.children].forEach((b, i) => b.setAttribute("aria-pressed", i === n)); const ds_ = ["chon", "W", ...NHOM[n][1]]; thanh.querySelectorAll("button").forEach((b) => { b.hidden = !ds_.includes(b.dataset.lk); b.style.order = ds_.indexOf(b.dataset.lk); }); };
    NHOM.forEach(([ten], n) => oNhom.append(nut(ten, () => { const tu = oNhom.querySelector("[aria-pressed=true]").getBoundingClientRect(); moNhom(n); truotO(oNhom.children[n], tu); }, "")));
    moNhom(0);
    function datCongCu(k) {
      congCu = k; dau = null;
      thanh.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.lk === k));
      goc.classList.toggle("dang-dat", k !== "chon");
      phu();
    }

    // ---------- Mạch và lịch sử ----------
    const vanBan = () => ds.map(chu).join("\n");
    const nhoLai = () => { cu.push(vanBan()); if (cu.length > 100) cu.shift(); moi = []; };
    function xong() {
      if (!mauBai) try { localStorage.setItem(KHOA, vanBan()); } catch {}
      if (document.activeElement !== oChu) oChu.value = vanBan();
      nutLui.disabled = !cu.length; nutToi.disabled = !moi.length;
      oChan.hidden = !bo();
      if (!bo()) oNhac.replaceChildren();
      const cacVt = ds.filter((p) => p.d.kieu === "vt").map((p) => [p.ten, p.d.baud]);
      for (const k of Object.keys(nhap)) if (k !== "usb" && !cacVt.some(([t]) => t === k)) delete nhap[k];
      may.tinhLai();
      bangSua();
      oMa.doiBo();
    }
    const thay = (vb) => { ds = doc(vb); chon = -1; };
    const lui = (tu, sang) => { if (!tu.length) return; sang.push(vanBan()); thay(tu.pop()); xong(); };
    const tenMoi = (k) => { const t = MAY[k].tien ?? MAY[k].loai[0]; let i = 1; while (ds.some((p) => p.ten === t + i)) i++; return t + i; };
    // Đổi một linh kiện rồi kéo các đầu dây đang gắn vào chân của nó theo
    function doiChan(p, ham) {
      const truoc = chan(p), sao = { diem: p.diem, d: { ...p.d } };
      ham();
      const sau = chan(p);
      if (!sau.every(trong)) { Object.assign(p, sao); return false; }
      if (p.loai !== "W") for (const w of ds) {
        if (w.loai !== "W") continue;
        const dauDay = [w.diem[0], w.diem.at(-1)], m = dauDay.map((q) => { const i = truoc.findIndex((c) => String(c) === String(q)); return i < 0 ? q : sau[i]; });
        if (m.some((q, i) => q !== dauDay[i])) w.diem = duong(...m);
      }
      ds = ds.filter((w) => w.loai !== "W" || String(w.diem[0]) !== String(w.diem.at(-1)));     // hai chân vừa trùng nhau thì bỏ sợi dây dài 0
      chon = ds.indexOf(p);
      return true;
    }
    function xoay() {
      const p = ds[chon];
      if (!p || p.loai === "W" || ["GND", "NUT", "VDK", "LK", "MX"].includes(p.loai)) return;
      nhoLai();
      const c = MAY[kieu(p)], [a, b] = p.diem;
      const ok = doiChan(p, () => {
        if (c.hai) p.diem = [a, [a[0] - (b[1] - a[1]), a[1] + (b[0] - a[0])]];
        else { const k = p.loai === "OA" ? "dao" : p.loai === "NOI" ? "t" : "trai"; if (p.d[k]) delete p.d[k]; else p.d[k] = true; }
      }) || c.hai && doiChan(p, () => { p.diem = [b, a]; });       // sát mép lưới thì đảo hai đầu
      if (!ok) cu.pop();
      xong();
    }
    function xoa() { if (!ds[chon]) return; nhoLai(); ds.splice(chon, 1); chon = -1; xong(); }

    // ---------- Cảnh cho machVe ----------
    const DAI = [[0, T("Tự động", "Auto")], [1e-5, "10 µs"], [1e-4, "100 µs"], [1e-3, "1 ms"], [1e-2, "10 ms"], [0.1, "100 ms"], [1, "1 s"], [10, "10 s"]];
    const tuDong = () => {
      if (mauDang.giay && mauDang.chu === vanBan()) return mauDang.giay;
      const lay = (l, k) => ds.filter((p) => p.loai === l).map((p) => soCua(p.d[k])), tong = (a) => a.reduce((x, y) => x + y, 0), f = ds.flatMap((p) => (p.loai === "VDK" ? Object.values(p.d).flatMap((v) => boMach.che(v)?.f ?? []) : p.d.f ? [soCua(p.d.f)] : []));
      const cacSo = ds.filter((p) => p.loai === "LK").map((p) => p.d.kieu);
      if (f.length) return (cacSo.some((k) => ["dem", "lut", "dff"].includes(k)) ? 32 : 4) / Math.min(...f);
      if (cacSo.some((k) => ["enc", "gps", "dc", "mpu", "sr04"].includes(k))) return 2;
      const cham = Math.max(0, ...ds.flatMap((p) => (p.d.den ? [Math.max(1.5 * soCua(p.d.den), 2 * soCua(p.d.ky))] : p.d.R2 ? [soCua(p.d.ky)] : [])));
      if (cham) return cham;
      const [R, C, L] = [lay("R", "R"), lay("C", "C"), [...lay("L", "L"), ...lay("RL", "L")]];
      if (!C.length && !L.length) return 1e-3;
      return Math.min(1e3, Math.max(1e-9, 5 * tong(R) * tong(C), L.length ? 5 * tong(L) / (Math.min(...R, 1e6)) : 0, 10 * Math.sqrt(tong(L) * tong(C))));
    };
    const hoChan = (ban) => {
      const dem = new Map(), ra = new Set();
      ban.pt.forEach((p) => p.loai !== "NUT" && p.loai !== "NOI" && p.nut.forEach((n) => dem.set(n, (dem.get(n) ?? 0) + 1)));
      ban.pt.forEach((p) => p.loai !== "NUT" && p.loai !== "GND" && p.loai !== "VDK" && p.loai !== "LK" && p.nut.forEach((n, i) => { if (n >= 0 && dem.get(n) < 2 && !(p.loai === "OA" && i === 2)) ra.add(p.ten); }));
      return [...ra];
    };
    const nhacNho = (ban) => {
      if (!ds.length) return T("Lưới đang trống. Chọn một linh kiện ở trên rồi bấm lên lưới, hoặc mở một mạch mẫu.", "The grid is empty. Pick a component above and click the grid, or open a sample circuit.");
      if (!ds.some((p) => p.loai === "GND")) return T("Mạch cần một ký hiệu đất: đó là chỗ có điện áp 0 V để đo các chỗ khác.", "The circuit needs a ground symbol: that is the 0 V point every other voltage is measured from.");
      const ho = hoChan(ban);
      return ho.length ? T("Còn chân chưa nối: ", "Pins left unconnected: ") + ho.join(", ") + "." : "";
    };
    // Kết quả của lần chạy mã gần nhất; mạch bị sửa thì bỏ
    let vet = null;
    const bo = () => ds.find((p) => p.loai === "VDK");
    const vetDung = () => (vet && vet.chu === vanBan() ? vet : null);
    const cheTai = (p, i, t) => { const v = vetDung(); if (!v) return p.d[p.bo.chan[i]] === undefined ? "" : String(p.d[p.bo.chan[i]]); let ra = ""; for (const [luc, k, c] of v.che) { if (luc > t) break; if (k === i) ra = c; } return ra; };
    const tenChe = (s) => { const [k] = s.split(":"); if (["uart", "i2c", "spi"].includes(k)) return k.toUpperCase(); return k === "pwm" ? `PWM ${mach.gon(boMach.che(s).duty * 100, "%")}, ${mach.gon(boMach.che(s).f, "Hz")}` : (CHE.find(([m]) => m === k) ?? CHE[0])[1]; };
    // Lời nhắc về bo sau mỗi lần tính: chân quá dòng, quá áp, đọc không chắc, chân khởi động bị kéo sai
    function nhacBo(kq, ban) {
      const p = kq.pt.find((q) => q.loai === "VDK");
      if (!p) return [];
      const noi = boMach.dungChan(ban, p), v = vetDung();
      let so = v?.theo;
      if (!so) { so = boMach.soTheo(p); let dau = kq.pt.length; for (const q of kq.pt) { if (q === p) break; dau += mach.dongPhu(q); } kq.x.forEach((x, j) => j && boMach.moi(p, so, (n) => (n < 0 ? 0 : x[n]), kq.i[j].slice(dau, dau + p.nut.length))); }
      const ra = boMach.loi(p, so, noi, T, mach.gon);
      if (p.bo.khoiDong) try {
        const m = mach.may(mach.doc(vanBan())), q = m.pt.find((u) => u.loai === "VDK");
        q.ch = boMach.lucBat(q.bo);
        const { x } = m.quaDo(1e-3, 4, { tuKhong: true }), V = (n) => m.V(x.at(-1), n);
        ra.push(...boMach.khoiDong(q, noi, q.nut.map((n) => V(n) - V(q.nut[q.bo.gnd])), T, mach.gon));
      } catch {}
      return ra.sort((a, b) => b[0] - a[0]);
    }
    const thoiGian = { ten: T("Thời gian", "Time"), dv: "s" };
    const CANH = {
      ten: T("Mạch bạn đang dựng", "The circuit you are building"),
      ts: [{ k: "dai", ten: T("Thời gian xem", "Time window"), v: 0, chon: DAI }, { k: "khong", ten: T("Lúc bắt đầu", "At the start"), v: 1, chon: [[1, T("Tụ và cuộn cảm chưa có năng lượng", "Capacitors and inductors empty")], [0, T("Mạch đã ổn định", "Circuit already settled")]] }],
      mach: vanBan, giay: 6,
      quaDo: (p) => [p.dai || tuDong(), 800, { tuKhong: !!p.khong }],
      sua: (o, ban) => { veLai = () => phuLen(o, ban); veLai(); },
      // có linh kiện số thì phải đi theo từng cạnh, không chia đều thời gian được
      ketQua: (m, p) => vetDung() ? m.boc(vetDung()) : ds.some((q) => q.loai === "LK") && m.vetChay(p.dai || tuDong(), { tuKhong: !!p.khong }),
      giayChay: () => vetDung() && Math.max(2, vet.giay),
      denBo: (p, j, kq) => ["0", "1", "pwm"].includes(cheTai(p, p.bo.chan.indexOf(p.bo.led[0]), kq.t[j]).split(":")[0]),
      bao: (kq) => {
        const giay = kq.giay ?? kq.t.at(-1);
        oSong.dat(kq.song?.find((s) => s.noi.some(Boolean)), giay);
        oVt.dat(ds.filter((q) => q.d.kieu === "vt").map((q) => [q.ten, q.d.baud]), kq.vt, nhap);
        const ban = mach.doc(vanBan()), ds_ = nhacBo(kq, ban);
        oNhac.replaceChildren(...ds_.map(([m, s]) => { const li = document.createElement("li"); li.className = m > 1 ? "nang" : ""; li.append(Object.assign(document.createElement("b"), { textContent: m > 1 ? T("Có thể hỏng chip. ", "May damage the chip. ") : T("Lưu ý. ", "Note. ") }), s); return li; }));
        return nhacNho(ban);
      },
      loi: (ban) => nhacNho(ban) || T("Không giải được mạch này. Kiểm tra xem nguồn áp có bị nối tắt bằng dây, hoặc hai nguồn áp có mắc song song không.", "This circuit has no solution. Check whether a voltage source is shorted by a wire, or two voltage sources are in parallel."),
      doThi: (kq, p, m, ban) => {
        const ra = [], diem = ban.pt.filter((q) => q.loai === "NUT").slice(0, 4), p1 = ds[chon], vdk = kq.pt.find((q) => q.loai === "VDK");
        if (vdk && !diem.length) {
          const noi = boMach.dungChan(ban, vdk), dung = vdk.bo.chan.flatMap((t, i) => (boMach.laIo(t) && noi[i] ? [[t, vdk.nut[i]]] : [])).slice(0, 4), V = (x, n) => (n < 0 ? 0 : x[n]);
          if (dung.length) ra.push({ ten: T("Điện áp tại các chân đã nối", "Voltage at the wired pins"), theoT: true, x: thoiGian, y: { dv: "V" }, duong: dung.map(([t, n], i) => ({ ten: t, x: kq.t, y: kq.x.map((x) => V(x, n) - V(x, vdk.nut[vdk.bo.gnd])), mau: i })) });
        }
        if (diem.length) ra.push({ ten: T("Điện áp tại các điểm đo", "Voltage at the probes"), theoT: true, x: thoiGian, y: { dv: "V" }, duong: diem.map((q, i) => ({ ten: q.ten === "ra" ? "Vout" : q.ten, x: kq.t, y: kq.v(q.ten), mau: i })) });
        if (p1 && MAY[kieu(p1)]?.hai) ra.push({ ten: T("Dòng qua ", "Current through ") + p1.ten, theoT: true, x: thoiGian, y: { dv: "A" }, duong: [{ ten: p1.ten, x: kq.t, y: kq.dong(p1.ten), mau: 1 }] });
        return ra;
      },
      buoc: (j, kq) => {
        gioPhat = kq.t[j]; oSong.toi(gioPhat); oVt.toi(gioPhat);
        const x = kq.x[j], V = (n) => (n < 0 ? 0 : x[n]);
        oDo.querySelector("tbody").replaceChildren(...kq.pt.flatMap((p, i) => {
          if (p.nut.length !== 2) { if (p.loai === "VDK") bangChan(p, kq.x[j], kq.i[j], kq.t[j], kq); return []; }
          const u = V(p.nut[0]) - V(p.nut[1]), a = kq.i[j][i], tr = document.createElement("tr");
          for (const s of [p.ten, mach.gon(Math.abs(u) < 1e-9 ? 0 : u, "V"), mach.gon(Math.abs(a) < 1e-11 ? 0 : a, "A"), mach.gon(Math.abs(u * a) < 1e-14 ? 0 : u * a, "W")]) { const td = document.createElement("td"); td.className = "font-mono"; td.textContent = s; tr.append(td); }
          return [tr];
        }));
        oDo.querySelector("caption").textContent = T("Số đo tại t = ", "Readings at t = ") + mach.gon(kq.t[j], "s");
      },
    };

    function bangChan(p, x, dong, t, kq) {
      const V = (n) => (n < 0 ? 0 : x[n]), g = V(p.nut[p.bo.gnd]), b = p.bo;
      let dau = kq.pt.length;
      for (const q of kq.pt) { if (q === p) break; dau += mach.dongPhu(q); }
      oChan.hidden = false;
      const noi = p.noi;
      oChan.querySelector("tbody").replaceChildren(...b.chan.flatMap((ten, i) => {
        const che = cheTai(p, i, t);
        if (!boMach.laIo(ten) || !noi[i] && !che) return [];
        const v = V(p.nut[i]) - g, a = dong[dau + i], c = che && boMach.che(che), tr = document.createElement("tr");
        const doc_ = !c || c.k === "ra" || c.k === "pwm" ? "" : c.k === "adc" ? `${boMach.maAdc(b, v, vetDung()?.theo.thang[i])} / ${2 ** b.adc[0] - 1}` : v >= b.vih ? "1" : v <= b.vil ? "0" : T("không chắc", "undefined");
        for (const s of [ten, tenChe(che), mach.gon(Math.abs(v) < 1e-9 ? 0 : v, "V"), mach.gon(Math.abs(a) < 1e-8 ? 0 : a, "A"), doc_]) tr.append(Object.assign(document.createElement("td"), { className: "font-mono", textContent: s }));
        return [tr];
      }));
    }

    // ---------- Lớp phủ: lưới, vùng bấm, khung chọn ----------
    const hop4 = (p) => {
      const c = chan(p), xs = c.map((q) => q[0]), ys = c.map((q) => q[1]);
      const [l, t, r, b] = { GND: [0.6, 0.2, 0.6, 0.9], NUT: [0.4, 1.1, 1.6, 0.3], Q: [0, 0, 0.8, 0], QP: [0, 0, 0.8, 0], N: [0, 0, 0.8, 0], P: [0, 0, 0.8, 0], OA: [0, 1, 0, 1], VDK: [0, 1, 0, 0.3], LK: [0, 1, 0, 0.3], MX: [0, 0.3, 0, 0.3], BT: [0.6, 0, 0.6, 0], NOI: p.d.t ? [2, 0.5, 0.3, 0.5] : [0.3, 0.5, 2, 0.5], RL: [0.6, 0, 0.6, 0.9] }[p.loai] ?? [0.7, 0.7, 0.7, 0.7];
      const [x0, y0, x1, y1] = [Math.min(...xs) - l, Math.min(...ys) - t, Math.max(...xs) + r, Math.max(...ys) + b];
      return [x0 * U, y0 * U, (x1 - x0) * U, (y1 - y0) * U];
    };
    let nenSvg = null, lop = null;
    function phuLen(o, ban) {
      nenSvg = o.querySelector("svg");
      nenSvg.setAttribute("viewBox", `-16 -24 ${RONG * U + 32} ${CAO * U + 44}`);
      nenSvg.setAttribute("style", "min-width:760px");
      nenSvg.setAttribute("tabindex", "0");
      nenSvg.setAttribute("role", "application");
      nenSvg.setAttribute("aria-label", T("Lưới dựng mạch. Dùng phím mũi tên để dời linh kiện đang chọn, R để xoay, Delete để xoá. Có thể sửa mạch bằng chữ ở mục bên dưới.", "Circuit grid. Arrow keys move the selected component, R rotates it, Delete removes it. You can also edit the circuit as text below."));
      nenSvg.insertAdjacentHTML("afterbegin", `<defs><pattern id="dm-luoi" width="${U}" height="${U}" patternUnits="userSpaceOnUse" x="${-U / 2}" y="${-U / 2}"><circle cx="${U / 2}" cy="${U / 2}" r="1.1" class="dm-cham"/></pattern></defs><rect x="${-U / 2}" y="${-U / 2}" width="${(RONG + 1) * U}" height="${(CAO + 1) * U}" fill="url(#dm-luoi)"/>`);
      nenSvg.insertAdjacentHTML("beforeend", '<g class="dm-phu"></g>');
      lop = nenSvg.lastElementChild;
      phu();
    }
    function phu(tam = "") {
      if (!lop) return;
      const vungDay = ds.map((p, i) => (p.loai === "W" ? `<path data-i="${i}" class="dm-vung day" d="M${p.diem.map((q) => q.map((v) => v * U).join()).join(" L")}"/>` : "")).join("");
      const vungLk = ds.map((p, i) => { if (p.loai === "W") return ""; const [x, y, w, h] = hop4(p); return `<rect data-i="${i}" class="dm-vung" x="${x}" y="${y}" width="${w}" height="${h}" rx="6"/>`; }).join("");
      const p = ds[chon], vien = !p ? "" : p.loai === "W" ? `<path class="dm-chon" d="M${p.diem.map((q) => q.map((v) => v * U).join()).join(" L")}"/>` : (([x, y, w, h]) => `<rect class="dm-chon" x="${x - 3}" y="${y - 3}" width="${w + 6}" height="${h + 6}" rx="8"/>`)(hop4(p));
      const cacChan = new Map(ds.flatMap(chan).map((q) => [String(q), q]));
      lop.innerHTML = vungDay + vungLk + vien + [...cacChan.values()].map(([x, y]) => `<circle class="dm-chan" data-chan="${x},${y}" cx="${x * U}" cy="${y * U}" r="8"/>`).join("") + tam;
      nenSvg.style.touchAction = congCu === "chon" ? "auto" : "none";
    }

    // ---------- Chuột, chạm ----------
    const o_ = (e) => {
      const m = nenSvg.getScreenCTM(), x = (e.clientX - m.e) / m.a / U, y = (e.clientY - m.f) / m.d / U;
      return [Math.min(RONG, Math.max(0, Math.round(x))), Math.min(CAO, Math.max(0, Math.round(y)))];
    };
    const veTam = (diem) => `<path class="dm-tam" d="M${diem.map((q) => q.map((v) => v * U).join()).join(" L")}"/>`;
    const dauCuoi = (a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1]; b = Math.abs(dx) >= Math.abs(dy) ? [b[0], a[1]] : [a[0], b[1]]; if (Math.abs(b[0] - a[0]) + Math.abs(b[1] - a[1]) < 2) b = doc_ ? [a[0], a[1] + 4] : [a[0] + 4, a[1]]; return trong(b) ? [a, b] : [[2 * a[0] - b[0], 2 * a[1] - b[1]], a]; };
    function them(k, diem) {
      nhoLai();
      if (k === "W") ds.push({ loai: "W", ten: "", diem, d: {} });
      else { ds.push({ loai: MAY[k].loai, ten: tenMoi(k), diem, d: { ...MAY[k].d } }); if (!chan(ds.at(-1)).every(trong)) { ds.pop(); cu.pop(); return; } chon = ds.length - 1; datCongCu("chon"); if (MAY[k].loai === "VDK" && ds.filter((p) => p.loai === "VDK").length > 1) { ds.pop(); cu.pop(); chon = ds.findIndex((p) => p.loai === "VDK"); } }
      xong();
    }
    khung.addEventListener("pointerdown", (e) => {
      if (!nenSvg?.contains(e.target) || e.button) return;
      const q = o_(e), oChan = e.target.dataset.chan, i = e.target.dataset.i;
      if (congCu === "chon" && oChan === undefined) {
        const truoc = chon;
        chon = i === undefined ? -1 : +i;
        if (i !== undefined) keo = { kieu: "doi", tu: q, den: q };
        if (chon !== truoc) { phu(); bangSua(); }
      } else if (congCu === "chon" || congCu === "W") { keo = { kieu: "day", tu: dau ?? q, tiep: !!dau }; dau = null; }
      else keo = { kieu: "dat", tu: q, den: q };
      if (keo) { nenSvg.focus({ preventScroll: true }); try { khung.setPointerCapture(e.pointerId); } catch {} e.preventDefault(); }
    });
    khung.addEventListener("pointermove", (e) => {
      if (!nenSvg) return;
      const q = o_(e);
      if (!keo) { if (dau) phu(veTam(duong(dau, q))); return; }
      keo.den = q;
      if (keo.kieu === "day") phu(veTam(duong(keo.tu, q)));
      else if (keo.kieu === "dat") phu(MAY[congCu].hai ? veTam(dauCuoi(keo.tu, q)) : `<circle class="dm-tam" cx="${q[0] * U}" cy="${q[1] * U}" r="8"/>`);
      else { const v = lop.querySelector(".dm-chon"); if (v) v.setAttribute("transform", `translate(${(q[0] - keo.tu[0]) * U} ${(q[1] - keo.tu[1]) * U})`); }
    });
    khung.addEventListener("pointercancel", () => { keo = null; phu(); });
    khung.addEventListener("pointerup", (e) => {
      if (!keo) return;
      const k = keo, q = o_(e), dx = q[0] - k.tu[0], dy = q[1] - k.tu[1];
      keo = null;
      if (k.kieu === "day") {
        if (!dx && !dy) { if (k.tiep) dau = null; else { dau = q; if (congCu === "chon") { congCu = "W"; datCongCu("W"); dau = q; } } phu(); return; }      // bấm một cái: chờ cái bấm thứ hai làm đầu kia
        them("W", duong(k.tu, q));
      } else if (k.kieu === "dat") them(congCu, MAY[congCu].hai ? dauCuoi(k.tu, q) : [q]);
      else if (dx || dy) dich(dx, dy);
    });
    function dich(dx, dy) {
      const p = ds[chon];
      if (!p) return;
      nhoLai();
      const doi = () => { p.diem = p.diem.map(([x, y]) => [x + dx, y + dy]); };
      if (!doiChan(p, doi)) cu.pop();
      xong();
    }
    document.addEventListener("keydown", (e) => {
      if (e.target.closest("input, textarea, select") || !goc.contains(e.target) && e.target !== document.body) return;
      const k = e.key.toLowerCase(), m = { arrowleft: [-1, 0], arrowright: [1, 0], arrowup: [0, -1], arrowdown: [0, 1] }[k];
      if (e.ctrlKey || e.metaKey) { if (k === "z") { e.shiftKey ? lui(moi, cu) : lui(cu, moi); e.preventDefault(); } else if (k === "y") { lui(moi, cu); e.preventDefault(); } return; }
      if (k === "escape") { keo = null; chon = -1; datCongCu("chon"); bangSua(); }
      else if (k === "delete" || k === "backspace") { if (ds[chon]) { xoa(); e.preventDefault(); } }
      else if (k === "r") { if (ds[chon]) xoay(); else doc_ = !doc_; }
      else if (k === "w") datCongCu("W");
      else if (m && ds[chon] && e.target === nenSvg) { dich(...m); nenSvg.focus({ preventScroll: true }); e.preventDefault(); }
    });

    // ---------- Bảng sửa linh kiện ----------
    const oSua = document.createElement("div"); oSua.className = "dm-sua";
    function bangSua() {
      const p = ds[chon];
      oSua.replaceChildren();
      if (!p) { oSua.append(Object.assign(document.createElement("p"), { className: "dm-nhac", textContent: T("Bấm vào một linh kiện để đổi giá trị. Kéo từ một chân sang chân khác để nối dây.", "Click a component to change its value. Drag from one pin to another to wire them.") })); return; }
      const c = MAY[kieu(p)];
      const oNhap = (nhan, gt, dv, dat, tho) => {
        const l = document.createElement("label"), i = Object.assign(document.createElement("input"), { className: "field font-mono", value: gt, autocomplete: "off", spellcheck: false, maxLength: 12 });
        l.append(Object.assign(document.createElement("span"), { textContent: nhan + (dv ? ` (${dv})` : "") }), i);
        i.addEventListener("change", () => { const ok = dat(tho || nhan === T("Tên", "Name") ? i.value.trim() : i.value.trim().replace(",", ".").replace(/[µμ]/g, "u").replace(/\s|[ΩFHVA]|Hz$/g, "")); i.setAttribute("aria-invalid", !ok); });
        oSua.append(l);
      };
      if (p.loai === "W") oSua.append(Object.assign(document.createElement("b"), { textContent: T("Dây nối", "Wire") }));
      else {
        oNhap(T("Tên", "Name"), p.ten, "", (v) => { if (!/^[A-Za-z]\w{0,9}$/.test(v) || p.loai !== "NOI" && ds.some((q) => q !== p && q.ten === v)) return false; nhoLai(); p.ten = v; xong(); return true; });
        for (const [k, o] of Object.entries(c.o)) if (o.chon) {
          const l = document.createElement("div"), s = Object.assign(document.createElement("select"), { className: "field", id: `dm-o-${k}` });
          l.className = "md-o"; s.append(...o.chon.map(([v, t]) => new Option(t, v, v === p.d[k], v === p.d[k])));
          s.addEventListener("change", () => { nhoLai(); p.d[k] = s.value; xong(); });
          l.append(Object.assign(document.createElement("label"), { htmlFor: s.id, textContent: o.ten }), s); oSua.append(l);
        } else if (o.hex) oNhap(o.ten, p.d[k].slice(1), "", (v) => { v = "x" + v.toLowerCase().replace(/^0?x/, ""); if (!hop(o, v)) return false; nhoLai(); p.d[k] = v; xong(); return true; }, true);
        else oNhap(o.ten, p.d[k] ?? "0", o.dv, (v) => { if (!hop(o, v)) return false; nhoLai(); p.d[k] = v; xong(); return true; });
      }
      if (p.loai === "VDK") {
        const b = boMach.BO[p.d.bo], ban = mach.doc(vanBan()), noi = boMach.dungChan(ban, ban.pt.find((q) => q.loai === "VDK")), hangChan = document.createElement("div");
        hangChan.className = "dm-chan-bo";
        const dung = b.chan.filter((t, i) => boMach.laIo(t) && (noi[i] || p.d[t] !== undefined || b.led?.[0] === t));
        if (!noi[b.gnd]) hangChan.append(Object.assign(document.createElement("p"), { className: "dm-nhac", textContent: T("Nối chân GND của bo với đất trước, rồi nối dây vào chân nào thì chân đó hiện ở đây để chọn chế độ.", "Wire the board's GND to ground first. Any pin you wire then appears here so you can choose its mode.") }));
        for (const t of dung) {
          const o = document.createElement("div"), sel = Object.assign(document.createElement("select"), { className: "field" }), [k, duty = "50", f = "1k"] = String(p.d[t] ?? "").split(":"), nhan = document.createElement("label"), ghiChu = boMach.luuY(b, t, T);
          sel.id = `dm-chan-${t}`; nhan.htmlFor = sel.id; nhan.textContent = t;
          sel.append(...CHE.filter(([m]) => !m || boMach.hopChan(b, t, m === "pwm" ? "pwm:50:1k" : m)).map(([m, s]) => new Option(s, m, m === k, m === k)));
          const dat = (v) => { nhoLai(); if (v) p.d[t] = v; else delete p.d[t]; xong(); };
          sel.addEventListener("change", () => dat(sel.value === "pwm" ? "pwm:50:1k" : sel.value));
          o.append(nhan, sel);
          if (k === "pwm") for (const [ten, v, ghep] of [["%", duty, (s) => `pwm:${s}:${f}`], ["Hz", f, (s) => `pwm:${duty}:${s}`]]) {
            const i = Object.assign(document.createElement("input"), { className: "field font-mono", value: v, maxLength: 8, ariaLabel: `${t} PWM ${ten}` }), l = document.createElement("span");
            i.addEventListener("change", () => { const s = ghep(i.value.trim().replace(",", ".")), ok = boMach.hopChan(b, t, s); i.setAttribute("aria-invalid", !ok); if (ok) dat(s); });
            l.append(i, ten); o.append(l);
          }
          if (ghiChu.length) o.append(Object.assign(document.createElement("small"), { textContent: ghiChu.join("; ") }));
          hangChan.append(o);
        }
        hangChan.append(Object.assign(document.createElement("small"), { className: "basis-full", textContent: T("Số liệu chân: ", "Pin data: ") + b.nguon }));
        oSua.append(hangChan);
        hangChan.querySelectorAll("select").forEach((e) => globalThis.tuVeChon?.(e));       // cần nằm trong trang rồi mới nối được với nhãn
      }
      if (p.loai === "SW" && !p.d.den) oSua.append(nut(p.d.dong ? T("Mở công tắc", "Open the switch") : T("Đóng công tắc", "Close the switch"), () => { nhoLai(); if (p.d.dong) delete p.d.dong; else p.d.dong = true; xong(); }));
      oSua.querySelectorAll(".md-o select").forEach((e) => globalThis.tuVeChon?.(e));
      if (!["W", "GND", "NUT", "VDK", "LK", "MX"].includes(p.loai)) oSua.append(nut(c.hai ? T("Xoay", "Rotate") : T("Lật", "Flip"), xoay));
      oSua.append(nut(T("Xoá", "Delete"), xoa, "btn-control btn-danger min-h-9 px-4 py-1.5"));
    }

    // ---------- Máy hiện sóng, thiết bị đầu cuối ----------
    const the_ = (lop) => Object.assign(document.createElement("section"), { className: "card dm-ma " + lop, hidden: true });
    let gioPhat = 0, mauDang = {};
    const nhap = {}, datNhap = (moi) => { for (const k of Object.keys(nhap)) delete nhap[k]; Object.assign(nhap, structuredClone(moi ?? {})); };
    // chữ gõ giữa chừng: ghi lại lúc gõ rồi chạy lại từ đầu, chương trình nhận đúng chữ đó ở đúng lúc đó
    const go = (ten, chuGo, t = gioPhat) => { (nhap[ten] ??= []).push([+t.toPrecision(6), chuGo]); nhap[ten].sort((a, b) => a[0] - b[0]); oMa.chay(Math.max(0, t - 0.02 * (vet?.giay ?? 1))); };
    const xoaGo = (ten) => { delete nhap[ten]; oMa.chay(); };
    const khungSong = the_("dm-song"), khungVt = the_("dm-vt"), oSong = mayDo.hienSong(khungSong), oVt = mayDo.dauCuoi(khungVt, { go, xoaGo, coMa: () => !!bo() });

    // ---------- Hàng nút, chữ ----------
    const oDo = document.createElement("div"); oDo.className = "mach-bang dm-do";
    oDo.innerHTML = `<table class="tbl"><caption></caption><thead><tr>${[T("Linh kiện", "Component"), T("Điện áp", "Voltage"), T("Dòng điện", "Current"), T("Công suất nhận", "Power absorbed")].map((s) => `<th>${s}</th>`).join("")}</tr></thead><tbody></tbody></table>`;
    const oChan = document.createElement("div"); oChan.className = "mach-bang dm-do"; oChan.hidden = true;
    oChan.innerHTML = `<table class="tbl"><caption>${T("Các chân của bo", "Board pins")}</caption><thead><tr>${[T("Chân", "Pin"), T("Chế độ", "Mode"), T("Điện áp", "Voltage"), T("Dòng đi ra", "Current out"), T("Đọc được", "Reads")].map((s) => `<th>${s}</th>`).join("")}</tr></thead><tbody></tbody></table>`;
    const oNhac = document.createElement("ul"); oNhac.className = "dm-canh-bao"; oNhac.setAttribute("role", "status");
    const hang = document.createElement("div"); hang.className = "dm-hang";
    const mau = document.createElement("select"); mau.id = "dm-mau"; mau.className = "field";
    mau.append(new Option(T("Mở mạch mẫu…", "Open a sample…"), ""), ...VI_DU.map(([t], i) => new Option(t, i)));
    const nhanMau = Object.assign(document.createElement("label"), { className: "sr-only", htmlFor: "dm-mau", textContent: T("Mở mạch mẫu", "Open a sample circuit") });
    mau.addEventListener("change", () => { if (mau.value === "") return; const [, chuMau, m = {}] = VI_DU[mau.value]; nhoLai(); thay(chuMau); vet = null; datNhap(m.nhap); mauDang = { chu: vanBan(), giay: m.nn ? 0 : m.giay }; oSong.moi(); xong(); if (m.nn) oMa.mo(m); });
    const nutLui = nut(T("Hoàn tác", "Undo"), () => lui(cu, moi)), nutToi = nut(T("Làm lại", "Redo"), () => lui(moi, cu));
    const nutChep = nut(T("Chép liên kết", "Copy link"), async () => {
      const url = `${location.origin}${mauBai ? "/dung-mach" + location.search : location.pathname}#m=${encodeURIComponent(vanBan())}${oMa.phanLink()}`;
      try { await navigator.clipboard.writeText(url); nutChep.textContent = T("Đã chép", "Copied"); } catch { prompt(T("Chép liên kết này:", "Copy this link:"), url); }
      setTimeout(() => { nutChep.textContent = T("Chép liên kết", "Copy link"); }, 2000);
    });
    hang.append(nhanMau, mau, nutLui, nutToi, nut(T("Xoá hết", "Clear all"), () => { if (!ds.length) return; nhoLai(); thay(""); xong(); }), nutChep);
    const ct = document.createElement("details"); ct.className = "dm-chu";
    ct.innerHTML = `<summary>${T("Sửa mạch bằng chữ", "Edit the circuit as text")}</summary><p>${T("Mỗi dòng một linh kiện: loại, tên, toạ độ các chân, giá trị. Ví dụ <code>R R1 10,4 14,4 R=1k</code>; dây là <code>W 6,4 10,4</code>. Tiền tố: f p n u m k M G.", "One component per line: type, name, pin positions, values. For example <code>R R1 10,4 14,4 R=1k</code>; a wire is <code>W 6,4 10,4</code>. Prefixes: f p n u m k M G.")}</p><textarea class="field" rows="10" spellcheck="false" aria-label="${T("Mạch viết bằng chữ", "The circuit as text")}"></textarea><p role="status"></p>`;
    const oChu = ct.querySelector("textarea"), oLoi = ct.querySelector("[role=status]");
    oChu.addEventListener("change", () => { try { const moiDs = doc(oChu.value); nhoLai(); ds = moiDs; chon = -1; oLoi.textContent = ""; xong(); } catch (e) { oLoi.textContent = e.message; } });

    // ---------- Khởi động ----------
    const nap = (vb) => { try { thay(vb); return ds.length > 0; } catch { return false; } };
    if (!mauBai) addEventListener("hashchange", () => location.reload());      // dán liên kết của mạch khác vào đúng thẻ đang mở
    const tuLink = () => { try { return location.hash.startsWith("#m=") ? decodeURIComponent(location.hash.slice(3).split("&")[0]).slice(0, 8000) : ""; } catch { return ""; } };
    let luu = mauBai?.mach ?? ""; if (!mauBai) try { luu = localStorage.getItem(KHOA) ?? ""; } catch {}
    const lk = mauBai ? "" : tuLink();
    const maLink = lk && location.hash.split("&").slice(1);
    if (lk) history.replaceState(null, "", location.pathname + location.search);        // tải lại trang thì mở bản đang sửa, không quay về bản trong liên kết
    if (!nap(lk) && !nap(luu)) nap(VI_DU[0][1]);
    const oMa = maMach.dung({ ...maChay, vanBan, bo: () => bo()?.d.bo, link: maLink, nhap, go, xoaGo, xong: (v, tu) => { vet = v; may.tinhLai(); tu ? may.denLuc(tu / v.giay) : may.tuDau(); } });
    may = machVe.dung(khung, CANH);
    khung.querySelector(".mach-hinh").before(hang);
    khung.querySelector(".mach-hinh").after(oNhac, oSua, khungSong, khungVt, oMa.o);
    khung.append(oChan, oDo, ct);
    datCongCu("chon");
    xong();
    if (mauBai) oMa.mo(mauBai); else oMa.dau();
    return { vanBan, thay: (vb) => { nhoLai(); thay(vb); xong(); }, chon: (i) => { chon = i; may.tinhLai(); bangSua(); } };
  }
  return { dung, doc, chu, VI_DU, MAY };
})();
