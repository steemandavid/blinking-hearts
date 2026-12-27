#!/usr/bin/env python3
"""Generate the KiCad schematic from design.py."""
import os, re
from design import *
HERE=os.path.dirname(os.path.abspath(__file__)); SYS='/usr/share/kicad/symbols/'
def block(t,start):
    d=0;q=False;i=start
    while True:
        c=t[i]
        if c=='"' and t[i-1]!='\\': q=not q
        elif not q:
            if c=='(':d+=1
            elif c==')':
                d-=1
                if d==0:return t[start:i+1]
        i+=1
def syssym(lib,name):
    p=SYS+lib+'.kicad_sym'
    t=open(p).read() if os.path.isfile(p) else open(f'{SYS}{lib}.kicad_symdir/{name}.kicad_sym').read()
    return block(t,t.index(f'(symbol "{name}"'))
def prop(n,v,x=0,y=0,hide=False,just=''):
    return f'(property "{n}" "{v}" (at {x} {y} 0) {"(hide yes)" if hide else ""} (effects (font (size 1.27 1.27)) {just}))'
def custom(name,w,h,left,right,typ,bottom=()):
    s=f'(symbol "{name}" (pin_names (offset 0.5)) (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
    s+=prop('Reference','U',0,h+1.5)+prop('Value',name,0,-h-1.5)+prop('Footprint','',0,0,True)+prop('Datasheet','',0,0,True)+prop('Description','',0,0,True)
    s+=f'(symbol "{name}_0_1" (rectangle (start {-w} {h}) (end {w} {-h}) (stroke (width 0.254) (type default)) (fill (type background))))\n(symbol "{name}_1_1"\n'
    for side,l in ((-1,left),(1,right)):
        for (num,nm,y) in l:
            s+=f'(pin {typ.get(num,"passive")} line (at {side*(w+2.54)} {y} {0 if side<0 else 180}) (length 2.54) (name "{nm}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))\n'
    return s+'))'
L=[('6',2.54*4),('7',2.54*3),('8',2.54*2),('12',0),('11',-2.54),('9',-2.54*3),('10',-2.54*4),('21',-2.54*6)]
Rr=[('5',2.54*4),('3',2.54*2),('2',2.54),('4',2.54*0),('16',-2.54),('1',-2.54*2),('20',-2.54*3),('13',-2.54*4),('14',-2.54*5),('15',-2.54*6),('17',-2.54*7),('18',-2.54*8),('19',-2.54*9)]
typ={str(i):'bidirectional' for i in range(1,21)}|{'6':'power_in','7':'power_in','8':'power_in','21':'power_in','4':'no_connect','19':'no_connect','5':'passive','2':'passive','3':'passive'}
u1=custom('CH572D',17.78,25.4,[(n,U1PINS[n],y) for n,y in L],[(n,U1PINS[n],y) for n,y in Rr],typ)
sw=custom('TS-1187A',5.08,3.81,[('1','A',1.27*1),('2','A',-1.27)],[('4','B',1.27),('3','B',-1.27)],{})
open(HERE+'/lib/hearts.kicad_sym','w').write('(kicad_symbol_lib (version 20241209) (generator "hearts")\n'+u1+'\n'+sw+'\n)\n')
open(HERE+'/sym-lib-table','w').write('(sym_lib_table\n  (version 7)\n  (lib (name "hearts")(type "KiCad")(uri "${KIPRJMOD}/lib/hearts.kicad_sym")(options "")(descr ""))\n)\n')
SYM={'U1':('hearts','CH572D'),'SW1':('hearts','TS-1187A'),'Y1':('Device','Crystal_GND24'),'BT1':('Device','Battery_Cell'),'D1':('Device','LED'),
 'J1':('Connector_Generic','Conn_01x04'),'AE1':('Device','Antenna_Shield'),**{c:('Device','C') for c in('C1','C2','C3')},**{r:('Device','R') for r in('R1','R2')}}
POS={'U1':(135,95),'Y1':(195,75),'AE1':(195,45),'BT1':(30,55),'C1':(55,55),'C2':(67,55),'C3':(79,55),'R1':(35,110),'SW1':(60,110),'D1':(235,105),'R2':(200,105),'J1':(50,150)}
lib={}
for l,n in set(SYM.values())|{('power','GND'),('power','PWR_FLAG')}:
    s={'CH572D':u1,'TS-1187A':sw}.get(n) or syssym(l,n)
    lib[(l,n)]=s
def pins(s):
    return [(m[3] if False else num,float(x),float(y),int(float(a))) for x,y,a,num in re.findall(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\).*?\(number "([^"]+)"',s,re.S)]
