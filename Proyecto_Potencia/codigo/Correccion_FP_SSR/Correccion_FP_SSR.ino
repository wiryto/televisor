/*
  Correccion del factor de potencia de un motor trifasico - 3 etapas (v3.2: PZEM entre L1 y L2, sin neutro)
  Funciona con ARDUINO UNO o con el ESP32 de la placa del grupo anterior.
  Medicion: PZEM-004T v3 · Conmutacion: 6 SSR-25 DA (3 por paso, uno por fase) · Pantalla: LCD 16x2 I2C
  Electronica de Potencia, UNITEC

  Etapa 1: sin capacitores      -> FP bajo
  Etapa 2: paso 1 (SSR1, SSR2, SSR5) -> FP medio
  Etapa 3: paso 1 + paso 2      -> FP casi 1
           (opcion B: el paso 2 se conecta a mano con un breaker de 3 polos; la LCD lo pide)

  Boton:  pulsar        -> siguiente etapa (1 -> 2 -> 3 -> 1)
          mantener 3 s  -> entra/sale del MODO PRUEBA (los SSR conmutan aunque
                           no haya lectura del PZEM ni motor; para probar sin AC)
  Monitor Serie (115200): 1, 2, 3 = etapa · p = modo prueba

  Librerias (Arduino IDE -> Administrar bibliotecas):
    - "PZEM004Tv30" de Jakub Mandula
    - "LiquidCrystal I2C" de Frank de Brabander
  Placa: "Arduino Uno"  o  "ESP32 Dev Module" (paquete esp32 de Espressif).
*/

#include <Wire.h>
#if defined(__AVR__)
#include <SoftwareSerial.h>
#endif
#include <LiquidCrystal_I2C.h>
#include <PZEM004Tv30.h>

#if defined(ESP32)
  // ===== ESP32 enchufado en la placa anterior (pistas deducidas del PCB de Proteus) =====
  // Opcion B: los 3 SSR del paso 1 son los de las borneras J5, J6 y J7.
  #define PIN_SSR1   26   // bornera J5 -> SSR paso 1, L1
  #define PIN_SSR2   27   // bornera J6 -> SSR paso 1, L2
  #define PIN_SSR5   14   // bornera J7 -> SSR paso 1, L3 (GPIO14 da pulsos al arrancar: prender el ESP32 antes que los 120 V)
  #define PIN_SSR3   25   // paso 2 con 6 SSR (no se usa en la opcion B)
  #define PIN_SSR4   19   // paso 2 con 6 SSR (no se usa en la opcion B)
  #define PIN_SSR6   33   // paso 2 con 6 SSR (no se usa en la opcion B)
  #define PIN_BOTON   0   // boton BOOT de la tarjeta
  #define PZEM_RX    16   // RX2 <- TX del PZEM (bornera J4)
  #define PZEM_TX    17   // TX2 -> RX del PZEM (bornera J4)
  PZEM004Tv30 pzem(Serial2, PZEM_RX, PZEM_TX);
#elif defined(__AVR__)
  // ===== ARDUINO UNO =====
  #define PIN_SSR1    5   // SSR1 (+): paso 1, L1
  #define PIN_SSR2    6   // SSR2 (+): paso 1, L2
  #define PIN_SSR3    7   // SSR3 (+): paso 2, L1
  #define PIN_SSR4    8   // SSR4 (+): paso 2, L2
  #define PIN_SSR5    3   // SSR5 (+): paso 1, L3
  #define PIN_SSR6    4   // SSR6 (+): paso 2, L3
  #define PIN_BOTON   2   // pulsador entre D2 y GND
  #define PZEM_RX    10   // D10 <- TX del PZEM
  #define PZEM_TX    11   // D11 -> RX del PZEM
  SoftwareSerial pzemSerial(PZEM_RX, PZEM_TX);
  PZEM004Tv30 pzem(pzemSerial);
#else
  #error "Elegir la placa Arduino Uno o ESP32 Dev Module"
#endif

const uint8_t DIR_LCD = 0x27;                   // si la LCD no muestra nada, probar 0x3F
const unsigned long ESPERA_DESCARGA_MS = 15000; // tiempo para que las R de 100 k descarguen el banco
const unsigned long PERIODO_LECTURA_MS = 1000;
const unsigned long PULSACION_LARGA_MS = 3000;  // mantener el boton = modo prueba
const float VUELTAS_DONA = 1.0;                 // si el cable de L1 pasa N veces por la dona, poner N
                                                // (motor chico: 5 vueltas mejoran la precision)
const float P_MOTOR_APAGADO_W = 3.0;            // P de L1 menor a esto = motor apagado
                                                // (el motor de 150 W en vacio consume ~12 W por fase)
// La toma trifasica del laboratorio NO trae neutro (3 fases + tierra):
//   true  -> el voltaje del PZEM va entre L1 y L2 (~206 V). La CORRIENTE de L1 es correcta;
//            P y FP del PZEM NO valen (desfase de 30 grados), asi que la LCD muestra la corriente
//            y el FP se mide con el analizador trifasico del laboratorio.
//   false -> el voltaje del PZEM va entre L1 y un NEUTRO de la misma alimentacion: muestra FP.
const bool PZEM_ENTRE_LINEAS = true;
const float I_MOTOR_APAGADO_A = 0.03;           // con PZEM entre lineas: I de L1 menor a esto = motor apagado
                                                // (en vacio y etapa 3 todavia pasan ~0.11 A)
