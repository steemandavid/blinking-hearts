#!/usr/bin/env python3
"""Generate blinking-heart.kicad_pcb. Component side = F.Cu (worn against the body), face = B side."""
import os, math, pcbnew
from shapely.geometry import Polygon, LineString, Point, box
from design import *
import gem
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+'/blinking-heart.kicad_pcb'
OX,OY=100,100
V=lambda x,y: pcbnew.VECTOR2I_MM(float(OX+x),float(OY+y)); MM=pcbnew.FromMM
F,B=pcbnew.F_Cu,pcbnew.B_Cu
b=pcbnew.NewBoard(OUT)
ds=b.GetDesignSettings(); ds.SetBoardThickness(MM(1.6)); ds.m_CopperEdgeClearance=MM(.2); ds.m_TrackMinWidth=MM(.127)
ds.m_MinClearance=MM(.127); ds.m_ViasMinSize=MM(.45); ds.m_MinThroughDrill=MM(.3); ds.m_HoleClearance=MM(.2)
ds.m_SolderMaskMinWidth=0
nc=b.GetAllNetClasses()['Default']; nc.SetClearance(MM(.15)); nc.SetTrackWidth(MM(.2)); nc.SetViaDiameter(MM(.6)); nc.SetViaDrill(MM(.3))
nets={}
for n in NETS:
    nets[n]=pcbnew.NETINFO_ITEM(b,n); b.Add(nets[n])

def load(fp):
    lib,name=fp.split(':')
    return pcbnew.FootprintLoad(HERE+'/lib/hearts.pretty' if lib=='hearts' else f'/usr/share/kicad/footprints/{lib}.pretty',name)
