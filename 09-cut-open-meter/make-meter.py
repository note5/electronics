# "What clicks inside a prepaid meter": the 3D pictures. Usage: Blender -b --factory-startup --python make-meter.py -- OUT_DIR FROM TO STEP [SCALE]   (frames at 30 per second). Captions, labels and sound are added later.
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from cut3d import *; import cut3d
A=sys.argv[sys.argv.index('--')+1:]; OUT=A[0]; F0,F1,ST=map(int,A[1:4]); SC=float(A[4]) if len(A)>4 else 1.
bpy.ops.wm.read_factory_settings(use_empty=True); sc,cam=stage((int(1080*SC),int(1920*SC)),int(os.environ.get('SAMPLES','24')))
TL=json.load(open(H+'/timing.json')); S,E=TL['start'],TL['end']; W=TL['word']   # start and end of each line, and the times of a few words
WALL=mat('wall','#5a3fe0',.7); BASE=mat('base','#f5476b',.6); WHITE=mat('white','#e2dfd8',.38); IN=mat('in','#c9c6d8',.5); DARK=mat('dark','#23233a',.45); BRASS=mat('brass','#d9a02e',.28,1.); COP=mat('cop','#e07a3c',.25,1.); STEEL=mat('steel','#c8ccd6',.25,1.); SIL=mat('sil','#f2f4fa',.15,1.); SLOT=mat('slot','#15151f',.6)
LIVE=mat('live','#8a4a22',.4); NEU=mat('neu','#2563eb',.4); PCB=mat('pcb','#0f8a55',.4); CHIP=mat('chip','#16161f',.4,0,0,'#c6ff3d'); LCD=mat('lcd','#a9c98a',.35,0,.25); INK=mat('ink','#1c2a16',.7); RED=mat('red','#ff4b3a',.35); WIND=mat('wind','#d9742b',.3,.6,0,'#ffb020'); DOT=mat('dot','#ffd21f',.4,0,3.); BULB=mat('bulb','#fff3c4',.2,0,0,'#ffd76a'); LASER=mat('laser','#7dff1a',.5,0,1.3); KEY=mat('key','#3a3a55',.4); LIME=mat('lime','#c6ff3d',.4)
rbox((0,3.2,0),(60,1,90),WALL,.01); light((-14,-22,16),(0,0,0),4100,8,(1,.96,.9)); light((16,-18,2),(0,0,-1),1300,12,(.8,.86,1)); light((0,-10,-18),(0,0,-2),600,10,(1,.8,.85))
# meter: tray, cover, screen, keypad
tray=rbox((0,1.35,0),(10,2.7,14.4),WHITE,.55); cut(tray,(0,.7,0),(9.2,2.8,13.6)); rbox((0,2.32,0),(9.15,.12,13.55),IN,.02)
cov=empty('cov'); c=rbox((0,-1.0,0),(10,2.0,14.4),WHITE,.55,cov); cut(c,(0,.2,0),(9.2,2.6,13.6)); cut(c,(0,-2,4.9),(6.2,2,2.0))
for o in list(bpy.data.objects):
    if o.hide_render and o.parent is None and o.location.y<=.25 and o.location.y!=.7: o.parent=cov
cov2=[rbox((-2.1+1.4*k,-2.08,1.7-1.25*j),(1.05,.3,.9),KEY,.12,cov) for j in range(4) for k in range(3)]
for j in range(4):
    for k in range(3): text('123456789C0E'[j*3+k],(-2.1+1.4*k,-2.25,1.7-1.25*j),.55,WHITE,cov)
