"""Single source of truth for parts, nets and outline (used by build_sch.py and build_pcb.py)."""
import uuid
from shapely.geometry import Polygon
NS = uuid.UUID('6f1c1f6e-0c5e-4b7e-9a55-0a5b1ea27000')
def uid(s): return str(uuid.uuid5(NS, s))

# ref: value, footprint, LCSC, (x, y, rotation), {pin: net}
P0402C, P0402R = 'Capacitor_SMD:C_0402_1005Metric', 'Resistor_SMD:R_0402_1005Metric'
PARTS = {
 'U1': ('CH572D', 'hearts:CH572D_QFN20', 'C46597863', (-5.8,-6.6,-90),
   {'5':'ANT','3':'XI','2':'XO','6':'VBAT','7':'VBAT','8':'VBAT','11':'USB_DM','12':'BTN_DP','16':'LED','21':'GND'}),
 'Y1': ('32MHz 12pF', 'hearts:CRYSTAL-SMD_4P-L3.2-W2.5-BL', 'C9009', (-2.0,-8.7,-90), {'1':'XI','2':'GND','3':'XO','4':'GND'}),
 'C1': ('100nF', P0402C, 'C1525',  (-8.9,-6.52,-90), {'1':'VBAT','2':'GND'}),
 'C2': ('10uF',  P0402C, 'C15525', (-10.1,-6.52,-90), {'1':'VBAT','2':'GND'}),
 'C3': ('10uF',  P0402C, 'C15525', (-11.3,-6.52,-90), {'1':'VBAT','2':'GND'}),
 'R1': ('5.1k',  P0402R, 'C25905', (-6.0,13.25,0), {'1':'VBAT','2':'SW'}),
 'R2': ('330R',  P0402R, 'C25104', (0.5,-5.8,0), {'1':'LED','2':'LED_A'}),
 # hand-soldered on the front: listed in HAND, so it stays out of the JLCPCB assembly files
 'D1': ('MHT150URCT red', 'hearts:LED_1206_Front', 'C2764893', (0,1,0), {'1':'GND','2':'LED_A'}),
 'SW1':('TS-1187A', 'hearts:TS-1187A', 'C318884', (0,15.1,0), {'1':'SW','4':'BTN_DP'}),
 'BT1':('CR2032 holder', 'hearts:BAT-SMD_XDCR-2032-603', 'C7498148', (0,3.6,0), {'1':'VBAT','2':'GND'}),
 'J1': ('PROG', 'hearts:PROG_Prongs_Front', '', (0,0,0), {'1':'BTN_DP','2':'USB_DM','3':'VBAT','4':'GND'}),
 'AE1':('ANT', 'hearts:ANT_WCH_2.4GHz_1.6mmFR4', '', (-6.6,-10.9,0), {'1':'ANT','2':'GND'}),
}
NETS = ['GND','VBAT','ANT','XI','XO','USB_DM','BTN_DP','LED','LED_A','SW']

def _bez(p, n=24):
    out=[]
    for i in range(n+1):
        t=i/n; u=1-t
        out.append(tuple(u**3*p[0][k]+3*u*u*t*p[1][k]+3*u*t*t*p[2][k]+t**3*p[3][k] for k in (0,1)))
    return out
def heart():
    r=[((0,-12.5),(1.5,-17.5),(5.5,-20.5),(11,-20.5)),((11,-20.5),(17.5,-20.5),(22,-16),(22,-9)),((22,-9),(22,2),(12.5,11.5),(0,23))]
    pts=[]
    for s in r: pts += _bez(s)[1:]
    right=[(0,-12.5)]+pts
    p=Polygon(right+[(-x,y) for x,y in reversed(pts[:-1])])
    p=p.buffer(1.0,quad_segs=12).buffer(-1.0,quad_segs=12)     # cleft: radius a router bit can cut
    p=p.buffer(-.8,quad_segs=12).buffer(.8,quad_segs=12)       # tip: no sharp point
    return [(round(x,4),round(y,4)) for x,y in p.simplify(.004).exterior.coords[:-1]]
GROUND_TOP = -10.6          # no copper pour above this line: antenna area

U1PINS={'1':'PA3','2':'XO','3':'XI','4':'NC','5':'ANT','6':'VDD33','7':'VIO33','8':'V5','9':'PA9','10':'PA8','11':'PA0/UDM/SWDIO','12':'PA1/UDP/BOOT',
 '13':'PA4','14':'PA5','15':'PA6','16':'PA7/PWM1','17':'PA10','18':'PA11','19':'NC','20':'PA2','21':'GND'}
PINNAMES={'U1':U1PINS,'SW1':{'1':'A','2':'A','3':'B','4':'B'}}

HAND={'D1'}      # soldered by hand, not by JLCPCB
