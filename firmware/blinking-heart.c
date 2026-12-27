// Blinking Heart: a pin that beats when another heart of the family is close by.
// CH572D, CR2032. See config.h for tuning and ../README.md for the button and flashing.
//
// Radio: raw 2.4 GHz packets (BLE 1M modulation, private access address), no connections.
// Each heart sends a very short beacon every ~0.3 s and listens only once per 90 s. A listener
// answers a beacon at once, so both hearts learn about each other from a single contact.
#include "ch32fun.h"
#include "ch5xx_lowpower.h"
#include "iSLER.h"
#include "logic.h"

#define LED_BIT   (1u << 7)    // PA7, active high
#define BTN_BIT   (1u << 1)    // PA1, high while pressed (also USB D+ and boot select)
#define RADIO_AA  0x5A3C96D2u
#define RADIO_CH  37
#define RAM_PLAN  (RB_PWR_RAM2K | RB_PWR_EXTEND)   // bit 1 keeps all 12 KB of RAM on the CH572
enum { MSG_BEACON = 0, MSG_REPLY = 1 };

typedef struct __attribute__((packed)) {
	uint8_t hdr, len;
	uint32_t family;
	uint16_t from, to;
	uint8_t kind;
} msg_t;

ISLER_BUF_ATTR static uint8_t txbuf[32];
static heart_t heart;
static uint16_t my_id;
static uint32_t rng;
static volatile uint8_t pressed;

// ---- time: RTC on the internal ~32 kHz RC oscillator (24-42 kHz!), measured against the crystal
#define RTC_WRAP 0xA8C00000u
static uint32_t now_ms, last_raw, lsi_hz = 32000, rest;

static uint32_t rtc_raw(void) {
	uint32_t a, b;
	do { a = R32_RTC_CNT_32K; b = R32_RTC_CNT_32K; } while (a != b);
	return a;
}
static uint32_t update_now(void) {
	uint32_t raw = rtc_raw(), d = raw >= last_raw ? raw - last_raw : raw + (RTC_WRAP - last_raw);
	last_raw = raw;
	while (d) {                         // chunks, so the product fits in 32 bits
		uint32_t c = d > 1000000 ? 1000000 : d;
		uint32_t x = c * 1000 + rest;
		now_ms += x / lsi_hz; rest = x % lsi_hz; d -= c;
	}
	return now_ms;
}
static void calibrate_lsi(void) {
	update_now();                       // account for the past with the old rate
	uint32_t r = rtc_raw(), t0, t1;
	while (rtc_raw() == r);
	t0 = SysTick->CNTL; r = rtc_raw();
	while (rtc_raw() - r < 320 && rtc_raw() >= r);
	t1 = SysTick->CNTL;
	uint32_t us = (t1 - t0) / (FUNCONF_SYSTEM_CORE_CLOCK / 1000000);
	if (us > 6000 && us < 16000) { lsi_hz = 320u * 1000000u / us; rest = 0; }
}

__INTERRUPT void RTC_IRQHandler(void) { R8_RTC_FLAG_CTRL = RB_RTC_TRIG_CLR; }
__INTERRUPT void GPIOA_IRQHandler(void) {
	R16_PA_INT_EN &= ~BTN_BIT;          // level triggered: stay quiet until re-armed
	R16_PA_INT_IF = BTN_BIT;
	pressed = 1;
}
static void arm_button(void) { pressed = 0; R16_PA_INT_IF = BTN_BIT; R16_PA_INT_EN |= BTN_BIT; }

static void led(int on) { if (on) R32_PA_SET = LED_BIT; else R32_PA_CLR = LED_BIT; }

static uint32_t ms_to_ticks(uint32_t ms) { return ms * (lsi_hz / 100) / 10; }   // good up to ~20 minutes

// Sleep (radio off, ~1 uA) until time t, or until the button is pressed.
static void sleep_until(uint32_t t) {
	int32_t ms = (int32_t)(t - update_now());
	if (ms <= 0) return;
	if (ms < 3) { Delay_Ms(ms); return; }
	LowPowerSleep(ms_to_ticks(ms), RAM_PLAN);
}
static void wait_ms(uint32_t ms) { uint32_t t = update_now() + ms; while (!due(update_now(), t)) sleep_until(t); }
static void flash(int n, int on, int off) { while (n--) { led(1); wait_ms(on); led(0); wait_ms(off); } }

static uint32_t rnd(void) { rng ^= rng << 13; rng ^= rng >> 17; rng ^= rng << 5; return rng; }