ROOT=uid('root')
for ref,(val,fp,lcsc,(x,y,rot),pins) in PARTS.items():
    f=load(fp); f.SetFPID(pcbnew.LIB_ID(*fp.split(':'))); f.SetReference(ref); f.SetValue(val)
    f.SetPosition(V(x,y)); f.SetOrientationDegrees(rot)
    f.SetPath(pcbnew.KIID_PATH('/'+uid(ref)))
    f.SetField('LCSC',lcsc)
    for fld in f.GetFields():
        if fld.GetName() not in ('Reference',): fld.SetVisible(False)
        fld.SetLayer(pcbnew.F_Fab)
    for name in ('LCSC Part','LCSC Part #'):
        if f.HasField(name): f.RemoveField(name) if hasattr(f,'RemoveField') else None
    for p in f.Pads():
        n=pins.get(p.GetNumber())
        if n: p.SetNet(nets[n])
        elif p.GetNumber():
            nm=f"unconnected-({ref}-{PINNAMES[ref][p.GetNumber()].replace("/","{{slash}}")}-Pad{p.GetNumber()})"
            nets[nm]=pcbnew.NETINFO_ITEM(b,nm); b.Add(nets[nm]); p.SetNet(nets[nm])
        if n=='GND' and ref in('U1','AE1','BT1','Y1'): p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL if ref!='BT1' else pcbnew.ZONE_CONNECTION_THERMAL)
    if ref=='BT1':
        for g in list(f.GraphicalItems()):
            if g.GetClass()=='PCB_TEXT' and g.GetLayer()==pcbnew.F_SilkS: f.Remove(g)
    b.Add(f)
    if ref in('D1','J1'):         # front side; LED anode towards +x, programming pads as drawn
        f.Flip(f.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        px=lambda n: [p for p in f.Pads() if p.GetNumber()==n][0].GetPosition().x-f.GetPosition().x
        if ref=='J1': assert abs(px('1')-MM(4.2))<10 and abs(px('2')+MM(6.2))<10
        elif [p for p in f.Pads() if p.GetNumber()=='2'][0].GetPosition().x<f.GetPosition().x: f.SetOrientationDegrees(f.GetOrientationDegrees()+180)
        for fld in f.GetFields(): fld.SetLayer(pcbnew.B_Fab)
        f.SetExcludedFromPosFiles(True)

tracks=[]                      # for the via checker
def tr(net,pts,w=.2,layer=F):
    for a,c in zip(pts,pts[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(MM(w)); t.SetLayer(layer); t.SetNet(nets[net]); b.Add(t)
    if net!='GND': tracks.append(LineString(pts).buffer(w/2))
def via(net,x,y):
    v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(MM(.6)); v.SetDrill(MM(.3)); v.SetNet(nets[net]); b.Add(v)
    if net!='GND': tracks.append(Point(x,y).buffer(.3))
# --- RF and crystal
tr('ANT',[(-6.6,-10.9),(-6.6,-9.3)],.7); tr('ANT',[(-6.6,-9.3),(-6.6,-8.1)],.2)
tr('XI',[(-5.8,-8.1),(-5.8,-9.2),(-5.2,-9.8),(-2.85,-9.8)],.15)
tr('XO',[(-5.4,-8.1),(-5.4,-8.5),(-5.2,-8.7),(-1.6,-8.7),(-1.15,-8.25),(-1.15,-7.6)],.15)
# --- supply
for y in (-7.4,-7.0,-6.6): tr('VBAT',[(-7.3,y),(-7.95,y)],.2)
tr('VBAT',[(-7.95,-7.4),(-7.95,-6.6)],.3)
tr('VBAT',[(-7.95,-7.0),(-12.4,-7.0),(-13.6,-5.8),(-13.6,3.6)],.5)
tr('VBAT',[(-12,6.07),(-4.99,6.07)],.3); via('VBAT',-4.99,6.07); tr('VBAT',[(-4.99,6.07),(-4.2,7.4)],.3,B)
tr('VBAT',[(-14.5,3.6),(-12,6.1),(-12,7.73),(-6.48,13.25)],.3)
# --- USB / programming, button
tr('USB_DM',[(-6.6,-5.1),(-6.6,-2.79),(-6.49,-2.68)]); via('USB_DM',-6.49,-2.68); tr('USB_DM',[(-6.49,-2.68),(-6.2,-4.2)],.2,B)
tr('BTN_DP',[(-6.2,-5.1),(-6.2,-4.1),(-1.1,1.0),(-1.1,16.35),(-.5,16.95),(3,16.95)])
tr('BTN_DP',[(-1.1,5),(3.92,5),(4.99,6.07)]); via('BTN_DP',4.99,6.07); tr('BTN_DP',[(4.99,6.07),(4.2,7.4)],.2,B)
tr('SW',[(-5.52,13.25),(-3,13.25)])
# --- LED
tr('LED',[(-4.3,-5.8),(.02,-5.8)])
tr('LED_A',[(.98,-5.8),(2.75,-4.03),(2.75,1)]); via('LED_A',2.75,1); tr('LED_A',[(2.75,1),(1.49,1)],.3,B)

H=Polygon(heart())
def poly(layer,pts,fill,w=0.,closed=True):
    s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_POLY); s.SetPolyPoints([V(*p) for p in pts]); s.SetLayer(layer); s.SetFilled(fill); s.SetWidth(MM(w)); b.Add(s)
poly(pcbnew.Edge_Cuts,heart(),False,.1)
# front artwork: exposed metal (always ground) and copper-free facets
for g in gem.metal: poly(pcbnew.B_Mask,list(g.exterior.coords)[:-1],True)
for g in getattr(gem.nocopper,'geoms',[gem.nocopper]):
    k=pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetLayer(B); k.SetDoNotAllowZoneFills(True); k.SetDoNotAllowTracks(False); k.SetDoNotAllowVias(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
    k.AddPolygon(pcbnew.VECTOR_VECTOR2I([V(*p) for p in g.exterior.coords[:-1]])); b.Add(k)
for l in (F,B):
    z=pcbnew.ZONE(b); z.SetLayer(l); z.SetNet(nets['GND']); z.SetLocalClearance(MM(.2)); z.SetMinThickness(MM(.2))
    z.SetThermalReliefGap(MM(.25)); z.SetThermalReliefSpokeWidth(MM(.3)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.AddPolygon(pcbnew.VECTOR_VECTOR2I([V(*p) for p in H.buffer(-.35).intersection(box(-30,GROUND_TOP,30,30)).exterior.coords[:-1]]))
    b.Add(z)
# --- ground vias: thermal/RF ones by hand, the rest on a grid where free
fixed=[(-5.8+dx,-6.6+dy) for dx in(-.5,.5) for dy in(-.5,.5)]+[(-7.5,-10.1),(-7.5,-9.0),(-4.2,-10.35),(-8.9,-5.4),(-10.1,-5.4),(-11.3,-5.4)]
for x,y in fixed: via('GND',x,y)
keep=list(tracks); vias=[Point(p) for p in fixed]
for f in b.GetFootprints():
    for p in f.Pads():
        bb=p.GetBoundingBox(); keep.append(box(*[pcbnew.ToMM(v) for v in (bb.GetLeft()-MM(OX),bb.GetTop()-MM(OY),bb.GetRight()-MM(OX),bb.GetBottom()-MM(OY))]))
art=gem.nocopper.union(gem.metal_facets).buffer(.35)     # no via dots in dark or metal facets
area=H.buffer(-1.0)
rim=[H.buffer(-1.1).exterior.interpolate(i*3.2) for i in range(40)]
keep.append(box(-3.4,18.2,3.4,19.9))   # text
grid=[Point(-20+i*2.5,-10.15) for i in range(17)]
for q in rim+grid:
    if q.y<GROUND_TOP+.35 or not H.buffer(-.75).contains(q): continue
    if art.contains(q): continue
    if any(k.distance(q)<.55 for k in keep) or any(v.distance(q)<1.8 for v in vias): continue
    vias.append(q); via('GND',q.x,q.y)
# --- silkscreen
def text(s,x,y,h=1.,layer=pcbnew.F_SilkS,w=.15):
    t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x,y)); t.SetTextSize(pcbnew.VECTOR2I_MM(h,h)); t.SetTextThickness(MM(w)); t.SetLayer(layer); t.SetMirrored(layer==pcbnew.B_SilkS); b.Add(t)
text('+',-17.3,.9,1.6,w=.25); text('-',17.3,.9,1.6,w=.25)
text('HOLD 2s',0,19.05,.8)
def seg(a,c,w):
    s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetWidth(MM(w)); s.SetLayer(pcbnew.B_SilkS); b.Add(s)
for a,c in sorted(gem.edges):
    g=LineString([a,c]).difference(gem.CLEAR)
    for q in getattr(g,'geoms',[g]):
        if q.length>.3: seg(q.coords[0],q.coords[-1],.3)
for g in gem.silk: poly(pcbnew.B_SilkS,list(g.exterior.coords)[:-1],True)
seg((-2.75,.3),(-2.75,1.7),.25)      # cathode mark
# David above, a bare metal heart around the LED, Elke below
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely import affinity
from shapely.ops import unary_union
FONT=FontProperties(fname='/usr/share/fonts/truetype/quicksand/Quicksand-Bold.ttf')
def word(s,size):
    g=Polygon()
    for q in TextPath((0,0),s,size=size,prop=FONT).to_polygons():
        if len(q)>3: g=g.symmetric_difference(Polygon(q).buffer(0))
    return affinity.scale(g,1,-1,origin=(0,0))          # front view, y down, baseline at 0
def shape(layer,g):                                     # front view -> KiCad, holes kept
    for q in getattr(g,'geoms',[g]):
        sp=pcbnew.SHAPE_POLY_SET(); sp.NewOutline()
        for x,y in q.exterior.coords[:-1]: sp.Append(V(-x,y))
        for h in q.interiors:
            sp.NewHole()
            for x,y in h.coords[:-1]: sp.Append(V(-x,y),-1,sp.HoleCount(0)-1)
        sp.Fracture()
        s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_POLY); s.SetPolyShape(sp); s.SetLayer(layer); s.SetFilled(True); s.SetWidth(0); b.Add(s)
def centred(g,base): return affinity.translate(g,-(g.bounds[0]+g.bounds[2])/2,base)
L,R=centred(word('David',2.4),-2.55),centred(word('Elke',2.45),8.05)
hp=Polygon(heart()); k=7.85/(hp.bounds[3]-hp.bounds[1]); hp=affinity.scale(hp,k,k,origin=(0,0)); hp=affinity.translate(hp,0,-2.05-hp.bounds[1])
inner=hp.buffer(-.5)
need=unary_union([box(-2.25,.1,2.25,1.9),Point(-2.75,1).buffer(.52),box(2.62,.17,2.88,1.83)])   # pads, via with clearance, cathode mark
print('free inside heart',round(need.distance(inner.exterior),2)); assert inner.contains(need)
hp=hp.difference(inner)
table=Polygon([(s*gem.P[v][0],gem.P[v][1]) for s,vs in ((1,('I0','I1','I2','I3','I4')),(-1,('I3','I2','I1'))) for v in vs])
allt=unary_union([L,hp,R]); print('names',[round(v,2) for v in allt.bounds],'to facet edge',round(allt.distance(table.exterior),2))
assert table.buffer(-.4).contains(allt)
shape(pcbnew.B_SilkS,L); shape(pcbnew.B_SilkS,R); shape(pcbnew.B_Mask,hp)
# back: solid 10 x 2 mm block, JLCPCB's marker for "Number only, specify position"
poly(pcbnew.F_SilkS,[(5.5,-15.5),(15.5,-15.5),(15.5,-13.5),(5.5,-13.5)],True)
for f in b.GetFootprints():
    f.Reference().SetLayer(pcbnew.B_Fab if f.IsFlipped() else pcbnew.F_Fab)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(OUT,b)
s=open(OUT).read()
if '(stackup' not in s:
    s=s.replace('(setup','''(setup
		(stackup
			(layer "F.SilkS" (type "Top Silk Screen") (color "White"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (color "Red") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "core") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (color "Red") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))
			(copper_finish "HAL lead-free")
			(dielectric_constraints no)
		)''',1)
    open(OUT,'w').write(s)
print('unconnected',b.GetConnectivity().GetUnconnectedCount(True),'vias',len(vias))
