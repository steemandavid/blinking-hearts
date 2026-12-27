#!/usr/bin/env python3
"""Cut-gem front in real PCB layers, to scale. Does not touch the board files.
Styles: W white print, H dense / h sparse white hatching, M metal, m metal stripes,
        B mask over copper (bright), D mask without copper (dark), F bare board."""
import os, cairosvg
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
from front_proposals import H, CY, area, line, d, R, SILK, FR4, box
G=-10.6; OUT=R+'/docs/gem-proposals/'
P=dict(C=(0,-13),T1=(5.2,-17.4),T2=(11,-19),T3=(17.4,-16.2),T4=(20.5,G),G0=(0,G),G1=(6.2,G),G2=(13.4,G),
 S1=(19.2,-2.2),S2=(14.3,6.2),S3=(7.6,13.6),E=(0,20.9),I0=(0,-5.6),I1=(6.2,-4.2),I2=(7.4,2),I3=(4.2,7.4),I4=(0,9.8))
FAC=dict(c1='C T1 G1',c2='C G1 G0',c3='T1 T2 G1',c4='T2 G2 G1',c5='T2 T3 G2',c6='T3 T4 G2',
 p1='G0 G1 I0',p2='G1 I1 I0',p3='G1 G2 I1',p4='G2 T4 S1',p5='G2 S1 I1',p6='S1 I2 I1',p7='S1 S2 I2',p8='S2 I3 I2',p9='S2 S3 I3',p10='S3 I4 I3',p11='S3 E I4')
def poly(k,s): return Polygon([(s*P[v][0],P[v][1]) for v in FAC[k].split()])
def hatch(g,step,w,s,slope=1):
    x0,y0,x1,y1=g.bounds; h=y1-y0; out=[]; k=x0-h
    while k<x1+h:
        out.append(LineString([(k,y1),(k+h,y0)] if s*slope>0 else [(k,y0),(k+h,y1)]).buffer(w/2).intersection(g)); k+=step
    return unary_union(out)
PAL={'red':('#c9181f','#8f0d13'),'black':('#26262b','#0e0e10')}
def gem(left,right,mask,metal,edge,center='B'):
    hi,lo=PAL[mask]; dark=[]; top=''
    for s,st in ((-1,left),(1,right)):
        for k in FAC:
            c=st[k]; f=poly(k,s); g=f.buffer(-.32,join_style=2)
            assert not(k[0]=='c' and c in 'MmB'),k            # antenna area: no copper
            assert not(c in 'DF' and k in('p1','p2','p3','p5')),k   # ground plane under chip and crystal stays whole
            if c in 'DF': dark.append(f)
            if c=='F': top+=area(g,FR4)
            if c=='W': top+=area(g,SILK)
            if c=='H': top+=area(hatch(g,.62,.3,s),SILK)
            if c=='h': top+=area(hatch(g,1.05,.2,s),SILK)
            if c=='M': top+=area(g,f'url(#{metal})')
            if c=='m': top+=area(hatch(g,1.0,.5,s,-1),f'url(#{metal})')
    cu=H.buffer(-.35).intersection(box(-30,G,30,30)).difference(unary_union(dark)) if dark else H.buffer(-.35).intersection(box(-30,G,30,30))
    E=set()
    for s in(-1,1):
        for v in FAC.values():
            v=v.split()
            for a,b in zip(v,v[1:]+v[:1]):
                p,q=sorted([(s*P[a][0],P[a][1]),(s*P[b][0],P[b][1])]); E.add((p,q))
    e=''
    for p,q in E:
        metal_ok=min(p[1],q[1])>=G and not(p[1]==q[1]==G)
        c=f'url(#{metal})' if edge=='metal' and metal_ok else SILK
        # stroke gradients vanish on straight lines, so draw edges as filled shapes
        e+=area(LineString([p,q]).buffer(.15),c)
    led=f'<circle cx="0" cy="{CY}" r="7" fill="url(#glow)"/><rect x="-2.35" y="{CY-.85}" width="1.3" height="1.7" fill="#cfd3d6"/><rect x="1.05" y="{CY-.85}" width="1.3" height="1.7" fill="#cfd3d6"/><rect x="-1.6" y="{CY-.8}" width="3.2" height="1.6" fill="#f6efe2"/><rect x="-1.05" y="{CY-.7}" width="2.1" height="1.4" rx=".3" fill="#ff4a3a"/><circle cx="0" cy="{CY}" r=".45" fill="#fff0e8"/>'
    return area(H,lo)+area(cu,hi)+top+e+led
