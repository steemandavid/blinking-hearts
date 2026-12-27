// Everything you may want to tune.
#pragma once

// hearts only react to hearts with the same number. Put your own random one in family.h (not in git):
//   #define FAMILY_ID 0x........u
#if __has_include("family.h")
#include "family.h"
#else
#define FAMILY_ID        0x12345678u  // example, do not use
#endif

// Radio schedule. tools/power_model.py shows the effect on battery life.
#define BEACON_MS        300          // send a short "I am here" this often
#define BEACON_JITTER_MS 12           // random extra, so two hearts never stay in step and collide
#define LISTEN_EVERY_MS  90000        // listen this often ...
#define LISTEN_MS        345          // ... for a bit longer than one beacon interval
#define REPLY_US         600          // after a beacon, wait this long for an answer

// Built-in load capacitors of the 32 MHz crystal: 6 + 2*n pF per pin, n = 0..7. The crystal wants 12 pF in total,
// so about 2 * (12 - 3 pF stray) = 18 pF per pin. The chip starts with 16 pF.
#define XTAL_CAP         6

#define TX_POWER         LL_TX_POWER_0_DBM   // lower = shorter range, e.g. LL_TX_POWER_MINUS_8_DBM

// "Close by", in dBm. Closer to 0 = nearer. Body, pocket and walls change this a lot.
#define RSSI_ARRIVE      (-78)        // stronger than this: someone has arrived
#define RSSI_STAY        (-88)        // stays "near" until weaker than this ...
#define GONE_MS          300000       // ... or not heard for 5 minutes

// Heartbeat
#define EXCITED_MS       180000       // full heartbeat after an arrival
#define BEAT_MS          1000         // 60 beats per minute
#define CALM_BEAT_MS     30000        // afterwards one beat per 30 s while someone is near
#define LUB_MS           60
#define GAP_MS           130
#define DUB_MS           45

#define HOLD_MS          2000         // hold the button this long for on/off
