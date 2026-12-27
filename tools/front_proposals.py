#!/usr/bin/env python3
"""Draw front design proposals to scale (mm). Does not touch the board files."""
import os, sys, math, cairosvg
from shapely.geometry import Polygon, LineString, Point, box
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/hardware')
from design import heart, GROUND_TOP
H=Polygon(heart()); CY=1.0; OUT=R+'/docs/front-proposals/'
MASK={'red':('#c4161c','#a30f15'),'black':('#1d1d20','#121214'),'purple':('#4b2380','#3a1a66'),'white':('#f3f2ee','#e6e4dc')}   # over copper, over bare board
SILK='#fbfaf5'; TIN='#cfd3d6'; FR4='#c9b77a'
f=lambda v:f'{v:.3f}'
def d(g):
    if g.is_empty: return ''
    if hasattr(g,'geoms'): return ''.join(d(x) for x in g.geoms)
    if g.geom_type!='Polygon': return ''
    return ''.join('M'+'L'.join(f(x)+' '+f(y) for x,y in r.coords)+'Z' for r in [g.exterior,*g.interiors])
def area(g,c): return f'<path d="{d(g)}" fill="{c}" fill-rule="evenodd"/>'
def line(p,w,c): return f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def dot(x,y,r,c): return f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{c}"/>'
def sh(s,cy=CY,cx=0): return Polygon([(cx+x*s,cy+(y-.6)*s) for x,y in heart()])
def pol(r,a): a=math.radians(a); return r*math.sin(a),CY-r*math.cos(a)
def petal(r0,r1,w,a,c,out=None):
    (x0,y0),(x1,y1)=pol(r0,a),pol(r1,a); m=(r0+r1)/2
    def side(s):
        q=math.radians(a); px,py=pol(m,a); return px+s*w*math.cos(q),py+s*w*math.sin(q)
    (ax,ay),(bx,by)=side(1),side(-1)
    p=f'M{f(x0)} {f(y0)}Q{f(ax)} {f(ay)} {f(x1)} {f(y1)}Q{f(bx)} {f(by)} {f(x0)} {f(y0)}Z'
    return f'<path d="{p}" fill="{c}"/>' if out is None else line(p,out,c)
def mir(s): return s+f'<g transform="scale(-1,1)">{s}</g>'
def ring(off,w): return H.buffer(-off).difference(H.buffer(-off-w))
METAL=box(-30,GROUND_TOP+.4,30,30)

def p1():   # sunburst
    s=''
    for i in range(48):
        a=i*7.5; r0=4.2 if i%2 else 5.4; far=[pol(60,a-(1.15 if i%2 else .6)),pol(60,a+(1.15 if i%2 else .6))]
        ray=Polygon([pol(r0,a-.4),far[0],far[1],pol(r0,a+.4)]).intersection(H.buffer(-2.2)); s+=area(ray,SILK)
    return s+area(ring(.9,.45),SILK)
def p2():   # echo hearts
    s=''
    for k,w in ((.9,.95),(.76,.8),(.62,.65),(.48,.5),(.35,.38)): g=sh(k); s+=area(g.difference(g.buffer(-w)),SILK)
    return s
def p3():   # heartbeat through the LED
    b='M-19.2 1H-12.4C-11.6 1-11.4-.9-10.5-.9S-9.4 1-8.6 1H-7.9L-7.3 2.4L-6.3-6.2L-5.1 7L-4.4 1H-3.2'
    r='M3.2 1H8.6C9.6 1 9.8-1.4 11-1.4S12.4 1 13.4 1H19.2'
    g=sh(.2,1.0); return line(b,.55,SILK)+line(r,.55,SILK)+area(ring(1,.3),SILK)+area(g.buffer(.0).difference(g.buffer(-.4)),MASK['red'][0])
def p4():   # lace
    s=''; e=H.buffer(-2.7).exterior; n=44
    for i in range(n):
        q=e.interpolate((i+.5)/n,normalized=True); s+=area(Point(q.x,q.y).buffer(1.45).difference(Point(q.x,q.y).buffer(1.1)),SILK)+dot(q.x,q.y,.42,SILK)
    s+=area(ring(4.7,.35),SILK)+area(ring(5.5,.18),SILK)
    e=H.buffer(-7.0).exterior; n=34
    for i in range(n): q=e.interpolate((i+.5)/n,normalized=True); s+=dot(q.x,q.y,.33 if i%2 else .55,SILK)
    for i in range(12): s+=petal(3.4,7.2,1.7,i*30,SILK,.3)+dot(*pol(8.1,i*30+15),.3,SILK)
    return s
