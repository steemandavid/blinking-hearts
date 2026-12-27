// Behaviour without any hardware access, so it can be tested on a PC (test_logic.c).
#pragma once
#include <stdint.h>
#include "config.h"
#define MAX_PEOPLE 8
typedef struct { uint16_t id; uint8_t used, near; uint32_t last; } person_t;
typedef struct {
	person_t p[MAX_PEOPLE];
	uint8_t excited, step;       // step: 0 = waiting for next beat, 1 = lub, 2 = gap, 3 = dub
	uint32_t excited_until, beat_at;
} heart_t;

static inline int due(uint32_t now, uint32_t t) { return (int32_t)(now - t) >= 0; }

static int people_near(const heart_t *h) {
	int n = 0;
	for (int i = 0; i < MAX_PEOPLE; i++) n += h->p[i].used && h->p[i].near;
	return n;
}

// Start one heartbeat now, unless one is being shown.
static void beat_now(heart_t *h, uint32_t now) { if (!h->step) h->beat_at = now; }

// We heard another heart. Returns 1 if this is an arrival.
static int heard(heart_t *h, uint16_t id, int rssi, uint32_t now) {
	person_t *s = 0;
	for (int i = 0; i < MAX_PEOPLE; i++) if (h->p[i].used && h->p[i].id == id) s = &h->p[i];
	if (s && s->near) {
		if (rssi >= RSSI_STAY) s->last = now;
		return 0;
	}
	if (rssi < RSSI_ARRIVE) return 0;
	for (int i = 0; !s && i < MAX_PEOPLE; i++) if (!h->p[i].used) s = &h->p[i];
	if (!s) return 0;
	*s = (person_t){ .id = id, .used = 1, .near = 1, .last = now };
	h->excited = 1;
	h->excited_until = now + EXCITED_MS;
	beat_now(h, now);
	return 1;
}

// Advance the heartbeat. Returns the LED state; *next is when to call again (valid if return value of active is 1).
static int heart_step(heart_t *h, uint32_t now, uint32_t *next, int *active) {
	for (int i = 0; i < MAX_PEOPLE; i++)
		if (h->p[i].used && due(now, h->p[i].last + GONE_MS)) h->p[i].used = 0;
	if (h->excited && due(now, h->excited_until)) h->excited = 0;
	if (!h->step && !people_near(h)) h->beat_at = 0;     // everybody left: cancel the planned beat
	while (h->step || people_near(h)) {
		if (!h->beat_at) h->beat_at = now;
		if (!due(now, h->beat_at)) { *next = h->beat_at; *active = 1; return h->step == 1 || h->step == 3; }
		// beat_at reached: move to the next part of the beat
		uint32_t len;
		switch (h->step) {
		case 0:  h->step = 1; len = LUB_MS; break;
		case 1:  h->step = 2; len = GAP_MS; break;
		case 2:  h->step = 3; len = DUB_MS; break;
		default: h->step = 0;
			if (!people_near(h)) { h->beat_at = 0; *active = 0; return 0; }
			len = (h->excited ? BEAT_MS : CALM_BEAT_MS) - LUB_MS - GAP_MS - DUB_MS;
		}
		h->beat_at = now + len;
		if (!h->beat_at) h->beat_at = 1;
	}
	*active = 0;
	return 0;
}
