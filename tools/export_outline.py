#!/usr/bin/env python3
"""Copy the board outline to the case (front view, y up)."""
import os, sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/hardware')
from design import heart
open(R+'/case/outline.scad','w').write('// generated from hardware/design.py\noutline = '+str([[round(-x,3),round(-y,3)] for x,y in heart()])+';\n')
