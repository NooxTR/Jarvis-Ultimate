// =====================================================================
//  J.A.R.V.I.S — ESP32 köprü kodu (klasik ESP32 DevKit, lehimsiz / breadboard)
//
//  Jarvis'te "esp32 kurulum" dediğinizde bu dosyanın anahtarla doldurulmuş kopyası yazılır.
//  Sizin yapacağınız tek şey: aşağıdaki WIFI_SSID ve WIFI_PASS satırlarını doldurmak.
//
//  Gerekli kütüphane (Arduino IDE → Library Manager): "IRremoteESP8266" (David Conran)
//  Kart: "ESP32 Dev Module". Pin şeması: BAGLANTI.txt
//
//  ESP32 → Jarvis : buton1/buton2 (+ _uzun), joy1_*/joy2_* (yukari/asagi/sol/sag/buton), ir:<PROTO>:<kod>, mesafe (cm)
//  Jarvis → ESP32 : LED (kırmızı/sarı/yeşil), pasif buzzer melodileri, IR verici
//  Haberleşme yalnızca yerel ağda ve anahtarla (X-Key) yapılır.
//
//  IŞIKLAR (v1.1):  sarı yanıp söner = Wi-Fi aranıyor · sarı SABİT + kısa bip = Wi-Fi tamam, Jarvis'e henüz ulaşılmadı
//                   yeşil SABİT + çift bip = Jarvis'e ulaşıldı · kırmızı yanıp söner = Wi-Fi var ama Jarvis'e ulaşılamıyor (Seri Monitör 115200: nedeni yazar)
// =====================================================================
#include <WiFi.h>
#include <HTTPClient.h>
#include <IRremoteESP8266.h>
#include <IRrecv.h>
#include <IRsend.h>
#include <IRutils.h>

// ---------- SİZİN DOLDURACAKLARINIZ ----------
const char* WIFI_SSID = "WIFI_ADINIZ";
const char* WIFI_PASS = "WIFI_SIFRENIZ";

// ---------- Jarvis ("esp32 kurulum" doldurur) ----------
const char* JARVIS_IP   = "__JARVIS_IP__";
const int   JARVIS_PORT = __JARVIS_PORT__;
const char* JARVIS_KEY  = "__JARVIS_KEY__";

const char* FW = "1.1";

// ---------- Pinler (BAGLANTI.txt ile aynı) ----------
const int PIN_LED_KIRMIZI = 25;
const int PIN_LED_SARI    = 26;
const int PIN_LED_YESIL   = 27;
const int PIN_BUZZER      = 23;   // pasif buzzer (+) → bu pin, (−) → GND
const int PIN_BUTON1      = 32;   // INPUT_PULLUP, diğer ucu GND
const int PIN_BUTON2      = 33;
const int PIN_TRIG        = 17;   // HC-SR04
const int PIN_ECHO        = 16;   // HC-SR04 ECHO → 1k + 2k direnç bölücü → bu pin (5V → 3.3V)
const int PIN_IR_ALICI    = 19;   // VS1838B / TSOP OUT
const int PIN_ENGEL       = 18;   // IR engel sensörü (FC-51/MH-B) OUT → bu pin; engel varken LOW
const int PIN_IR_VERICI   = 4;    // IR LED (+) 100Ω üzerinden
const int PIN_J1_X = 34, PIN_J1_Y = 35, PIN_J1_SW = 14;   // joystick 1 (34/35 yalnızca giriş, ADC1)
const int PIN_J2_X = 36, PIN_J2_Y = 39, PIN_J2_SW = 13;   // joystick 2

IRrecv irrecv(PIN_IR_ALICI, 512, 15, true);
IRsend irsend(PIN_IR_VERICI);
decode_results irsonuc;

// ---------- durum ----------
long cikti_son_id = 0;
unsigned long t_poll = 0, t_mesafe = 0, t_wifi = 0;
// Jarvis'e ulaşma tanısı: Wi-Fi bağlanması ≠ Jarvis'e ulaşmak
int son_kod = 0;                         // son HTTP sonucu: 200 = Jarvis'e ulaşıldı · 401 = anahtar uyuşmuyor · 403 = ağ izni yok · negatif = ulaşılamadı
unsigned long t_jarvis_son_ok = 0, t_wifi_ok = 0, t_rapor = 0;
unsigned long led_bitis[3] = {0, 0, 0};
bool led_yan[3] = {false, false, false};
const int LED_PIN[3] = {PIN_LED_KIRMIZI, PIN_LED_SARI, PIN_LED_YESIL};

