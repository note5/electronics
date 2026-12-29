# Builds kicad/buck-5v3a.kicad_pcb: placement, copper areas, tracks, vias, silkscreen. Run with KiCad's own Python.
import sys,os,json,math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import pcbnew as pn; from design import PARTS
from pcbnew import FromMM as mm, VECTOR2I
W,HT=66.,36.; OX,OY=(297-W)/2,(170-HT)/2+8   # board corner inside the A4 frame
V=lambda x,y:VECTOR2I(mm(x+OX),mm(y+OY)); FPD='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'; OUT=f'{HERE}/../kicad/buck-5v3a.kicad_pcb'
F,B=pn.F_Cu,pn.B_Cu; b=pn.CreateEmptyBoard(); ds=b.GetDesignSettings(); ds.m_MinClearance=mm(.2); ds.m_TrackMinWidth=mm(.2); ds.m_ViasMinSize=mm(.5); ds.m_MinThroughDrill=mm(.3); ds.m_CopperEdgeClearance=mm(.3); ds.SetBoardThickness(mm(1.6))
nets={}
for n in sorted({n for p in PARTS.values() for n in p[5].values()}): 
    name=n if n in('GND','+5V') else '/'+n; nets[n]=pn.NETINFO_ITEM(b,name); b.Add(nets[n])
# ref: x, y, rotation, silkscreen reference offset
AT={'J1':(5.4,10.4,270,(0,-20)),'F1':(14.3,12,270,(4,0,90)),'Q1':(14.3,21.5,90,(-3.6,-.6,90)),'D1':(13.6,28.3,0,(0,-1.9)),'R1':(14.4,31.3,180,(0,1.6)),
'C1':(21.5,28.2,270,(-4.3,2.6,90)),'C2':(19.2,18.9,90,(0,-3.2)),'C3':(22.4,18.9,90,(0,-3.2)),'C4':(25.1,19.9,90,(-.2,2.6)),'R2':(26.7,25.9,0,(-.65,1.5)),'R3':(27.5,28.7,270,(-1.6,0,90)),'C5':(30.1,27.2,270,(1.6,0,90)),
'U1':(30,22,0,(0,0)),'C6':(30,17.9,0,(-2.9,.1)),'D2':(30,13.3,180,(0,-4.2)),'L1':(40.5,15.5,0,(0,-4.3)),'R5':(33.0,26.8,270,(0,2.5)),'R4':(35.2,26.8,90,(1.6,0,90)),'C11':(36.6,20.9,0,(3,0)),'R6':(36.6,22.9,0,(0,1.5)),'C10':(40.6,22.9,0,(0,1.5)),
'C7':(46.6,14.5,90,(0,-3.2)),'C8':(49.8,14.5,90,(0,-3.2)),'C9':(53.0,14.5,90,(0,-3.2)),'R7':(46.0,29.0,270,(-1.6,0,90)),'D3':(48.6,31.0,180,(0,1.6)),'J2':(60.3,24.3,90,(0,-20)),
'TP1':(9.0,24.6,0,(0,0)),'TP2':(36.6,9.6,0,(0,0)),'TP3':(52.5,24.5,0,(0,0)),'TP4':(40.5,30.6,0,(0,0)),'H1':(3.8,3.8,0,(0,0)),'H2':(W-3.8,3.8,0,(0,0)),'H3':(3.8,HT-3.8,0,(0,0)),'H4':(W-3.8,HT-3.8,0,(0,0))}
import uuid; ROOT=str(uuid.uuid5(uuid.NAMESPACE_URL,'buck-5v3aroot')); fps={}
for r,(sym,val,fp,lc,mpn,pins) in PARTS.items():
    l,n=fp.split(':'); f=pn.FootprintLoad(FPD+l+'.pretty',n); f.SetFPID(pn.LIB_ID(l,n)); b.Add(f); f.SetReference(r); f.SetValue(val); x,y,rot,o=AT[r]; f.SetPosition(V(x,y)); f.SetOrientationDegrees(rot); fps[r]=f
    f.SetPath(pn.KIID_PATH('/'+str(uuid.uuid5(uuid.NAMESPACE_URL,'buck-5v3a'+r)))); f.SetField('LCSC',lc); f.SetField('MPN',mpn)
    for g in f.GetFields():
        if g.GetName() in('LCSC','MPN'): g.SetVisible(False); g.SetLayer(pn.F_Fab)
    for p in f.Pads():
        if p.GetNumber() in pins: p.SetNet(nets[pins[p.GetNumber()]])
    t=f.Reference(); t.SetTextSize(VECTOR2I(mm(.9),mm(.9))); t.SetTextThickness(mm(.15)); vis=o[:2]!=(0,0) and o[1]>-10; t.SetVisible(vis)
    if vis: t.SetPosition(V(x+o[0],y+o[1])); t.SetTextAngleDegrees(o[2] if len(o)>2 else 0); t.SetKeepUpright(True)
    if r[0]=='H': f.SetAttributes(f.GetAttributes()|pn.FP_EXCLUDE_FROM_BOM|pn.FP_EXCLUDE_FROM_POS_FILES)
    if r[:2]=='TP': f.SetAttributes(f.GetAttributes()|pn.FP_EXCLUDE_FROM_BOM)
