#!/usr/bin/env python3
"""Radio schedule trade-off for the blinking hearts.

Two hearts meet when one of them listens while the other sends a beacon. The
listener answers at once, so both hearts know after a single hit.
Supply currents: CH572 datasheet V1.0 tables 19-2..19-4. Durations marked (est)
are estimates that must be checked with a current meter on the first board.
"""
import random

RX, TX0, CPU, IDLE = 7.1, 10.6, 3.3, 1.7      # mA (radio at 0 dBm; CPU at 16 MHz)
SLEEP = 1.1                                   # uA, RAM + RTC on
START, TUNE = 0.5, 0.3                        # ms (est): crystal start, radio calibration
PKT, REPLY = 0.15, 0.5                        # ms: packet on air, reply window (est)
CELL = 200.0                                  # mAh usable from a CR2032 (est)

E_BEACON = START*1.5 + TUNE*(CPU+3) + PKT*(TX0+CPU) + REPLY*(RX+CPU)      # uC

def average(tb, s, margin=1.1):
    """uA for one beacon every tb seconds and one listening window every s seconds."""
    return E_BEACON/tb + (RX+IDLE)*1000*tb*margin/s + SLEEP

def latency(tb, s, n=4000, margin=1.1):
    """Simulate the time until two hearts with random phases find each other."""
    out = []
    for _ in range(n):
        pb = [random.uniform(0, tb) for _ in range(2)]
        ps = [random.uniform(0, s) for _ in range(2)]
        best = 1e9
        for me in (0, 1):
            t = ps[me]
            while t < best:
                k = -(-(t - pb[1-me])//tb)
                hit = pb[1-me] + k*tb
                if hit <= t + tb*margin: best = min(best, hit)
                t += s*random.uniform(.95, 1.05)
        out.append(best)
    out.sort()
    return sum(out)/n, out[int(.95*n)]

if __name__ == '__main__':
    random.seed(1)
    print(f'one beacon: {E_BEACON:.1f} uC')
    print('beacon  listen   average   24h/day  10h/day   meet avg  95%')
    for tb, s in [(.25,20),(1,20),(2,60),(.25,60),(.3,90),(.4,90),(.3,120),(.4,180)]:
        i = average(tb, s); a, p = latency(tb, s)
        d = CELL*1000/i/24
        print(f'{tb:5.2f}s  {s:4d}s  {i:6.0f} uA  {d:5.0f} d   {d*2.4:5.0f} d   {a:5.0f} s  {p:4.0f} s')