out=[f'(kicad_sch (version 20250114) (generator "hearts") (generator_version "10.0") (uuid "{uid("root")}") (paper "A4")\n(title_block (title "Blinking Heart") (rev "1") (comment 1 "CH572D BLE proximity pin, CR2032"))\n(lib_symbols']
for (l,n),s in lib.items(): out.append(s.replace(f'(symbol "{n}"',f'(symbol "{l}:{n}"',1))
out.append(')')
npwr=0
def inst(l,n,ref,val,x,y,rot=0,fp='',lcsc=None,pinnums=(),bom=True):
    s=f'(symbol (lib_id "{l}:{n}") (at {x} {y} {rot}) (unit 1) (exclude_from_sim no) (in_bom {"yes" if bom else "no"}) (on_board yes) (dnp no) (uuid "{uid(ref)}")\n'
    hide=ref.startswith('#'); off={'U1':(0,-29.5),'SW1':(0,-8),'J1':(0,-9),'Y1':(3,-9),'D1':(-3,-7)}.get(ref,(3,-1.5)); j='' if ref in('U1','SW1','J1') else '(justify left)'
    s+=prop('Reference',ref,x+off[0],y+off[1],hide,j)+prop('Value',val,x+off[0],y+off[1]+2.2,ref.startswith('#FLG'),j)+prop('Footprint',fp,x,y,True)+prop('Datasheet','',x,y,True)+prop('Description','',x,y,True)
    if lcsc is not None: s+=prop('LCSC',lcsc,x,y,True)
    for p in pinnums: s+=f'(pin "{p}" (uuid "{uid(ref+"p"+p)}"))'
    return s+f'(instances (project "blinking-heart" (path "/{uid("root")}" (reference "{ref}") (unit 1)))))'
def wire(a,b): return f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{uid(str(a)+str(b))}"))'
G=1.27
for ref,(val,fp,lcsc,_,pn) in PARTS.items():
    l,n=SYM[ref]; x,y=[round(v/G)*G for v in POS[ref]]; ps=pins(lib[(l,n)])
    out.append(inst(l,n,ref,val,round(x,2),round(y,2),0,fp,lcsc,[p[0] for p in ps],ref not in('J1','AE1')))
    for num,px,py,a in ps:
        X,Y=round(x+px,2),round(y-py,2); dx,dy={0:(-1,0),180:(1,0),90:(0,1),270:(0,-1)}[a%360]
        net=pn.get(num)
        if not net: 
            if not(ref=='U1' and num in('4','19')) or True: out.append(f'(no_connect (at {X} {Y}) (uuid "{uid(ref+num+"nc")}"))')
            continue
        e=(round(X+dx*2.54,2),round(Y+dy*2.54,2)); out.append(wire((X,Y),e))
        if net=='GND':
            npwr+=1; r=f'#PWR{npwr:02d}'; out.append(inst('power','GND',r,'GND',e[0],e[1],{(0,1):0,(1,0):90,(0,-1):180,(-1,0):270}[(dx,dy)],pinnums=['1'],bom=False))
        else:
            ang={(1,0):0,(-1,0):180,(0,-1):90,(0,1):270}[(dx,dy)]; just='right' if ang in(180,270) else 'left'
            out.append(f'(global_label "{net}" (shape passive) (at {e[0]} {e[1]} {ang}) (effects (font (size 1.27 1.27)) (justify {just})) (uuid "{uid(ref+num+"lbl")}"))')
for i,(net,x,y) in enumerate((('VBAT',99.06,45.72),('GND',109.22,45.72))):
    out.append(inst('power','PWR_FLAG',f'#FLG{i+1}','PWR_FLAG',x,y,0,pinnums=['1'],bom=False)); e=(x,y+2.54); out.append(wire((x,y),e))
    if net=='GND': npwr+=1; out.append(inst('power','GND',f'#PWR{npwr:02d}','GND',*e,pinnums=['1'],bom=False))
    else: out.append(f'(global_label "{net}" (shape passive) (at {e[0]} {e[1]} 270) (effects (font (size 1.27 1.27)) (justify right)) (uuid "{uid("flg")}"))')
for s,x,y in (('VDD33, VIO33 and V5 are tied together: single 2.0-3.6 V supply.\\nCrystal load capacitors and antenna matching are inside the CH572.',100,30),
 ('Button pulls PA1 high. Held while the battery goes in: USB boot loader.\\nIn normal use: tap = battery check, hold 2 s = on/off.',25,125),
 ('J1: never connect USB 5 V! Battery supplies the board,\\nonly D+, D- and G go to the USB cable. Pads are on the front.',25,165)):
    out.append(f'(text "{s}" (exclude_from_sim no) (at {x} {y} 0) (effects (font (size 1.5 1.5)) (justify left)) (uuid "{uid(s)}"))')
out.append(f'(sheet_instances (path "/" (page "1"))))')
open(HERE+'/blinking-heart.kicad_sch','w').write('\n'.join(out))
