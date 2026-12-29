#!/usr/bin/env python3
"""Create the three JLCPCB upload files in fab/: gerbers.zip, bom.csv, cpl.csv"""
import csv, os, subprocess, zipfile, glob, tempfile
from design import PARTS, HAND
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('fab',exist_ok=True)
run=lambda *a: subprocess.run(['kicad-cli',*a],check=True,stdout=subprocess.DEVNULL)
# never export a board that does not pass every check
run('sch','erc','--severity-all','--exit-code-violations','-o',os.devnull,'blinking-heart.kicad_sch')
run('pcb','drc','--severity-all','--schematic-parity','--exit-code-violations','-o',os.devnull,'blinking-heart.kicad_pcb')
with tempfile.TemporaryDirectory() as d:
    run('pcb','export','gerbers','--subtract-soldermask','--no-x2','-l','F.Cu,B.Cu,F.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts','-o',d+'/','blinking-heart.kicad_pcb')
    run('pcb','export','drill','--excellon-separate-th','--excellon-units','mm','-o',d+'/','blinking-heart.kicad_pcb')
    with zipfile.ZipFile('fab/gerbers.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(glob.glob(d+'/*')): z.write(f,os.path.basename(f))
    run('pcb','export','pos','--format','csv','--units','mm','--side','front','-o',d+'/pos.csv','blinking-heart.kicad_pcb')
    rows=list(csv.DictReader(open(d+'/pos.csv')))
with open('fab/cpl.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
    for r in rows:
        if PARTS[r['Ref']][2] and r['Ref'] not in HAND: w.writerow([r['Ref'],r['PosX']+'mm',r['PosY']+'mm','Top',round(float(r['Rot'])%360)])
groups={}
for ref,(val,fp,lcsc,_,_) in PARTS.items():
    if lcsc: groups.setdefault((val,fp.split(':')[1],lcsc),[]).append(ref)
with open('fab/bom.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Comment','Designator','Footprint','LCSC Part #'])
    for (v,fp,l),refs in groups.items():
        if not HAND&set(refs): w.writerow([v,','.join(refs),fp,l])
# everything on the board, including what you solder yourself (not for the JLCPCB upload)
with open('fab/bom-complete.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Comment','Designator','Footprint','LCSC Part #','Qty per pin','Qty for 5 pins','Source'])
    for (v,fp,l),refs in groups.items(): w.writerow([v,','.join(refs),fp,l,len(refs),5*len(refs),'order at LCSC (plus spares), solder by hand on the front' if HAND&set(refs) else 'JLCPCB assembly'])
    w.writerow(['Pogo pin PG1000-01-010P (for the flashing holder, not on the board)','','barrel 1.5 mm, tip 0.9 mm','C49451494','','4 for one holder','order at LCSC (plus spares)'])
    w.writerow(['CR2032 3V lithium cell, plain (no solder tabs), e.g. Panasonic / Maxell / Renata / Murata','','20 x 3.2 mm','',1,5,'local shop: LCSC international has no page for these cells (checked 2026-12-27)'])
# what you order yourself at LCSC, with spares (upload at lcsc.com/bom)
with open('fab/bom-lcsc.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['LCSC Part Number','Manufacturer Part Number','Quantity','Description'])
    w.writerow([PARTS['D1'][2],PARTS['D1'][0].split()[0],10,'Red LED 1206 (5 needed)'])
    w.writerow(['C49451494','PG1000-01-010P',10,'Pogo pin for the flashing holder (3 needed)'])