def leaf(x,y,a,l,w,c=SILK): return f'<path transform="translate({x} {y}) rotate({a})" d="M0 0Q{l/2} {-w} {l} 0Q{l/2} {w} 0 0Z" fill="{c}"/>'
def p5():   # folk flowers
    s=''.join(petal(2.9,7.0,2.1,i*45,SILK)+petal(3.6,5.6,.7,i*45,MASK['red'][0])+dot(*pol(6.6,i*45+22.5),.42,SILK) for i in range(8))
    h=line('M0 19.6C.2 15.5 .2 12 0 8.6',.45,SILK)
    h+=line('M.1 15.4C4.5 13.8 8 11 9.7 7',.4,SILK)+line('M9.7 7C13 5 15.8.5 15.6-4.2',.4,SILK)+line('M15.6-4.2C15.4-9 12-12.5 8-11.8C5.4-11.2 5-8.4 7-7.8',.4,SILK)
    for x,y,a,l,w in ((2.6,14.3,20,3.2,1.5),(5.3,12.4,-105,3,1.4),(7.4,10.2,15,3.4,1.5),(9.3,7.6,-150,2.8,1.3),(12.4,4.6,25,3.3,1.4),(14,2,-155,3.1,1.4),(15.4,-1.2,-20,3.2,1.4),(15.4,-6.4,-160,3,1.4),(14.2,-9.4,-35,3.4,1.5),(11.4,-11.6,-95,3.8,1.6),(8.2,-11.8,-130,3.4,1.5)): h+=leaf(x,y,a,l,w)
    for x,y in ((7,-7.8),(12.2,-6.6),(4.2,-12.2),(4.6,16.6)): h+=dot(x,y,.5,SILK)
    return s+f'<g transform="translate(0,.3) scale(.94)">{mir(h)}</g>'
def p6():   # circuit
    s=''; W=(H.buffer(-2.2))
    P=[[(0,-3),(0,-9.4)],[(1.5,-3),(1.5,-5),(5.6,-9.1)],[(3,-1.8),(5,-3.8),(9.4,-3.8),(13.4,-7.8)],[(3.4,-.4),(8.6,-.4),(10.6,-2.4),(17.2,-2.4)],[(3.4,1),(15.8,1)],[(3.4,2.4),(9,2.4),(11.2,4.6),(14,4.6)],[(3,3.8),(6.8,7.6),(10.2,7.6)],[(1.5,5),(1.5,7),(5.6,11.1)],[(0,5),(0,17.6)],[(1.5,8.8),(1.5,12.2),(3,13.7)]]
    for q in P:
        t='M'+'L'.join(f'{x} {y}' for x,y in q); x,y=q[-1]
        one=line(t,.5,TIN)+dot(x,y,.85,TIN)+dot(x,y,.38,MASK['black'][1]); s+=mir(one) if q[0][0] else one
    return s+area(ring(1.0,.4),SILK)
def p7():   # gem
    o=H.buffer(-1.5); c=(0,CY); inn=[(0,-5.2),(5.8,-6.4),(8.4,-1),(5.2,5.6),(0,9.2)]
    ex=[(0,-9),(5,-16.6),(11.5,-18.6),(18,-15),(20,-8.5),(17.6,.4),(11.5,9),(0,20.5)]
    L=[(0,0),(0,1),(1,1),(2,1),(3,1),(3,2),(4,2),(5,2),(5,3),(6,3),(6,4),(7,4)]; s=''
    lines=[(inn[i],inn[i+1]) for i in range(4)]+[(ex[a],inn[b]) for a,b in L]+[(ex[i],ex[i+1]) for i in range(7)]
    shade=[([ex[1],ex[2],inn[1]],.30),([ex[3],ex[4],inn[1]],.16),([ex[4],ex[5],inn[2]],.34),([ex[6],ex[7],inn[4]],.22),([ex[0],ex[1],inn[1],inn[0]],.12)]
    for t,op in shade:       # shading is printed as fine hatching
        g=Polygon(t); x0,y0,x1,y1=g.bounds; n=int(op*10)+0; step=.9 if op>.25 else 1.5; k=x0-(y1-y0)
        while k<x1:
            l=LineString([(k,y1),(k+(y1-y0),y0)]).buffer(.09).intersection(g.buffer(-.25)); s+=area(l,SILK); k+=step
    for a,b in lines: s+=line(f'M{a[0]} {a[1]}L{b[0]} {b[1]}',.32,SILK)
    s+=''.join(line(f'M{x} {y}L{x*.52} {CY+(y-CY)*.52}',.32,SILK) for x,y in inn)
    return mir(s)