def P(r,n,k=0): p=[p for p in fps[r].Pads() if p.GetNumber()==str(n)][k].GetPosition(); return (pn.ToMM(p.x)-OX,pn.ToMM(p.y)-OY)
def track(net,w,*pts,layer=F):
    pts=[P(*q) if isinstance(q[0],str) else q for q in pts]
    for a,c in zip(pts,pts[1:]):
        t=pn.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(nets[net]); b.Add(t)
def via(net,*pts,d=.6,h=.3):
    for x,y in pts: v=pn.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(mm(d)); v.SetDrill(mm(h)); v.SetNet(nets[net]); b.Add(v)
def zone(net,pts,layer=F,prio=0,solid=False,clr=.25):
    z=pn.ZONE(b); z.SetLayer(layer); z.SetNet(nets[net]); o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(V(x,y))
    z.SetAssignedPriority(prio); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(.25)); z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.6)); z.SetPadConnection(pn.ZONE_CONNECTION_FULL if solid else pn.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
box=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
# power copper
zone('VIN_RAW',box(3.7,7.5,17.3,11.4),prio=3,solid=True); zone('VIN_F',box(11.2,14.2,17.4,20.05),prio=3,solid=True)
zone('VIN',[(11.0,20.35),(18.0,20.35),(18.0,19.4),(26.0,19.4),(26.0,20.75),(28.7,20.75),(28.7,21.95),(26.0,21.95),(25.0,22.6),(25.0,25.0),(26.5,25.0),(26.5,27.0),(18.3,27.0),(18.3,25.2),(12.9,25.2),(12.9,29.2),(11.0,29.2),(11.0,26.2),(7.6,26.2),(7.6,23.0),(11.0,23.0)],prio=3,solid=True)
zone('SW',[(31.6,8.3),(38.0,8.3),(38.9,11.6),(38.9,17.6),(36.0,17.6),(33.7,19.2),(33.7,20.65),(31.3,20.65),(31.3,19.0),(30.3,18.6),(30.3,17.1),(31.6,17.1)],prio=4,solid=True)
zone('+5V',[(42.1,13.5),(45.0,13.5),(45.4,14.9),(54.2,14.9),(55.5,21.8),(63.3,21.8),(63.3,27.3),(56,28.6),(42.3,28.6)],prio=3,solid=True)
for l in (F,B): zone('GND',box(.4,.4,W-.4,HT-.4),l,0)
for r,n in (('U1',7),('D2',2),('C1',2),('C2',2),('C3',2),('C7',2),('C8',2),('C9',2),('J1',2),('J2',2)):
    for p in fps[r].Pads():
        if p.GetNumber()==str(n): p.SetLocalZoneConnection(pn.ZONE_CONNECTION_FULL)
# signals
g=P('Q1',4); track('GATE',.3,g,(g[0],26.6),P('D1',2)); track('GATE',.3,P('D1',2),(P('D1',2)[0],P('R1',1)[1]),P('R1',1))
a=P('U1',1); track('BOOT',.4,a,(a[0],P('C6',1)[1]+.0),P('C6',1))
a=P('U1',3); track('EN',.25,a,(26.3,a[1]),(25.75,a[1]+.55),(25.75,24.4),P('R2',2)) if False else track('EN',.25,a,(26.2,a[1]),(26.2,24.6),P('R2',2)); track('EN',.25,P('R2',2),P('R3',1))
a=P('U1',4); track('SS',.25,a,(28.4,24.8),P('C5',1))
a=P('U1',6); track('COMP',.25,a,P('R6',1)) if abs(a[1]-P('R6',1)[1])<.01 else track('COMP',.25,a,(35.2,a[1]),P('R6',1)); track('COMP',.25,P('R6',1),P('C11',1)); track('COMP_RC',.25,P('R6',2),P('C10',1))
a=P('U1',5); track('FB',.25,a,P('R5',1)); track('FB',.25,P('R5',1),P('R4',2)); track('+5V',.4,P('R4',1),(43.6,P('R4',1)[1])); track('LED_A',.25,P('R7',2),(P('D3',2)[0],P('D3',2)[1]-.9),P('D3',2))
track('GND',1.0,P('U1',7),(29.4,P('U1',7)[1]))
# ground vias: under the chip, at the diode, and at every power capacitor
via('GND',*[(x,y) for x in (29.4,30.4) for y in (21.4,22.5,23.6)]); via('GND',*[(x,y) for x in (23.6,24.5) for y in (10.6,11.7,12.8,13.9)],(26.6,10.6),(27.6,10.6),(25.6,10.6))
via('GND',(18.4,15.6),(19.6,15.6),(21.8,15.6),(23.0,15.6),(25.1,17.5),(24.2,16.6),(20.5,33.6),(21.5,33.6),(22.5,33.6)); via('GND',*[(x+d,11.3) for x in (46.6,49.8,53.0) for d in (-.6,.6)])
via('GND',(38.9,20.9),(41.4,24.2),(27.5,30.6),(30.1,29.1),(33.0,28.6),(12.4,31.3),(50.6,31.0),(42.5,29.2),(5.0,24),(9.0,32),(57,31.5),(34.4,33),(57,8.5),(44,6),(24,5),(12,4),(33,5),(51,5),(38,33),(18,31.5))
# outline and silkscreen
R0=3.
def shp(k,*q):
    s=pn.PCB_SHAPE(b); s.SetShape(k); s.SetLayer(pn.Edge_Cuts); s.SetWidth(mm(.1))
    if k==pn.SHAPE_T_SEGMENT: s.SetStart(V(*q[0])); s.SetEnd(V(*q[1]))
    else: s.SetArcGeometry(V(*q[0]),V(*q[1]),V(*q[2]))
    b.Add(s)
k=R0*(1-math.sqrt(.5)); S=pn.SHAPE_T_SEGMENT; A=pn.SHAPE_T_ARC
shp(S,(R0,0),(W-R0,0)); shp(A,(W-R0,0),(W-k,k),(W,R0)); shp(S,(W,R0),(W,HT-R0)); shp(A,(W,HT-R0),(W-k,HT-k),(W-R0,HT)); shp(S,(W-R0,HT),(R0,HT)); shp(A,(R0,HT),(k,HT-k),(0,HT-R0)); shp(S,(0,HT-R0),(0,R0)); shp(A,(0,R0),(k,k),(R0,0))
def text(t,x,y,s=1.,layer=pn.F_SilkS,a=0,w=None):
    q=pn.PCB_TEXT(b); q.SetText(t); q.SetPosition(V(x,y)); q.SetTextSize(VECTOR2I(mm(s),mm(s))); q.SetTextThickness(mm(w or max(.15,s*.16))); q.SetLayer(layer); q.SetTextAngleDegrees(a); q.SetMirrored(layer==pn.B_SilkS); b.Add(q)
text('BUCK CONVERTER',22,2.6,1.6); text('8-24V to 5V 3A',22,5.0,1.1)
text('IN 8-24V',4.4,20.6,1.); text('+',9.6,6.0,1.4); text('-',9.0,19.0,1.4); text('OUT 5V 3A',54.2,32.6,1.); text('+',56.6,28.9,1.4); text('-',60.3,15.0,1.4)
for t,x,y in (('VIN',9.0,22.6),('SW',39.4,8.6),('5V',52.5,26.4),('GND',40.5,32.6)): text(t,x,y,1.)
text('BUCK CONVERTER 8-24V to 5V 3A',33,16,1.6,pn.B_SilkS); text('First power-on: use a current-limited supply. Max 24V.',33,19.5,1.0,pn.B_SilkS); text('Power series rev A 2026',33,22.3,1.0,pn.B_SilkS)
tb=b.GetTitleBlock(); tb.SetTitle('12-24 V to 5 V, 3 A buck converter'); tb.SetDate('2026-12-29'); tb.SetRevision('A'); tb.SetComment(0,'Power series, episode 2'); b.SetTitleBlock(tb); ds.SetAuxOrigin(V(0,HT)); ds.SetGridOrigin(V(0,HT))
b.BuildConnectivity(); pn.ZONE_FILLER(b).Fill(b.Zones()); pn.SaveBoard(OUT,b)
s=open(OUT).read(); s=s.replace('(paper "User"','(paper "A4"') ; m=lambda n:f'(layer "{n}" (type "{"Top" if n[0]=="F" else "Bottom"} Solder Mask") (color "Black") (thickness 0.01))'
st='(stackup '+m('F.Mask')+' (layer "F.Cu" (type "copper") (thickness 0.035)) (layer "dielectric 1" (type "core") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02)) (layer "B.Cu" (type "copper") (thickness 0.035)) '+m('B.Mask')+' (copper_finish "ENIG") (dielectric_constraints no))'
s=s.replace('(setup','(setup '+st,1); open(OUT,'w').write(s); print('saved',len(fps),'parts'); sys.stdout.flush(); os._exit(0)
