# Draws kicad/buck-5v3a.kicad_sch from design.py: hand-placed parts, real wires. Usage: python3 tools/gen_sch.py
import re,uuid,math,sys,json,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); from design import PARTS
SYM='/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/'; NAME='buck-5v3a'; OUT=f'{HERE}/../kicad/{NAME}.kicad_sch'
uid=lambda s:str(uuid.uuid5(uuid.NAMESPACE_URL,NAME+s)); ROOT=uid('root')
def parse(t):
    st=[[]]
    for m in re.finditer(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',t):
        k=m.group()
        if k=='(': st.append([])
        elif k==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(k)
    return st[0][0]
def dump(x,i=0): return x if isinstance(x,str) else '('+' '.join(dump(y) for y in x)+')'
_lib={}
def libsym(full):
    l,n=full.split(':')
    if l=='buck': return parse(CUSTOM[n])
    if l not in _lib: _lib[l]=parse(open(SYM+l+'.kicad_sym').read())
    s=next(x for x in _lib[l] if isinstance(x,list) and x[0]=='symbol' and x[1]==f'"{n}"'); assert not any(isinstance(y,list) and y[0]=='extends' for y in s),full; return s
FX='(effects (font (size 1.27 1.27)))'
pin=lambda t,x,y,a,n,num,ln=2.54:f'(pin {t} line (at {x} {y} {a}) (length {ln}) (name "{n}" {FX}) (number "{num}" {FX}))'
props=lambda r,v,x,y:f'(property "Reference" "{r}" (at {x} {y} 0) {FX}) (property "Value" "{v}" (at {x} {y-2.54} 0) {FX}) (property "Footprint" "" (at 0 0 0) (hide yes) {FX}) (property "Datasheet" "" (at 0 0 0) (hide yes) {FX}) (property "Description" "" (at 0 0 0) (hide yes) {FX})'
line=lambda *p,w=.254,f='none':f'(polyline (pts {" ".join(f"(xy {x} {y})" for x,y in p)}) (stroke (width {w}) (type default)) (fill (type {f})))'
CUSTOM={
'TPS54331D':'(symbol "TPS54331D" (exclude_from_sim no) (in_bom yes) (on_board yes) '+props('U','TPS54331D',-10.16,13.97)+' (symbol "TPS54331D_0_1" (rectangle (start -10.16 10.16) (end 10.16 -10.16) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol "TPS54331D_1_1" '+' '.join([pin('power_in',-12.7,7.62,0,'VIN',2),pin('input',-12.7,0,0,'EN',3),pin('passive',-12.7,-7.62,0,'SS',4),pin('passive',12.7,7.62,180,'BOOT',1),pin('passive',12.7,2.54,180,'PH',8),pin('input',12.7,-2.54,180,'VSENSE',5),pin('passive',12.7,-7.62,180,'COMP',6),pin('power_in',0,-12.7,90,'GND',7)])+'))',
# P-MOSFET, SOIC-8: S 1-3, G 4, D 5-8
'AO4407A':'(symbol "AO4407A" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes) '+props('Q','AO4407A',5.08,1.27)+' (symbol "AO4407A_0_1" '+' '.join([line((.254,1.905),(.254,-1.905)),line((.254,0),(-2.54,0),w=0),line((.762,-1.27),(.762,-2.286)),line((.762,.508),(.762,-.508)),line((.762,2.286),(.762,1.27)),line((2.54,2.54),(2.54,1.778),w=0),line((2.54,1.778),(.762,1.778),w=0),line((2.54,-2.54),(2.54,0),w=0),line((2.54,0),(.762,0),w=0),line((2.54,-1.778),(.762,-1.778),w=0),line((2.286,0),(1.27,.381),(1.27,-.381),(2.286,0),w=0,f='outline'),line((2.54,1.778),(3.302,1.778),(3.302,-1.778),(2.54,-1.778),w=0),line((2.921,-.381),(3.683,-.381),w=0),line((3.302,-.381),(2.921,.254),(3.683,.254),(3.302,-.381),w=0),'(circle (center 1.651 0) (radius 2.794) (stroke (width 0.254) (type default)) (fill (type none)))'])+') (symbol "AO4407A_1_1" '+' '.join([pin('passive',2.54,-5.08,90,'S',n) for n in (1,2,3)]+[pin('passive',-5.08,0,0,'G',4)]+[pin('passive',2.54,5.08,270,'D',n) for n in (5,6,7,8)])+'))'}
def pins(s):
    o={}
    for sub in s:
        if isinstance(sub,list) and sub[0]=='symbol':
            for p in sub:
                if isinstance(p,list) and p[0]=='pin':
                    at=next(q for q in p if q[0]=='at'); num=next(q for q in p if q[0]=='number')[1].strip('"'); o[num]=(float(at[1]),float(at[2]))
    return o
# ref: x, y, rotation, mirror, (ref text dx,dy), (value text dx,dy)
r4=lambda v:round(v,4)
PLACE={'J1':(20.32,59.69,0,1,(0,-4),(3,7)),'F1':(38.1,59.69,90,0,(-1,-7.2),(-3.4,-5)),'Q1':(53.34,62.23,90,0,(0,-8.4),(0,-6.1)),'D1':(63.5,64.77,270,0,(2.2,-1.2),(2.2,1.2)),'R1':(53.34,74.93,0,0,(-7.6,-1.2),(-7.6,1.2)),
'C1':(82.55,66.04,0,0,(2.6,-1.6),(2.6,3.4)),'C2':(92.71,66.04,0,0,(1.6,-2.2),(1.6,2.8)),'C3':(104.14,66.04,0,0,(1.6,-2.2),(1.6,2.8)),'C4':(114.3,66.04,0,0,(1.6,-2.2),(1.6,2.8)),
'R2':(127,63.5,0,0,(-7.4,-1.2),(-7.4,1.2)),'R3':(127,71.12,0,0,(1.6,-1.2),(1.6,1.2)),'C5':(134.62,78.74,0,0,(1.6,-2.2),(1.6,2.8)),'U1':(152.4,67.31,0,0,(-6.5,-11.6),(3,-11.6)),
'C6':(175.26,60.96,0,0,(-8.6,.4),(-8.6,2.5)),'D2':(185.42,68.58,270,0,(2.4,-.2),(2.4,2.2)),'L1':(199.39,64.77,90,0,(0,-4.6),(0,-2.4)),'R4':(210.82,68.58,0,0,(1.6,-1.2),(1.6,1.2)),'R5':(210.82,78.74,0,0,(1.6,-1.2),(1.6,1.2)),
'R6':(170.18,78.74,0,0,(-6.6,-1.2),(-6.6,1.2)),'C10':(170.18,90.17,0,0,(-7.4,-1.2),(-7.4,1.2)),'C11':(181.61,85.09,0,0,(1.6,-2.2),(1.6,2.8)),
'C7':(222.25,68.58,0,0,(1.6,-2.2),(1.6,2.8)),'C8':(233.68,68.58,0,0,(1.6,-2.2),(1.6,2.8)),'C9':(245.11,68.58,0,0,(1.6,-2.2),(1.6,2.8)),'R7':(256.54,68.58,0,0,(1.6,-1.2),(1.6,1.2)),'D3':(256.54,78.74,90,0,(9.2,-1.2),(9.2,1.2)),
'J2':(276.86,64.77,0,0,(-3,-4),(-3,7)),'TP1':(68.58,59.69,0,0,(1.4,-4.6),(1.4,-2.6)),'TP2':(180.34,64.77,0,0,(1.4,-4.6),(1.4,-2.6)),'TP3':(264.16,64.77,0,0,(1.4,-4.6),(1.4,-2.6)),
'TP4':(20.32,101.6,0,0,(1.4,-4.6),(1.4,-2.6)),'H1':(30.48,99.06,0,0,(3.2,-2.2),(3.2,0)),'H2':(40.64,99.06,0,0,(3.2,-2.2),(3.2,0)),'H3':(50.8,99.06,0,0,(3.2,-2.2),(3.2,0)),'H4':(60.96,99.06,0,0,(3.2,-2.2),(3.2,0))}
syms={}; body=[]; PIN={}
def tf(x,y,rot,mir,px,py):
    a=math.radians(rot); X=px*math.cos(a)-py*math.sin(a); Y=px*math.sin(a)+py*math.cos(a); return r4(x+(-X if mir else X)),r4(y-Y)
def inst(lib,ref,val,x,y,rot=0,mir=0,rt=(2,-1),vt=(2,1),fields=None,hide_ref=False,hide_val=False):
    s=libsym(lib); syms[lib]=s; ps=pins(s)
    for n,(px,py) in ps.items(): PIN[ref,n]=tf(x,y,rot,mir,px,py)
    ang=rot%180   # keep text horizontal
    def prop(k,v,dx,dy,hide): return f'(property "{k}" "{v}" (at {r4(x+dx)} {r4(y+dy)} {ang}) {"(hide yes) " if hide else ""}(effects (font (size 1.27 1.27)) (justify {"" if abs(dx)<.01 else "left"}{" mirror" if False else ""})))'.replace('(justify )','')
    f=fields or {}; just=''.join(prop(k,v,0,0,True) for k,v in f.items())
    body.append(f'(symbol (lib_id "{lib}") (at {x} {y} {rot}) {"(mirror y) " if mir else ""}(unit 1) (exclude_from_sim no) (in_bom {"yes" if f.get("LCSC") else "no"}) (on_board yes) (dnp no) (uuid "{uid(ref)}") {prop("Reference",ref,*rt,hide_ref)} {prop("Value",val,*vt,hide_val)} {just} '+' '.join(f'(pin "{n}" (uuid "{uid(ref+n)}"))' for n in ps)+f' (instances (project "{NAME}" (path "/{ROOT}" (reference "{ref}") (unit 1)))))')
for ref,(lib,val,fp,lc,mpn,_) in PARTS.items():
    x,y,rot,mir,rt,vt=PLACE[ref]; inst(lib,ref,val,x,y,rot,mir,rt,vt,{'Footprint':fp,'Datasheet':'','LCSC':lc,'MPN':mpn})
n=[0]
def gnd(p):
    n[0]+=1; x,y=PIN[p] if p in PIN else p; inst('power:GND',f'#PWR{n[0]:02d}','GND',x,y,0,0,(0,6.35),(0,3.9),{'Footprint':'','Datasheet':''},True)
segs=[]
def wire(*p):
    p=[PIN[q] if q in PIN else q for q in p]
    for a,b in zip(p,p[1:]):
        assert a[0]==b[0] or a[1]==b[1],('diagonal',a,b)
        if a!=b: segs.append((a,b))
def label(t,x,y,rot=0): body.append(f'(label "{t}" (at {x} {y} {rot}) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid("l"+t+str(x)+str(y))}"))')
RAIL=59.69; V5=64.77
wire(('J1','1'),('F1','1')); wire(('F1','2'),('Q1','5')); wire(('Q1','1'),('U1','2')); wire(('J1','2'),(27.94,62.23),(27.94,66.04)); gnd((27.94,66.04))
wire(('Q1','4'),('R1','1')); wire(('D1','1'),(63.5,RAIL)); wire(('D1','2'),(63.5,69.85),(53.34,69.85)); gnd(('R1','2'))
for c in ('C1','C2','C3','C4'): wire((c,'1'),(PIN[c,'1'][0],RAIL)); gnd((c,'2'))
wire(('R2','2'),('U1','3')); gnd(('R3','2')); wire(('U1','4'),('C5','1')); gnd(('C5','2')); gnd(('U1','7'))
wire(('U1','1'),(168.91,59.69),(168.91,57.15),('C6','1')); wire(('U1','8'),('L1','1')); gnd(('D2','2')); wire(('L1','2'),('J2','1'))
wire(('U1','5'),(167.64,69.85)); label('FB',167.64,69.85); wire(('R4','2'),('R5','1')); wire((210.82,73.66),(204.47,73.66)); label('FB',204.47,73.66); gnd(('R5','2'))
wire(('U1','6'),(181.61,74.93),('C11','1')); wire(('R6','2'),('C10','1')); gnd(('C10','2')); gnd(('C11','2'))
for c in ('C7','C8','C9','D3'): gnd((c,'2' if c!='D3' else '1'))
wire(('R7','2'),('D3','2')); wire(('J2','2'),(269.24,67.31),(269.24,71.12)); gnd((269.24,71.12))
wire(('TP4','1'),('H1','1')) if PIN['TP4','1'][1]==PIN['H1','1'][1] else None
for h in ('TP4','H1','H2','H3','H4'): gnd((h,'1'))
for t,x,y in (('VIN_RAW',25.4,RAIL),('VIN_F',40.0,RAIL),('VIN',95.25,RAIL),('GATE',54.61,69.85),('EN',129.54,67.31),('SS',135.89,74.93),('BOOT',169.0,57.15),('SW',189.23,V5),('COMP',166.37,74.93),('COMP_RC',170.18,83.82),('LED_A',256.54,74.93)): label(t,round(x/1.27)*1.27 if t not in('VIN_F','BOOT') else {'VIN_F':41.91,'BOOT':168.91}[t],y)
inst('power:+5V','#PWR90','+5V',215.9,V5,0,0,(0,-6),(0,-4.2),{'Footprint':'','Datasheet':''},True)
inst('power:PWR_FLAG','#FLG03','PWR_FLAG',250.19,V5,0,0,(0,-6),(0,-4.8),{'Footprint':'','Datasheet':''},True); inst('power:PWR_FLAG','#FLG01','PWR_FLAG',119.38,RAIL,0,0,(0,-6),(0,-4.8),{'Footprint':'','Datasheet':''},True); inst('power:PWR_FLAG','#FLG02','PWR_FLAG',71.12,106.68,0,0,(0,-6),(0,-4.8),{'Footprint':'','Datasheet':''},True); gnd((71.12,106.68))
# wires split where another wire or pin meets them, plus junction dots
pts=[q for s in segs for q in s]+[PIN[k] for k in PIN]; on=lambda q,a,b:(a[0]==b[0]==q[0] and min(a[1],b[1])<q[1]<max(a[1],b[1])) or (a[1]==b[1]==q[1] and min(a[0],b[0])<q[0]<max(a[0],b[0]))
fin=set()
for a,b in segs:
    cut=sorted({a,b}|{q for q in pts if on(q,a,b)}); fin|={tuple(sorted(z)) for z in zip(cut,cut[1:])}
for a,b in sorted(fin): body.append(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{uid(str(a)+str(b))}"))')
place={}
for k,q in PIN.items(): place.setdefault(q,set()).add(k[0])
for q in {x for s in fin for x in s}:
    k=sum(q in s for s in fin)+len(place.get(q,()))
    if k>=3: body.append(f'(junction (at {q[0]} {q[1]}) (diameter 0) (color 0 0 0 0) (uuid "{uid("j"+str(q))}"))')
def frame(t,note,x0,y0,x1,y1):
    body.append(f'(rectangle (start {x0} {y0}) (end {x1} {y1}) (stroke (width 0.15) (type dash)) (fill (type none)) (uuid "{uid("f"+t)}"))')
    body.append(f'(text "{t}" (exclude_from_sim no) (at {x0+2} {y0+4} 0) (effects (font (size 2 2) (bold yes)) (justify left bottom)) (uuid "{uid("t"+t)}"))'); body.append(f'(text "{note}" (exclude_from_sim no) (at {x0+2} {y0+5} 0) (effects (font (size 1.27 1.27)) (justify left top)) (uuid "{uid("n"+t)}"))')
frame('1  Input protection','Fuse, then a P-MOSFET that only turns on\\nif the supply is the right way round.',14.5,34,75.5,88)
frame('2  Buck converter','U1 holds the switch, D2 is the diode, L1 the coil. 570 kHz.\\nStarts at 7.6 V, stops at 6.6 V (R2, R3). Soft start 4 ms (C5).',77,34,203,101)
frame('3  Output','Vout = 0.8 V x (1 + R4 / R5) = 4.99 V',204.5,34,282.5,101)
frame('4  Test point, mounting holes','',12,90,69,110) if False else None
notes='Design numbers (TI TPS54331 datasheet, SLVS839H)\\n\\nCoil: minimum 7.9 uH for 30 percent ripple at 26 V, 10 uH fitted. Peak current 3.4 A, coil saturates at 5.5 A.\\nLoop: crossover 20 kHz, 70 degrees phase margin, from R6 = 30k, C10 = 1 nF, C11 = 47 pF with 45 uF left in C7-C9 at 5 V.\\nHeat at 24 V in, 3 A out: about 1.2 W in D2, 0.6 W in U1, 0.6 W in L1. Needs copper around D2 and U1.\\nMaximum input 24 V nominal. U1 is destroyed above 30 V.'
body.append(f'(text "{notes}" (exclude_from_sim no) (at 84 112 0) (effects (font (size 1.6 1.6)) (justify left top)) (uuid "{uid("notes")}"))')
def emb(lib,s): s=[x for x in s]; s[1]=f'"{lib}"'; return dump(s)
t=f'(kicad_sch (version 20250114) (generator "gen_sch") (generator_version "9.0") (uuid "{ROOT}") (paper "A4") (title_block (title "12-24 V to 5 V, 3 A buck converter") (date "2026-12-29") (rev "A") (comment 1 "Power series, episode 2")) (lib_symbols {" ".join(emb(l,s) for l,s in syms.items())}) '+'\n'.join(body)+' (sheet_instances (path "/" (page "1"))) (embedded_fonts no))'
open(OUT,'w').write(t); json.dump({k:v[5] for k,v in PARTS.items()},open(f'{HERE}/../kicad/nets.json','w'))
print(len(PARTS),'parts',len(fin),'wires')

open(f'{HERE}/../kicad/buck.kicad_sym','w').write('(kicad_symbol_lib (version 20241209) (generator "gen_sch") '+' '.join(CUSTOM.values())+')')
open(f'{HERE}/../kicad/sym-lib-table','w').write('(sym_lib_table (version 7) (lib (name "buck")(type "KiCad")(uri "${KIPRJMOD}/buck.kicad_sym")(options "")(descr "")))')