// ---------- buzzer (engellemeyen melodi çalıcı) ----------
struct Nota { int hz; int ms; };
const Nota M_BIP[]   = {{1800, 90}};
const Nota M_BIP2[]  = {{1500, 80}, {0, 50}, {2000, 80}};
const Nota M_ONAY[]  = {{1200, 90}, {1600, 90}, {2200, 140}};
const Nota M_HATA[]  = {{400, 200}, {0, 60}, {300, 320}};
const Nota M_ALARM[] = {{2000, 140}, {0, 80}, {2000, 140}, {0, 80}, {2000, 140}, {0, 300}, {2000, 140}, {0, 80}, {2000, 140}, {0, 80}, {2000, 140}};
const Nota M_SIREN[] = {{900, 220}, {1300, 220}, {900, 220}, {1300, 220}, {900, 220}, {1300, 220}};
const Nota* mel = nullptr; int mel_n = 0, mel_i = 0; unsigned long mel_t = 0;

void buzzerHz(int hz) {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  if (hz > 0) ledcWriteTone(PIN_BUZZER, hz); else ledcWriteTone(PIN_BUZZER, 0);
#else
  if (hz > 0) ledcWriteTone(0, hz); else ledcWriteTone(0, 0);
#endif
}
void melodiCal(const Nota* m, int n) { mel = m; mel_n = n; mel_i = 0; mel_t = 0; }
void melodiYurut() {
  if (!mel) return;
  unsigned long now = millis();
  if (mel_t != 0 && now < mel_t) return;
  if (mel_i >= mel_n) { buzzerHz(0); mel = nullptr; return; }
  buzzerHz(mel[mel_i].hz);
  mel_t = now + mel[mel_i].ms;
  mel_i++;
}
void melodiAd(const String& ad) {
  if (ad == "bip") melodiCal(M_BIP, 1);
  else if (ad == "bip2") melodiCal(M_BIP2, 3);
  else if (ad == "onay") melodiCal(M_ONAY, 3);
  else if (ad == "hata") melodiCal(M_HATA, 3);
  else if (ad == "alarm") melodiCal(M_ALARM, 11);
  else if (ad == "sirena") melodiCal(M_SIREN, 6);
}

// ---------- LED ----------
int ledIndeks(const String& ad) { return ad == "kirmizi" ? 0 : ad == "sari" ? 1 : ad == "yesil" ? 2 : -1; }
void ledAyarla(const String& ad, const String& mod, int sn) {
  int i = ledIndeks(ad); if (i < 0) return;
  if (mod == "kapa") { led_bitis[i] = 0; led_yan[i] = false; digitalWrite(LED_PIN[i], LOW); return; }
  led_yan[i] = (mod == "yan");
  if (!led_yan[i]) digitalWrite(LED_PIN[i], HIGH);
  led_bitis[i] = sn > 0 ? millis() + (unsigned long)sn * 1000UL : 0;
  if (led_bitis[i] == 0 && led_yan[i]) led_bitis[i] = millis() + 10000UL;   // sınırsız yanıp sönmeyi engelle
}
void ledYurut() {
  unsigned long now = millis();
  for (int i = 0; i < 3; i++) {
    if (led_bitis[i] && now > led_bitis[i]) { led_bitis[i] = 0; led_yan[i] = false; digitalWrite(LED_PIN[i], LOW); continue; }
    if (led_yan[i]) digitalWrite(LED_PIN[i], ((now / 250) % 2) ? HIGH : LOW);
  }
}

// ---------- ağ ----------
String url(const char* yol) { return String("http://") + JARVIS_IP + ":" + JARVIS_PORT + yol; }

void jarvisSonuc(int kod) {
  son_kod = kod;
  if (kod == 200) t_jarvis_son_ok = millis();
}

bool wifiHazir() {
  if (WiFi.status() == WL_CONNECTED) return true;
  if (millis() - t_wifi > 8000) { t_wifi = millis(); WiFi.disconnect(); WiFi.begin(WIFI_SSID, WIFI_PASS); }
  return false;
}

bool postJson(const char* yol, const String& govde, String* cevap = nullptr) {
  if (!wifiHazir()) return false;
  HTTPClient http;
  http.setConnectTimeout(1200); http.setTimeout(1500);
  http.begin(url(yol));
  http.addHeader("X-Key", JARVIS_KEY);
  http.addHeader("Content-Type", "application/json");
  int kod = http.POST(govde);
  jarvisSonuc(kod);
  if (cevap && kod == 200) *cevap = http.getString();
  http.end();
  return kod == 200;
}
void olay(const String& ad) { postJson("/esp/olay", String("{\"olay\":\"") + ad + "\"}"); }

