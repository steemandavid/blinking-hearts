#include <assert.h>
#include <stdio.h>
#include "logic.h"
static heart_t h; static uint32_t now = 0xFFFF0000u;   // start near the wrap-around on purpose
static int beats, last_led; static uint32_t on_ms;
static void run(uint32_t ms) {
	for (uint32_t end = now + ms; now != end; now++) {
		uint32_t n; int a, l = heart_step(&h, now, &n, &a);
		beats += l && !last_led; on_ms += l; last_led = l;
	}
}
int main(void) {
	run(60000);                       assert(beats == 0);                    // alone: dark
	assert(!heard(&h, 7, -95, now));  run(5000); assert(beats == 0);         // too far away
	assert(heard(&h, 7, -60, now));   run(1000); assert(beats == 2);         // lub-dub at once
	beats = 0; run(10000);            assert(beats == 20);                   // 60 bpm
	assert(!heard(&h, 7, -85, now));  assert(people_near(&h) == 1);          // weaker but still near
	run(EXCITED_MS); beats = 0; heard(&h, 7, -70, now);
	run(120000);                      assert(beats >= 6 && beats <= 10);     // calm: one beat per 30 s
	assert(heard(&h, 9, -70, now)); beats = 0; run(10000); assert(beats >= 18);  // a second person
	assert(people_near(&h) == 2);
	run(GONE_MS + 1000); beats = 0; run(120000); assert(beats == 0 && !people_near(&h)); // everybody left
	assert(heard(&h, 7, -60, now));                                          // and comes back
	for (int i = 0; i < 20; i++) heard(&h, 100 + i, -50, now);               // table overflow is harmless
	assert(people_near(&h) == MAX_PEOPLE);
	printf("all behaviour tests passed; LED on %d ms per beat\n", LUB_MS + DUB_MS);
	return 0;
}
