"""Front artwork "Side light": a cut gem made from the board's own layers. Coordinates as in KiCad (seen from the back)."""
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from design import GROUND_TOP as G
P=dict(C=(0,-13),T1=(5.2,-17.4),T2=(11,-19),T3=(17.4,-16.2),T4=(20.5,G),G0=(0,G),G1=(6.2,G),G2=(13.4,G),
 S1=(19.2,-2.2),S2=(14.3,6.2),S3=(7.6,13.6),E=(0,20.9),I0=(0,-5.6),I1=(6.2,-4.2),I2=(7.4,2),I3=(4.2,7.4),I4=(0,9.8))
FAC=dict(c1='C T1 G1',c2='C G1 G0',c3='T1 T2 G1',c4='T2 G2 G1',c5='T2 T3 G2',c6='T3 T4 G2',
 p1='G0 G1 I0',p2='G1 I1 I0',p3='G1 G2 I1',p4='G2 T4 S1',p5='G2 S1 I1',p6='S1 I2 I1',p7='S1 S2 I2',p8='S2 I3 I2',p9='S2 S3 I3',p10='S3 I4 I3',p11='S3 E I4')
# W white, H/h dense/sparse white hatching, M metal, m metal stripes, B mask over copper, D mask without copper
STYLE={ 1:dict(zip(FAC,'WHWHWH'+'HmWMmMBmMBm')),     # +x = left half seen from the front: lit side
       -1:dict(zip(FAC,'hDhDDD'+'BBhBBBDBDDD'))}     # -x = right half: shadow side
def _poly(k,s): return Polygon([(s*P[v][0],P[v][1]) for v in FAC[k].split()])
def _hatch(g,step,w,up):
    x0,y0,x1,y1=g.bounds; h=y1-y0; out=[]; k=x0-h
    while k<x1+h:
        out.append(LineString([(k,y1),(k+h,y0)] if up else [(k,y0),(k+h,y1)]).buffer(w/2,cap_style=2).intersection(g)); k+=step
    return [q for q in getattr(unary_union(out),'geoms',[unary_union(out)]) if q.area>.08]
PRONGS=[Point(s*P[v][0],P[v][1]) for s in(-1,1) for v in('I1','I3')]      # programming pads on the corners of the centre facet
CLEAR=unary_union([p.buffer(.95) for p in PRONGS])
VIAS=unary_union([Point(x,y).buffer(.65) for x,y in((4.99,6.07),(-4.99,6.07),(-6.49,-2.68))])     # signal vias of those pads: no bare metal there
def _clip(gs): return [q for g in gs for q in getattr(g.difference(CLEAR),'geoms',[g.difference(CLEAR)]) if q.area>.08]
silk,metal,nocopper,metal_facets=[],[],[],[]
for _s,_st in STYLE.items():
    for _k,_c in _st.items():
        _f=_poly(_k,_s); _g=_f.buffer(-.34,join_style=2)
        assert not(_k[0]=='c' and _c in 'MmB') and not(_c=='D' and _k in('p1','p2','p3','p5'))
        if _c=='W': silk.append(_g)
        if _c=='H': silk+=_hatch(_g,.75,.28,_s>0)
        if _c=='h': silk+=_hatch(_g,1.05,.2,_s>0)
        if _c=='M': metal.append(_g)
        if _c=='m': metal+=_hatch(_g,1.15,.5,_s<0)
        if _c in 'MmW': metal_facets.append(_f)
        if _c=='D' and _k[0]=='p': nocopper.append(_f)
edges=set()
for _s in (-1,1):
    for _v in FAC.values():
        _v=_v.split()
        for _a,_b in zip(_v,_v[1:]+_v[:1]): edges.add(tuple(sorted([(_s*P[_a][0],P[_a][1]),(_s*P[_b][0],P[_b][1])])))
silk,metal=_clip(silk),_clip(metal)
metal=[q for g in metal for q in getattr(g.difference(VIAS),'geoms',[g.difference(VIAS)]) if q.area>.08]
nocopper=unary_union(nocopper); metal_facets=unary_union(metal_facets)