void ciktilariAl() {
  if (!wifiHazir()) return;
  HTTPClient http;
  http.setConnectTimeout(1200); http.setTimeout(1500);
  http.begin(url("/esp/cikti?since=") + String(cikti_son_id));
  http.addHeader("X-Key", JARVIS_KEY);
  int kod = http.GET();
  jarvisSonuc(kod);
  if (kod != 200) { http.end(); return; }
  String g = http.getString(); http.end();
  // satır biçimi:  seq|N   ve   id|led|renk|mod|sn   id|buzzer|ad   id|ir|PROTO|0xKOD|bit
  int bas = 0;
  while (bas < (int)g.length()) {
    int son = g.indexOf('\n', bas); if (son < 0) son = g.length();
    String satir = g.substring(bas, son); satir.trim(); bas = son + 1;
    if (satir.length() == 0) continue;
    String p[6]; int n = 0, a = 0;
    while (n < 6) { int b = satir.indexOf('|', a); if (b < 0) { p[n++] = satir.substring(a); break; } p[n++] = satir.substring(a, b); a = b + 1; }
    if (p[0] == "seq") { long s = p[1].toInt(); if (s > cikti_son_id) cikti_son_id = s; continue; }
    long id = p[0].toInt(); if (id > cikti_son_id) cikti_son_id = id;
    if (p[1] == "led" && n >= 5) ledAyarla(p[2], p[3], p[4].toInt());
    else if (p[1] == "buzzer" && n >= 3) melodiAd(p[2]);
    else if (p[1] == "ir" && n >= 5) {
      decode_type_t t = strToDecodeType(p[2].c_str());
      uint64_t kod64 = strtoull(p[3].c_str(), nullptr, 16);
      if (t != decode_type_t::UNKNOWN) {
        irrecv.disableIRIn(); irsend.send(t, kod64, p[4].toInt()); irrecv.enableIRIn();
      }
    }
  }
}

// ---------- girişler ----------
struct Buton { int pin; const char* ad; bool basili; unsigned long t0; bool uzun; };
Buton butonlar[] = {{PIN_BUTON1, "buton1", false, 0, false}, {PIN_BUTON2, "buton2", false, 0, false},
                    {PIN_J1_SW, "joy1_buton", false, 0, false}, {PIN_J2_SW, "joy2_buton", false, 0, false}};
void butonlariTara() {
  for (auto& b : butonlar) {
    bool dur = digitalRead(b.pin) == LOW;
    unsigned long now = millis();
    if (dur && !b.basili) { b.basili = true; b.t0 = now; b.uzun = false; }
    else if (dur && b.basili && !b.uzun && now - b.t0 > 900) { b.uzun = true; olay(String(b.ad) + "_uzun"); }
    else if (!dur && b.basili) {
      b.basili = false;
      if (!b.uzun && now - b.t0 > 30) olay(b.ad);
    }
  }
}

struct Joy { int px, py; const char* ad; int yon; unsigned long t; };
Joy joyler[] = {{PIN_J1_X, PIN_J1_Y, "joy1", 0, 0}, {PIN_J2_X, PIN_J2_Y, "joy2", 0, 0}};
// yon: 0 merkez, 1 yukarı, 2 aşağı, 3 sol, 4 sağ
void joyTara() {
  for (auto& j : joyler) {
    int x = analogRead(j.px), y = analogRead(j.py);   // 0..4095, merkez ≈ 2048
    int yon = 0;
    if (y < 800) yon = 1; else if (y > 3300) yon = 2; else if (x < 800) yon = 3; else if (x > 3300) yon = 4;
    unsigned long now = millis();
    bool tekrar = (yon == 1 || yon == 2) && yon == j.yon && now - j.t > 350;   // yukarı/aşağıda basılı tutunca tekrar (ses ayarı)
    if (yon != 0 && (yon != j.yon || tekrar)) {
      const char* s[] = {"", "yukari", "asagi", "sol", "sag"};
      olay(String(j.ad) + "_" + s[yon]);
      j.t = now;
    }
    j.yon = yon;
  }
}

void irTara() {
  if (irrecv.decode(&irsonuc)) {
    if (!irsonuc.repeat && irsonuc.decode_type != decode_type_t::UNKNOWN && irsonuc.bits >= 8) {
      String p = typeToString(irsonuc.decode_type);
      String hx = uint64ToString(irsonuc.value, 16); hx.toLowerCase();
      olay(String("ir:") + p + ":" + hx);
    }
    irrecv.resume();
  }
}

void engelTara() {                                  // el sallama / yakınlık: engel görünce 'engel' olayı (1,5 sn bekleme)
  static bool onceki = false; static unsigned long son = 0;
  bool var = digitalRead(PIN_ENGEL) == LOW;
  unsigned long now = millis();
  if (var && !onceki && now - son > 1500) { son = now; olay("engel"); }
  onceki = var;
}