def p8():   # mandala
    s=''
    for i in range(8): s+=petal(3.0,6.2,1.5,i*45,TIN)
    for i in range(16): s+=petal(5.6,9.6,1.2,i*22.5+11.25,SILK,.3)
    c=''.join(petal(9.2,15.4,2.6,i*22.5,SILK,.35)+petal(10.4,13.6,.9,i*22.5,SILK)+dot(*pol(11.9,i*22.5+11.25),.45,SILK) for i in range(16))
    c+=''.join(petal(13.6,21.5,3.4,i*22.5+11.25,SILK,.35)+petal(16,19.6,1.0,i*22.5+11.25,SILK) for i in range(16))
    c+=''.join(petal(19.4,28,4.2,i*22.5,SILK,.35) for i in range(16))
    return f'<g clip-path="url(#in2)">{c}</g>'+s+area(ring(1.0,.5),SILK)
def p9():   # minimal
    g=sh(.3,1.2); m=g.difference(g.buffer(-.75)); return area(m,TIN)+area(ring(.9,.35),SILK)
def p10():  # constellation
    s=''; import random; random.seed(11)
    st=[(-11.5,-12.5),(-14.5,-2.5),(-6.2,9.6),(9,6.4),(12.6,-9.8)]
    def star(x,y,r,c=SILK): return f'<path d="M{x} {y-r}Q{x} {y} {x+r} {y}Q{x} {y} {x} {y+r}Q{x} {y} {x-r} {y}Q{x} {y} {x} {y-r}Z" fill="{c}"/>'+dot(x,y,r*.27,c)
    for x,y in st:
        l=math.hypot(x,y-CY); u=(x/l,(y-CY)/l); s+=f'<path d="M{f(u[0]*3.6)} {f(CY+u[1]*3.6)}L{f(x-u[0]*2.2)} {f(y-u[1]*2.2)}" stroke="{SILK}" stroke-width=".25" stroke-dasharray=".9 .7"/>'+star(x,y,2.1)
    n=0
    while n<60:
        x,y=random.uniform(-21,21),random.uniform(-20,21)
        if not H.buffer(-1.8).contains(Point(x,y)) or math.hypot(x,y-CY)<4.5 or any(math.hypot(x-a,y-b)<2.8 for a,b in st): continue
        s+=dot(x,y,random.choice((.16,.2,.32)),SILK); n+=1
    return s+area(ring(.9,.3),SILK)
D=[('Sunburst','red',p1),('Echo hearts','red',p2),('Heartbeat line','red',p3),('Lace','red',p4),('Folk flowers','red',p5),('Circuit heart','black',p6),('Cut gem','red',p7),('Mandala','purple',p8),('Minimal','black',p9),('Family stars','purple',p10)]
def pin(mask,art,uid):
    a,b=MASK[mask]
    led=f'<circle cx="0" cy="{CY}" r="6.5" fill="url(#glow)"/><rect x="-2.35" y="{CY-.85}" width="1.3" height="1.7" fill="{TIN}"/><rect x="1.05" y="{CY-.85}" width="1.3" height="1.7" fill="{TIN}"/><rect x="-1.6" y="{CY-.8}" width="3.2" height="1.6" rx=".1" fill="#f6efe2"/><rect x="-1.05" y="{CY-.7}" width="2.1" height="1.4" rx=".3" fill="#ff4a3a"/><circle cx="0" cy="{CY}" r=".45" fill="#fff0e8"/>'
    return f'<path d="{d(H)}" fill="{b}"/>'+area(H.buffer(-.35).intersection(box(-30,GROUND_TOP,30,30)),a)+f'<g clip-path="url(#in)">{art}</g>'+led
defs=f'<defs><clipPath id="in"><path d="{d(H.buffer(-.6))}"/></clipPath><clipPath id="in2"><path d="{d(H.buffer(-1.5))}"/></clipPath><radialGradient id="glow"><stop offset="0" stop-color="#ff5a48" stop-opacity=".95"/><stop offset=".35" stop-color="#ff3a30" stop-opacity=".5"/><stop offset="1" stop-color="#ff3a30" stop-opacity="0"/></radialGradient></defs>'
if __name__=='__main__':
    cells=''
    for i,(n,m,fn) in enumerate(D):
        g=pin(m,fn(),i)
        cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-25 -23.5 50 50">{defs}<rect x="-25" y="-23.5" width="50" height="50" fill="#ece8e1"/>{g}</svg>'.encode(),write_to=f'{OUT}{i+1:02d}-{n.lower().replace(" ","-")}.png',output_width=1000)
        x,y=25+(i%5)*50,24+(i//5)*56
        cells+=f'<g transform="translate({x},{y})">{g}<text x="0" y="28" font-family="DejaVu Sans" font-size="3" text-anchor="middle" fill="#333">{i+1}. {n}</text></g>'
    cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 250 113">{defs}<rect width="250" height="113" fill="#ece8e1"/>{cells}</svg>'.encode(),write_to=OUT+'overview.png',output_width=2500)