// ---- radio
static void send(uint8_t kind, uint16_t to) {
	msg_t *m = (msg_t *)txbuf;
	*m = (msg_t){ .hdr = 0x02, .family = FAMILY_ID, .from = my_id, .to = to, .kind = kind };
	iSLERTX(RADIO_AA, txbuf, sizeof(msg_t), RADIO_CH, PHY_1M);
}
// Returns 1 and fills *m if a valid family message is waiting.
static int receive(msg_t *m, int *rssi) {
	if (!rx_ready) return 0;
	rx_ready = 0;
	const uint8_t *f = (const uint8_t *)LLE_BUF;
	if (f[1] != sizeof(msg_t) - 2 || !iSLERCRCOK()) return 0;
	*rssi = iSLERRSSI();
	memcpy(m, f, sizeof *m);
	return m->family == FAMILY_ID && m->from != my_id;
}
static void beacon(void) {
	msg_t m; int rssi;
	iSLERInit(TX_POWER);                // the radio needs a fresh set-up after every sleep
	send(MSG_BEACON, 0);
	iSLERRX(RADIO_AA, RADIO_CH, PHY_1M);
	uint32_t t0 = SysTick->CNTL;
	while (!rx_ready && SysTick->CNTL - t0 < Ticks_from_Us(REPLY_US));
	int ok = receive(&m, &rssi);
	iSLERStop();
	if (ok && m.kind == MSG_REPLY && m.to == my_id) heard(&heart, m.from, rssi, update_now());
}
static void listen(void) {
	msg_t m; int rssi, active; uint32_t next;
	iSLERInit(TX_POWER);
	iSLERRX(RADIO_AA, RADIO_CH, PHY_1M);
	uint32_t end = update_now() + LISTEN_MS;
	while (!due(update_now(), end) && !pressed) {
		if (rx_ready) {
			if (receive(&m, &rssi) && m.kind == MSG_BEACON && rssi >= RSSI_STAY) {
				send(MSG_REPLY, m.from);
				heard(&heart, m.from, rssi, update_now());
			}
			iSLERRX(RADIO_AA, RADIO_CH, PHY_1M);
		}
		led(heart_step(&heart, update_now(), &next, &active));   // keep beating while listening
		uint32_t t = active && (int32_t)(next - end) < 0 ? next : end;
		int32_t ms = (int32_t)(t - update_now());
		if (!rx_ready && ms >= 3) LowPowerIdle(ms_to_ticks(ms));  // core stops, radio keeps going
	}
	iSLERStop();
	calibrate_lsi();
}

// ---- button: tap = show one beat plus one short flash per heart nearby; hold = off / on
static int button_held(void) {
	uint32_t t = update_now() + HOLD_MS;
	while (R32_PA_PIN & BTN_BIT) { if (due(update_now(), t)) return 1; wait_ms(20); }
	return 0;
}
static void wait_release(void) { while (R32_PA_PIN & BTN_BIT) wait_ms(20); wait_ms(30); }
static void hello(void) { flash(1, LUB_MS, GAP_MS); flash(1, DUB_MS, 500); }

static void power_off(void) {
	flash(3, 40, 120);
	wait_release();
	do {
		wait_release();
		arm_button();
		// The RTC interrupt stays on: a leftover alarm must be cleared, or it would keep the chip awake.
		while (!pressed) LowPowerSleepWFI(RAM_PLAN);
	} while (!button_held());
	memset(&heart, 0, sizeof heart);
	hello();
	wait_release();
}

int main(void) {
	SystemInit();
	SYS_SAFE_ACCESS( R8_XT32M_TUNE = (R8_XT32M_TUNE & 0x0F) | (XTAL_CAP << 4); );
	// Unused pins: input with pull-up, so nothing floats. PA1 has a pull-down, PA7 drives the LED.
	R16_PIN_ALTERNATE &= ~RB_PIN_USB_EN;
	R32_PA_CLR = LED_BIT;
	R32_PA_PD_DRV = BTN_BIT;
	R32_PA_PU = 0xFFF & ~(BTN_BIT | LED_BIT);
	R32_PA_DIR = LED_BIT;
	R32_PA_SET = BTN_BIT;               // interrupt polarity: high level
	R16_PA_INT_MODE &= ~BTN_BIT;

	LSIEnable();
	RTC_init();
	SleepInit();
	SYS_SAFE_ACCESS( R8_SLP_WAKE_CTRL |= RB_SLP_GPIO_WAKE; );
	Delay_Ms(5);
	last_raw = rtc_raw();
	calibrate_lsi();

	const uint8_t *mac = (const uint8_t *)ROM_CFG_MAC_ADDR;
	rng = 2166136261u;
	for (int i = 0; i < 6; i++) rng = (rng ^ mac[i]) * 16777619u;
	my_id = (uint16_t)(rng ^ (rng >> 16));
	if (!rng) rng = 1;

	hello();
	wait_release();
	arm_button();
	NVIC_EnableIRQ(GPIOA_IRQn);

	uint32_t next_beacon = update_now(), next_listen = next_beacon + 500;
	for (;;) {
		uint32_t next; int active;
		if (pressed) {
			if (button_held()) {
				power_off();
				next_beacon = next_listen = update_now();
			} else {
				led(0); wait_ms(150);
				hello();
				flash(people_near(&heart), 30, 220);
			}
			arm_button();
		}
		if (due(update_now(), next_beacon)) {
			beacon();
			next_beacon = now_ms + BEACON_MS + rnd() % BEACON_JITTER_MS;
		}
		if (due(update_now(), next_listen)) {
			listen();
			next_listen = now_ms + LISTEN_EVERY_MS - 4000 + rnd() % 8000;
		}
		led(heart_step(&heart, update_now(), &next, &active));
		uint32_t t = next_beacon;
		if ((int32_t)(next_listen - t) < 0) t = next_listen;
		if (active && (int32_t)(next - t) < 0) t = next;
		if (!pressed) sleep_until(t);
	}
}