float mesafeTek() {
  digitalWrite(PIN_TRIG, LOW); delayMicroseconds(3);
  digitalWrite(PIN_TRIG, HIGH); delayMicroseconds(10);
  digitalWrite(PIN_TRIG, LOW);
  unsigned long d = pulseIn(PIN_ECHO, HIGH, 25000UL);      // ≈ 4 m
  if (d == 0) return -1;
  return d * 0.0343f / 2.0f;
}

float mesafeCm() {                                   // 3 ölçümün ortancası (tek seferlik gürültüyü atar)
  float a[3]; int n = 0;
  for (int i = 0; i < 3; i++) { float v = mesafeTek(); if (v > 0) a[n++] = v; delay(30); }
  if (n == 0) return -1;
  for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if (a[j] < a[i]) { float t = a[i]; a[i] = a[j]; a[j] = t; }
  return a[n / 2];
}

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 3; i++) { pinMode(LED_PIN[i], OUTPUT); digitalWrite(LED_PIN[i], LOW); }
  pinMode(PIN_BUTON1, INPUT_PULLUP); pinMode(PIN_BUTON2, INPUT_PULLUP);
  pinMode(PIN_J1_SW, INPUT_PULLUP); pinMode(PIN_J2_SW, INPUT_PULLUP);
  pinMode(PIN_ENGEL, INPUT);
  pinMode(PIN_TRIG, OUTPUT); pinMode(PIN_ECHO, INPUT);
  analogReadResolution(12);
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttach(PIN_BUZZER, 2000, 8);
#else
  ledcSetup(0, 2000, 8); ledcAttachPin(PIN_BUZZER, 0);
#endif
  buzzerHz(0);
  irsend.begin(); irrecv.enableIRIn();
  WiFi.mode(WIFI_STA); WiFi.setAutoReconnect(true); WiFi.begin(WIFI_SSID, WIFI_PASS);
  ledAyarla("sari", "yan", 6);            // açılış: sarı yanıp söner
}

void loop() {
  melodiYurut(); ledYurut();
  bool bagli = wifiHazir();
  static bool onceki = false;
  if (bagli && !onceki) {                 // Wi-Fi geldi: sarı SABİT yanar + tek kısa bip (henüz Jarvis'e ulaşıldığı anlamına GELMEZ)
    ledAyarla("sari", "ac", 0); melodiAd("bip"); t_wifi_ok = millis();
    Serial.print("Wi-Fi bagli. Kartin IP'si: "); Serial.println(WiFi.localIP());
    Serial.print("Jarvis adresi: "); Serial.println(url("/esp/ping"));
  }
  onceki = bagli;
  bool jarvisVar = bagli && t_jarvis_son_ok != 0 && (millis() - t_jarvis_son_ok < 8000UL);
  static bool jarvisOnceki = false;
  if (jarvisVar && !jarvisOnceki) {       // Jarvis'e gerçekten ulaşıldı: yeşil SABİT + çift bip
    ledAyarla("sari", "kapa", 0); ledAyarla("kirmizi", "kapa", 0); ledAyarla("yesil", "ac", 0); melodiAd("bip2");
    Serial.println("Jarvis'e BAGLANDI.");
  }
  if (!jarvisVar && jarvisOnceki) { ledAyarla("yesil", "kapa", 0); ledAyarla("sari", "ac", 0); Serial.println("Jarvis baglantisi koptu."); }
  jarvisOnceki = jarvisVar;
  if (bagli && !jarvisVar && millis() - t_wifi_ok > 6000UL) {   // Wi-Fi var ama Jarvis yok: kırmızı yanıp söner + seri monitöre neden
    ledAyarla("kirmizi", "yan", 3);
    if (millis() - t_rapor > 5000UL) {
      t_rapor = millis();
      Serial.print("Jarvis'e ULASILAMIYOR. Son kod: "); Serial.print(son_kod);
      Serial.println("  (negatif = ulasilamadi: IP/port yanlis ya da Windows guvenlik duvari engelliyor; 401 = anahtar uyusmuyor, esp32 kurulum ile yeniden yukleyin; 403 = ag izni yok)");
    }
  }
  butonlariTara(); joyTara(); irTara(); engelTara();
  unsigned long now = millis();
  if (bagli && now - t_poll > 800) { t_poll = now; ciktilariAl(); }
  if (bagli && now - t_mesafe > 2000) {
    t_mesafe = now;
    float cm = mesafeCm();
    String g = String("{\"fw\":\"") + FW + "\",\"rssi\":" + WiFi.RSSI() + ",\"ip\":\"" + WiFi.localIP().toString() + "\"";
    g += String(",\"mesafe\":") + String(cm > 0 ? cm : -1.0f, 1);      // -1 = yankı gelmedi (kablo/güç/direnç kontrolü)
    g += "}";
    postJson("/esp/durum", g);
  }
  delay(8);
}