const uint8_t FALLAS_MAX = 3;                   // lecturas seguidas fallidas antes de soltar los pasos
// OPCION B: el paso 2 (3 x 6 uF) se conecta A MANO con un breaker de 3 polos.
//   true  -> el Arduino solo maneja el paso 1 (3 SSR); en la etapa 3 pide subir el breaker.
//   false -> 6 SSR, el Arduino maneja los dos pasos.
const bool PASO2_MANUAL = true;
const unsigned long AVISO_MS = 5000;            // cuanto dura el aviso en la LCD

LiquidCrystal_I2C lcd(DIR_LCD, 16, 2);

// Cada paso: 3 capacitores en estrella con el punto comun al NEUTRO y un SSR por fase
// (asi el SSR abierto ve como maximo ~340 V pico; con estrella flotante y 2 SSR veria ~690 V)
const uint8_t pinesPaso[2][3] = {{PIN_SSR1, PIN_SSR2, PIN_SSR5}, {PIN_SSR3, PIN_SSR4, PIN_SSR6}};

int etapa = 1;
bool modoPrueba = false;
bool pasoQuiere[2] = {false, false};     // lo que pide la etapa
bool pasoEncendido[2] = {false, false};  // estado real de los SSR
unsigned long tApagado[2] = {0, 0};      // cuando se apago cada paso

float V = NAN, I = NAN, P = NAN, FP = NAN;
uint8_t fallas = 0;
bool sinLectura = false;
bool motorApagado = false;

bool botonEstable = HIGH, botonLeido = HIGH;
unsigned long tCambioBoton = 0, tPresion = 0;
unsigned long tLectura = 0;
unsigned long tAviso = 0;
const char *aviso = "";

// ---------- salidas ----------
void escribirPaso(int i, bool on) {
  for (int j = 0; j < 3; j++) digitalWrite(pinesPaso[i][j], on ? HIGH : LOW);
  if (pasoEncendido[i] && !on) tApagado[i] = millis();
  pasoEncendido[i] = on;
}

unsigned long faltaParaConectar(int i) {
  unsigned long t = millis() - tApagado[i];
  return (t >= ESPERA_DESCARGA_MS) ? 0 : ESPERA_DESCARGA_MS - t;
}

void cambiarEtapa(int e) {
  int anterior = etapa;
  etapa = e;
  pasoQuiere[0] = (e >= 2);
  pasoQuiere[1] = (e >= 3) && !PASO2_MANUAL;
  if (PASO2_MANUAL) {
    if (e == 3) { aviso = "SUBA el breaker"; tAviso = millis(); }
    else if (anterior == 3) { aviso = "BAJE el breaker"; tAviso = millis(); }
  }
}

void actualizarSalidas() {
  bool bloqueo = !modoPrueba && (sinLectura || motorApagado);
  for (int i = 0; i < 2; i++) {
    bool quiere = pasoQuiere[i] && !bloqueo;
    if (!quiere && pasoEncendido[i]) {
      escribirPaso(i, false);
    } else if (quiere && !pasoEncendido[i] && faltaParaConectar(i) == 0) {
      escribirPaso(i, true);
    }
  }
}

// ---------- medicion ----------
void leerPZEM() {
  float v = pzem.voltage();
  float i = pzem.current();
  float p = pzem.power();
  float fp = pzem.pf();
  if (isnan(v) || isnan(i) || isnan(p) || isnan(fp)) {
    if (fallas < 255) fallas++;
  } else {
    fallas = 0;
    V = v; I = i / VUELTAS_DONA; P = p / VUELTAS_DONA; FP = fp;
  }
  sinLectura = (fallas >= FALLAS_MAX);
  if (PZEM_ENTRE_LINEAS) motorApagado = !sinLectura && !isnan(I) && (I < I_MOTOR_APAGADO_A);
  else                   motorApagado = !sinLectura && !isnan(P) && (P < P_MOTOR_APAGADO_W);
}

// ---------- pantalla ----------
void imprimirLinea(int fila, const char *txt) {
  lcd.setCursor(0, fila);
  lcd.print(txt);
  for (int k = strlen(txt); k < 16; k++) lcd.print(' ');
}