for j in range(4): rbox((3.1,-2.03,1.7-1.25*j),(1.5,.08,.16),IN,.03,cov)
for x in (-3.6,3.6): screw((x,-2.02,-6.1),.42,STEEL,SLOT,cov)
scr=empty('scr'); rbox((0,.75,4.9),(6.6,.5,2.3),DARK,.12); rbox((0,.45,4.9),(6.0,.12,1.8),LCD,.05); num=text('0.02',(.1,.36,4.95),1.35,INK,None,'/System/Library/Fonts/Menlo.ttc'); unit=text('kWh',(2.35,.36,4.42),.45,INK)
# terminals and cables
rbox((0,1.45,-5.35),(8.7,1.6,2.0),DARK,.15); X=(-3.2,-1.07,1.07,3.2)
for x,m in zip(X,(LIVE,NEU,NEU,LIVE)): rbox((x,.75,-5.35),(1.35,.9,1.35),BRASS,.12); screw((x,.24,-5.25),.42,STEEL,SLOT,None,.4+x*.3); tube([(x,1.1,-6.0),(x,1.1,-8),(x*1.05,1.0,-11),(x*1.1,1.1,-20)],.52,m)
tube([(-1.07,.95,-4.5),(-1.07,.95,-4.1),(1.07,.95,-4.1),(1.07,.95,-4.5)],.12,STEEL,None,False)
# shunt and relay
rbox((-3.2,1.0,-3.9),(1.05,.3,1.9),COP,.05); rbox((-3.2,1.0,-2.35),(1.05,.34,1.3),SIL,.04); rbox((-3.2,1.0,-1.15),(1.05,.3,1.3),COP,.05); rbox((-1.45,1.0,-.75),(4.5,.3,.5),COP,.05)
for z in (-3.05,-1.7): tube([(-3.0,.8,z),(-2.3,.7,z+.3),(-1.9,1.2,1.2)],.07,mat('sense','#ffd21f',.4) if z<-2 else mat('sense2','#f3f1ea',.4))
cyl((.45,1.0,-.44),.3,.16,SIL,'Z'); rbox((3.2,1.0,-2.6),(1.05,.3,4.4),COP,.05)
arm=empty('arm',(3.2,1.0,-.1)); rbox((-1.55,0,0),(3.7,.26,.34),BRASS,.05,arm); cyl((-2.75,0,-.2),.3,.16,SIL,'Z',arm); cyl((0,0,0),.36,.7,STEEL,'Y',arm)
mag=empty('mag',(0,1.05,-2.55)); cyl((0,0,0),.55,3.3,STEEL,'X',mag); [cyl((x,0,0),1.0,.22,DARK,'X',mag) for x in (-1.45,1.45)]; [helix(-1.25,1.25,r,16,.085,WIND,mag) for r in (.72,.86)]
push=empty('push',(2.1,.95,-1.6)); rbox((0,0,0),(.42,.55,2.5),RED,.1,push); rbox((-.18,0,-1.0),(.7,.6,.5),RED,.1,push)
# board
rbox((0,1.75,3.35),(8.5,.22,5.6),PCB,.05); rbox((-1.4,1.45,2.1),(1.9,.4,1.9),CHIP,.06); text('METER',(-1.4,1.23,2.1),.36,IN)
for s in (-1,1):
    for k in range(6): rbox((-1.4+s*1.1,1.58,1.45+k*.26),(.4,.08,.12),SIL,.01); rbox((-2.05+k*.26,1.58,2.1+s*1.1),(.12,.08,.4),SIL,.01)
