"""One-off clean-up of the imported footprints, plus the antenna footprint."""
import re, glob
L='lib/hearts.pretty/'
names={'BAT-SMD_XDCR-2032-603':'BAT-SMD_XDCR-2032-603','CRYSTAL-SMD_4P-L3.2-W2.5-BL':'CRYSTAL-SMD_4P-L3.2-W2.5-BL',
 'CH572D_QFN20':'QFN-20_L3.0-W3.0-H0.6-P0.40-BL','TS-1187A':'SW-SMD_4P-L5.1-W5.1-P3.70-LS6.5-TL_H1.5','LED1206_Reverse':'LED1206-RD-EH'}
for n,m in names.items():
    p=L+n+'.kicad_mod'; t=open(p).read()
    t=re.sub(r'\(model "[^"]*"','(model "${KIPRJMOD}/lib/3d/%s.step"'%m,t)
    t=re.sub(r'\((module|footprint) "?[^\s"]+"?','(footprint "%s"'%n,t,count=1)
    t=re.sub(r'\n[^\n]*fp_circle[^\n]*\(width 0\.06\)[^\n]*','',t)
    if n=='LED1206_Reverse':
        # The lens (1.8 x 1.6 mm) sticks 0.6 mm into the board: milled slot + pads moved outwards.
        t=re.sub(r'\n[^\n]*\(pad [^\n]*','',t)
        t=re.sub(r'\n\t\(fp_line[^\n]*F\.SilkS[^\n]*','',t)
        pads='''
	(pad "1" smd rect (at -1.95 0) (size 1.3 1.5) (layers F.Cu F.Paste F.Mask))
	(pad "2" smd rect (at 1.95 0) (size 1.3 1.5) (layers F.Cu F.Paste F.Mask))
	(pad "" np_thru_hole oval (at 0 0) (size 2.2 3.1) (drill oval 2.2 3.1) (layers *.Cu *.Mask))
	(fp_line (start -2.95 -0.8) (end -2.95 0.8) (layer F.SilkS) (width 0.2))'''
        i=t.index('(model'); t=t[:i]+pads.strip()+'\n\t'+t[i:]
    open(p,'w').write(t)
seg=[(-10.11,-4.726,-10.11,-1.106,.5),(-8.31,-4.727,-8.31,-2.407,.5),(-10.11,-5.046,-8.31,-5.046,.5),(-8.31,-2.407,-6.111,-2.407,.5),
(-6.111,-4.727,-6.111,-2.407,.5),(-4.21,-4.726,-4.21,-2.406,.5),(-6.11,-5.046,-4.21,-5.046,.5),(-4.21,-2.4035,-2.01,-2.4035,.5),
(-2.01,-4.727,-2.01,-2.407,.5),(0,-4.777,0,.054,.5),(1.49,-4.552,1.49,-.146,.9),(-2.01,-5.046,1.69,-5.046,.5)]
o='(footprint "ANT_WCH_2.4GHz_1.6mmFR4" (version 20240108) (generator "hearts") (layer "F.Cu")\n (descr "WCH meandered inverted-F antenna for 1.6 mm FR4, geometry from CH572D-R0-1v3 (openwch/ch570, Apache-2.0)")\n (attr exclude_from_pos_files exclude_from_bom allow_soldermask_bridges)\n (net_tie_pad_groups "1, 2")\n (property "Reference" "AE1" (at 0 2) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))\n (property "Value" "ANT" (at 0 3) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))\n (pad "1" smd rect (at 0 0) (size .6 .4) (layers F.Cu))\n (pad "2" smd rect (at 1.4828 0) (size .6 .8) (layers F.Cu))\n'
for a,b,c,d,w in seg: o+=f' (fp_line (start {a} {b}) (end {c} {d}) (stroke (width {w}) (type solid)) (layer "F.Cu"))\n'
open(L+'ANT_WCH_2.4GHz_1.6mmFR4.kicad_mod','w').write(o+')\n')
p='(footprint "PROG_1x04_P2.54_SMD" (version 20240108) (generator "hearts") (layer "F.Cu")\n (attr exclude_from_pos_files exclude_from_bom)\n (property "Reference" "J1" (at 0 -2.5) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))\n (property "Value" "PROG" (at 0 2.5) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))\n'
for i in range(4): p+=f' (pad "{i+1}" smd roundrect (at {round((i-1.5)*2.54,2)} 0) (size 1.7 1.7) (roundrect_rratio .25) (layers F.Cu F.Mask))\n'
open(L+'PROG_1x04_P2.54_SMD.kicad_mod','w').write(p+')\n')