void mostrar() {
  char l1[17], l2[17], a[8], b[8], c[8];
  bool lecturaOK = !sinLectura && !isnan(V);

  unsigned long falta = 0;
  for (int i = 0; i < 2; i++) {
    if (pasoQuiere[i] && !pasoEncendido[i]) {
      unsigned long f = faltaParaConectar(i);
      if (f > falta) falta = f;
    }
  }

  // linea 1 (con PZEM entre lineas se muestra la corriente de L1 en vez del FP)
  if (PZEM_ENTRE_LINEAS) { dtostrf(I, 4, 2, a); strcat(a, "A"); }
  else                   { dtostrf(FP, 4, 2, a); }
  const char *et = PZEM_ENTRE_LINEAS ? "I" : "FP";
  if (falta > 0 && (modoPrueba || !(sinLectura || motorApagado))) {
    snprintf(l1, sizeof(l1), "E%d espere %lus", etapa, (falta + 999) / 1000);
  } else if (modoPrueba) {
    if (lecturaOK) snprintf(l1, sizeof(l1), "PRUEBA E%d %s%s", etapa, et, a);
    else           snprintf(l1, sizeof(l1), "PRUEBA Etapa %d", etapa);
  } else if (sinLectura) {
    snprintf(l1, sizeof(l1), "E%d SIN LECTURA", etapa);
  } else if (!lecturaOK) {
    snprintf(l1, sizeof(l1), "Etapa %d", etapa);
  } else if (motorApagado) {
    snprintf(l1, sizeof(l1), "E%d MOTOR APAGADO", etapa);
  } else {
    snprintf(l1, sizeof(l1), "Etapa %d %s%s", etapa, et, a);
  }

  // linea 2
  if (tAviso != 0 && millis() - tAviso < AVISO_MS) {
    snprintf(l2, sizeof(l2), "%s", aviso);
  } else if (lecturaOK && PZEM_ENTRE_LINEAS) {
    dtostrf(V, 3, 0, a);
    snprintf(l2, sizeof(l2), "%sV L1-L2 P1:%s", a, pasoEncendido[0] ? "SI" : "NO");
  } else if (lecturaOK) {
    dtostrf(V, 3, 0, a);
    dtostrf(I, 4, 2, b);
    if (P < 99.95) dtostrf(P, 4, 1, c);   // motor chico: P con un decimal
    else           dtostrf(P, 4, 0, c);
    snprintf(l2, sizeof(l2), "%sV %sA %sW", a, b, c);
  } else if (modoPrueba) {
    snprintf(l2, sizeof(l2), "P1:%s  P2:%s", pasoEncendido[0] ? "SI" : "NO", pasoEncendido[1] ? "SI" : "NO");
  } else if (sinLectura) {
    snprintf(l2, sizeof(l2), "Revisar PZEM");
  } else {
    snprintf(l2, sizeof(l2), "Leyendo PZEM...");
  }

  imprimirLinea(0, l1);
  imprimirLinea(1, l2);
}

void imprimirSerie() {
  Serial.print(modoPrueba ? F("PRUEBA ") : F(""));
  Serial.print(F("E")); Serial.print(etapa);
  Serial.print(F("  V=")); Serial.print(V, 1);
  Serial.print(F(" V  I=")); Serial.print(I, 3);
  Serial.print(F(" A  P=")); Serial.print(P, 1);
  Serial.print(F(" W  FP=")); Serial.print(FP, 2);
  Serial.print(F("  paso1=")); Serial.print(pasoEncendido[0]);
  Serial.print(F(" paso2=")); Serial.print(pasoEncendido[1]);
  Serial.println(PZEM_ENTRE_LINEAS ? F("  (V entre L1-L2: P y FP no validos, solo I)") : F(""));
}

// ---------- entradas ----------
void alternarPrueba() {
  modoPrueba = !modoPrueba;
  Serial.println(modoPrueba ? F("MODO PRUEBA activado") : F("MODO PRUEBA desactivado"));
}

void revisarBoton() {
  bool b = digitalRead(PIN_BOTON);
  if (b != botonLeido) { botonLeido = b; tCambioBoton = millis(); }
  if (millis() - tCambioBoton > 50 && b != botonEstable) {
    botonEstable = b;
    if (b == LOW) {
      tPresion = millis();
    } else {
      if (millis() - tPresion >= PULSACION_LARGA_MS) alternarPrueba();
      else cambiarEtapa(etapa % 3 + 1);
      mostrar();
    }
  }
}

void revisarSerial() {
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch >= '1' && ch <= '3') { cambiarEtapa(ch - '0'); mostrar(); }
    else if (ch == 'p' || ch == 'P') { alternarPrueba(); mostrar(); }
  }
}

void setup() {
  for (int i = 0; i < 2; i++) {
    for (int j = 0; j < 3; j++) {
      pinMode(pinesPaso[i][j], OUTPUT);
      digitalWrite(pinesPaso[i][j], LOW);   // todos los SSR apagados al arrancar
    }
    tApagado[i] = millis();                  // por si el banco quedo cargado de antes
  }
  pinMode(PIN_BOTON, INPUT_PULLUP);

  Serial.begin(115200);
  lcd.init();
  lcd.backlight();
  imprimirLinea(0, "Correccion de FP");
  imprimirLinea(1, "3 etapas  UNITEC");
  delay(1500);
  cambiarEtapa(1);
}

void loop() {
  revisarBoton();
  revisarSerial();

  if (millis() - tLectura >= PERIODO_LECTURA_MS) {
    tLectura = millis();
    leerPZEM();
    mostrar();
    imprimirSerie();
  }

  actualizarSalidas();
}