cyl((2.0,1.0,2.2),.62,1.2,mat('capm','#1f3fa8',.3),'Y'); cyl((2.0,.38,2.2),.55,.06,STEEL,'Y'); cyl((3.4,1.15,2.5),.4,.9,mat('capm2','#1f3fa8',.3),'Y'); [rbox((.45+.45*(k%2),1.55,1.2+.42*(k//2)),(.3,.16,.2),(BRASS,DARK)[k%2],.02) for k in range(6)]
for x in (-3.8,3.8): screw((x,1.6,.95),.24,STEEL,SLOT)
# lamp above the meter
tube([(0,1.0,40),(0,1.0,14.6)],.12,DARK,None,False); cyl((0,1.0,14.0),.62,1.3,BRASS,'Z'); lamp=lathe([(1.6*math.sin(math.pi*k/40)+.001,-.35-1.6*math.cos(math.pi*k/40)) for k in range(27)]+[(.62+.86*(1-sm(0,1,k/12)),.45+1.5*k/12) for k in range(1,13)],BULB,(0,1.0,11.7)); ll=bpy.data.lights.new('b','POINT'); ll.color=(1,.82,.45); ll.shadow_soft_size=1.5; lo=bpy.data.objects.new('b',ll); sc.collection.objects.link(lo); lo.location=(0,-2.2,11.4)
# cutting line that runs around the case
R=[(-5.08,-.0,-7.28),(-5.08,-.0,7.28),(5.08,-.0,7.28),(5.08,-.0,-7.28),(-5.08,-.0,-7.28)]; las=tube(R,.2,LASER,None,False); tip=ball((0,0,0),.5,mat('tip','#ffffff',.4,0,4.))
# current dots
P=[(-3.52,.45,-19),(-3.3,.42,-7.4),(-3.2,.12,-5.2),(-3.2,.66,-4.2),(-3.2,.66,-.75),(.45,.66,-.75),(.45,.66,-.1),(3.2,.6,-.1),(3.2,.66,-4.2),(3.2,.12,-5.2),(3.3,.42,-7.4),(3.52,.45,-19)]; LN=[math.dist(a,b) for a,b in zip(P,P[1:])]; TOT=sum(LN); GAP=sum(LN[:5])
def along(s):
    for a,b,l in zip(P,P[1:],LN):
        if s<=l: return mixv(a,b,s/l)
        s-=l
    return P[-1]
dots=[ball((0,0,0),.17,DOT) for _ in range(46)]
# kettle, on its own set
K=(60,0,0); rbox((60,8,0),(60,1,90),mat('w2','#ff8a3d',.7),.01); rbox((60,-4,-5.6),(60,25,1),mat('t2','#ffb25e',.55),.01)
lathe([(.02,-4.3),(3.1,-4.3),(3.3,-4.0),(3.2,-2),(2.7,.6),(2.15,2.2),(2.0,2.5),(1.2,2.9),(.02,3.0)],STEEL,(60,0,0)); lathe([(3.35,-5.0),(3.5,-4.7),(3.4,-4.3),(.02,-4.3)],DARK,K); ball((60,0,3.2),.42,DARK); tube([(62.0,-.2,2.2),(64.4,-.3,2.4),(65.1,-.3,.2),(63.2,-.2,-3.0)],.38,DARK); cyl((57.4,-.3,1.3),.75,2.0,STEEL,'X',None,.05,48,.35); sw=rbox((63.4,-1.0,-4.35),(.9,.5,.35),RED,.1)
steam=[ball((0,0,0),.5,mat('st','#ffffff',.9,0,.4,None,.35)) for _ in range(7)]
# vote set: breaker and phone charger
rbox((120,8,0),(60,1,90),mat('w3','#12b5a0',.7),.01); rbox((120,-4,-4.6),(60,25,1),mat('t3','#0e9b8a',.5),.01); vb=empty('vb',(116.9,0,-1.0)); vc=empty('vc',(123.3,0,-1.6))
rbox((0,0,0),(3.0,2.6,6.0),WHITE,.25,vb); rbox((0,-1.4,.1),(2.2,.7,2.4),IN,.15,vb); rbox((0,-2.0,.65),(1.1,1.5,.8),DARK,.15,vb,(.5,0,0)); [screw((0,-1.32,z),.42,STEEL,SLOT,vb) for z in (2.3,-2.3)]; rbox((0,-1.33,-1.35),(1.5,.06,.3),RED,.02,vb)
rbox((0,0,0),(4.0,3.2,4.4),WHITE,.7,vc); rbox((0,-1.62,-.2),(1.5,.12,.62),DARK,.05,vc); rbox((0,-1.7,-.05),(1.1,.1,.18),mat('usb','#2f7bff',.4),.02,vc); [rbox((x,1.0,2.7),(.45,.7,1.6),BRASS,.08,vc) for x in (-1.1,1.1)]; rbox((0,-.6,2.8),(.45,.9,2.0),BRASS,.08,vc)
light((106,-22,16),(120,0,0),4100,9,(1,.96,.9)); light((134,-18,4),(120,0,-1),1800,12); light((46,-22,16),(60,0,0),4100,9,(1,.96,.9)); light((74,-18,4),(60,0,-1),1800,12)
CLK,FLIP,PULSE=W['click'],W['flip'],W['pulse']; ON=W['back']; CUT0,CUT1=S[1],E[1]+1.0
def lcd(t):
    if t<S[1]: return '0.02' if t<CLK-1.2 else '0.01' if t<CLK-.35 else '0.00'
    if t<S[5]: return '8.41'
    if t<S[6]: return f'{max(0.07,8.41-(t-S[5])*1.7):.2f}'
    if t<S[9]: return '0.00' if t>W['zero'] else f'{max(0,.07-(t-S[6])*.09):.2f}'
    n=int(20*sm(S[9]+.1,W['digits']+.5,t)); d='58203741960482175530'[:n]
    return ('45.60' if t>ON else (d[-8:] if n else '0.00'))
def openq(t):   # 0 = contacts together, 1 = apart
    if t<S[1]: return sm(CLK,CLK+.07,t)
    if t<S[9]: return sm(FLIP,FLIP+.10,t)
    return 1-sm(ON,ON+.09,t)
def cams(t):   # shots: start, end, from, to, look from, look to, lens
    for a,b,p,q,u,v,z in SH:
        if a<=t<b: k=sm(a,b,t); return mixv(p,q,k),mixv(u,v,k),z
    a,b,p,q,u,v,z=SH[-1]; return q,v,z
SH=[(0,S[1],(-9,-50,6),(-5,-42,3.5),(0,0,4.0),(0,0,2.6),50),
(S[1],S[2]-.05,(-14,-40,5),(9,-38,3),(0,0,.4),(0,0,.0),50),
(S[2],S[3]-.05,(-8,-24,-3),(3,-19,-7),(0,.8,-4.9),(-.3,.8,-5.0),50),
(S[3],S[4],(-9,-19,-1),(-6,-15,-.2),(-1.6,1,-2.7),(-2.2,1,-2.4),50),
(S[4],W['few']-.12,(55,-33,3),(57,-30,2),(60.4,0,-.6),(60.4,0,-.6),50),
(W['few']-.12,S[5],(1,-16,-1),(-4,-13,-1.4),(-1.8,1,-2.2),(-2.4,1,-2.2),50),
(S[5],S[6],(5,-24,5),(-4,-21,4),(0,1,3.5),(-.2,1,3.4),50),
(S[6],S[7],(7,-20,0),(3,-15,-2.4),(.3,1,0),(.3,1,-1.9),50),
(S[7],S[8],(-3,-13,1.6),(-1.5,-11,1.0),(1.0,1,-.9),(.9,1,-.7),50),
(S[8],S[9],(8,-22,0),(-6,-20,-1.5),(.2,1,-1.6),(.2,1,-1.7),50),
(S[9],W['digits']+.55,(2,-19,6),(0,-16,5),(0,.6,4.3),(0,.6,4.5),50),
(W['digits']+.55,S[10],(-6,-46,4),(-3,-52,5),(0,1,1.5),(0,1,3.2),50),
(S[10],1e9,(118,-34,3.4),(120,-31.5,2.4),(120.1,0,-1.4),(120.1,0,-2.0),50)]
SENS={'term':(-3.2,.2,-5.25),'shunt':(-3.2,.8,-2.35),'chip':(-1.4,1.2,2.1),'mag':(.2,.1,-2.4),'gap':(.45,.6,-.35),'brk':(116.9,-1.5,-4.2),'chg':(123.3,-1.5,-4.2),'dotc':(-3.2,.6,-3.0)}
META={}
def pose(t):
    op=openq(t); arm.rotation_euler=(0,.27*op,0); push.location=(2.1,.95,-1.6+.32*op); num.data.body=lcd(t); unit.hide_render=S[9]+.1<t<ON
    c=sm(CUT0+.02,CUT0+.85,t); las.data.bevel_factor_end=max(.001,c); L=0 if t<CUT0 or t>CUT1-.25 else 1; las.hide_render=tip.hide_render=not L
    s=c*43.4; k=0
    for a,b in zip(R,R[1:]):
        l=math.dist(a,b)
        if s<=l: tip.location=mixv(a,b,s/l); break
        s-=l
    f=sm(CUT0+.95,CUT1+.25,t); g=f*f; cov.location=(13*g,-9*f,2.5*math.sin(f*2)); cov.rotation_euler=(0,0,.9*f); hid=t>=S[2]-.05
    for o in cov.children: 
        if not o.hide_viewport: o.hide_render=hid
    if t<S[1] : sh=.05*math.exp(-(t-CLK)*9)*math.sin((t-CLK)*90) if t>=CLK else 0; cov.location=(sh,0,0)
    power=1-op; ll.energy=2600*power; glow('bulb',1.1*power); glow('lcd',.35)
    p=0
    for a,b in ((PULSE,FLIP+.05),(ON-.45,ON+.05)): p=max(p,sm(a,a+.12,t)*(1-sm(b,b+.25,t)))
    glow('wind',1.1*p); glow('chip',.55*(.5+.5*math.sin(t*20)) if S[5]<t<S[6] else 0)
    v=9 if W['few']-.2<t<S[5] else 4.5; show=t>=S[2]-.1 and t<S[10]
    for i,o in enumerate(dots):
        q=(i/len(dots)*TOT+t*v)%TOT; o.hide_render=not show or (op>.5 and q>GAP-.3)
        if op>.5 and q<=GAP: q=(i/len(dots)*TOT+FLIP*v)%TOT; o.hide_render=o.hide_render or q>GAP-.3
        o.location=along(q)
    for i,o in enumerate(steam): u=(t*.5+i/7)%1; o.location=(56.4-.8*u+.3*math.sin(i*2+u*5),-.3,1.6+4.5*u); r=.35+1.1*u; o.scale=(r,r,r); o.hide_render=t<S[4]+.5
    vb.rotation_euler=(0,0,.35*math.sin(t*1.3)); vc.rotation_euler=(0,0,-.35*math.sin(t*1.3+.6)); vb.location.z=-1.0+.12*math.sin(t*3); vc.location.z=-1.6+.12*math.sin(t*3+1.5)
    look(cam,*cams(t)); bpy.context.view_layer.update()
os.makedirs(OUT,exist_ok=True)
for n in range(F0,F1,ST):
    pose(n/30); META[n]={k:proj(sc,cam,v) for k,v in SENS.items()}
    if os.environ.get('META')!='only' and not os.path.exists(f'{OUT}/{n:05d}.png'): sc.render.filepath=f'{OUT}/{n:05d}.png'; bpy.ops.render.render(write_still=True)
json.dump(META,open(f'{OUT}/meta-{F0:05d}.json','w'))