def st(s): return dict(zip(FAC,s.replace(' ','')))
#            crown   pavilion p1..p11
sym   =st('hDhDHD   BmBMBmDBMBm')
gold  =st('DhDhDh   BMBmBMDmBMB')
lightL=st('WHWHWH   HmWMmMBmMBm')
lightR=st('hDhDDD   BBhBBBDBDDD')
relief=st('DhDDhD   BBBDBBDBDBD')
alll  =st('FDhFDW   BMhMBmFBMDW')
V=[('Silver facets','red','tin','silk',sym,sym,'Even, classic. White print on the crown, silver below.'),
   ('Gold facets','red','au','metal',gold,gold,'Gold edges and facets. Gold finish costs more.'),
   ('Side light','red','tin','silk',lightL,lightR,'Light from the left: white, silver, red, dark red.'),
   ('Tone on tone','red','tin','metal',relief,relief,'Two reds from the copper pattern, silver edges only.'),
   ('All layers','red','tin','silk',alll,alll,'Adds bare board (amber) facets to everything else.'),
   ('Black and gold','black','au','metal',gold,gold,'Same as 2 on black. The LED stands out most.')]
defs=f'''<defs><radialGradient id="glow"><stop offset="0" stop-color="#ff5a48" stop-opacity=".95"/><stop offset=".35" stop-color="#ff3a30" stop-opacity=".45"/><stop offset="1" stop-color="#ff3a30" stop-opacity="0"/></radialGradient>
<linearGradient id="tin" gradientUnits="userSpaceOnUse" x1="-20" y1="-12" x2="20" y2="20"><stop offset="0" stop-color="#eef1f3"/><stop offset=".3" stop-color="#b4babf"/><stop offset=".55" stop-color="#e6eaec"/><stop offset=".8" stop-color="#a9afb4"/><stop offset="1" stop-color="#dfe3e6"/></linearGradient>
<linearGradient id="au" gradientUnits="userSpaceOnUse" x1="-20" y1="-12" x2="20" y2="20"><stop offset="0" stop-color="#f6dc92"/><stop offset=".3" stop-color="#d2a54a"/><stop offset=".55" stop-color="#f3d686"/><stop offset=".8" stop-color="#c4953c"/><stop offset="1" stop-color="#ecc974"/></linearGradient></defs>'''
if __name__=='__main__':
    inside=H.buffer(-.9); bad=[k for k,p in P.items() if not inside.covers(LineString([p,(p[0]*.999,p[1])]))]; print('points too close to the edge:',bad)
    cells=''
    for i,(n,m,me,e,l,r,t) in enumerate(V):
        g=gem(l,r,m,me,e)
        cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-25 -23.5 50 50">{defs}<rect x="-25" y="-23.5" width="50" height="50" fill="#ece8e1"/>{g}</svg>'.encode(),write_to=f'{OUT}{i+1}-{n.lower().replace(" ","-")}.png',output_width=1200)
        cells+=f'<g transform="translate({31+(i%3)*60},{24+(i//3)*58})">{g}<text y="28.2" font-family="DejaVu Sans" font-size="2.9" text-anchor="middle" fill="#222">{i+1}. {n}</text><text y="31.8" font-family="DejaVu Sans" font-size="1.75" text-anchor="middle" fill="#555">{t}</text></g>'
    cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 182 117">{defs}<rect width="182" height="117" fill="#ece8e1"/>{cells}</svg>'.encode(),write_to=OUT+'overview.png',output_width=2184)
