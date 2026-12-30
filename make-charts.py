# Draws the charts in each folder from the simulation results. Run 03-hot-plug-simulation/*.py 04-solar-mppt/sim-mppt.py and 05-prepaid-token/sim-token.py first. Needs matplotlib.
import json,os,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.ticker import FuncFormatter
H=os.path.dirname(os.path.abspath(__file__)); B=H+'/03-hot-plug-simulation/results/'; SOL=H+'/04-solar-mppt/data/mppt.json'
BLUE,ORG,GRN,INK,SOFT,GRID,AX='#2a78d6','#eb6834','#1baf7a','#191919','#666666','#e7e7e7','#c2c2c2'
plt.rcParams.update({'font.family':['Helvetica Neue','Arial'],'font.size':10,'text.color':INK,'axes.edgecolor':AX,'axes.labelcolor':SOFT,'xtick.color':SOFT,'ytick.color':SOFT,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.grid':True,'axes.grid.axis':'y','grid.color':GRID,'grid.linewidth':.8,'axes.axisbelow':True,'lines.linewidth':2,'lines.solid_joinstyle':'round','xtick.major.size':3,'ytick.major.size':0,'savefig.facecolor':'white'})
def fig(rows,h,title,sub,ratios=None):
    f,a=plt.subplots(rows,1,figsize=(6.8,h),sharex=rows>1,gridspec_kw={'height_ratios':ratios or [1]*rows,'hspace':.42}); f.subplots_adjust(left=.085,right=.965,top=1-.82/h,bottom=.52/h)
    f.text(.02,1-.2/h,title,fontsize=13,fontweight='bold',va='center'); f.text(.02,1-.46/h,sub,fontsize=10,color=SOFT,va='center'); return f,(a if rows>1 else a)
def lab(a,t): a.set_title(t,loc='left',fontsize=10,color=SOFT,pad=5)
def ref(a,y,t,x,ha='right'): a.axhline(y,color=SOFT,lw=1.5,ls=(0,(4,2.7)),zorder=1.5); a.text(x,y,t,color=INK,ha=ha,va='bottom',fontsize=10)
def dot(a,x,y,c): a.plot([x],[y],'o',ms=8,mfc=c,mec='white',mew=2,zorder=5,clip_on=False)
DIR={'buck-waveforms':'01-buck-converter-basics','hotplug-24v':'03-hot-plug-simulation','load-step':'03-hot-plug-simulation','token-layout':'05-prepaid-token','token-typos':'05-prepaid-token'}
def save(f,n): f.savefig(f"{H}/{DIR.get(n,'04-solar-mppt')}/images/{n}.png",dpi=200); plt.close(f); print(n)
J=lambda n:json.load(open(B+n+'.json')); R=lambda n:[(float(l.split()[0])*1e6-5,float(l.split()[1])) for l in open(B+n+'.txt')]
# 1. switch node and coil current, 12 V in, 3 A out
d=[x for x in J('steady_12V') if 4e-4<=x[0]<4.12e-4]; k=next(i for i in range(1,len(d)) if d[i][3]>5>d[i-1][3]); t0=d[k][0]; d=[x for x in d if t0-4e-7<=x[0]<=t0+5.6e-6]; t=[(x[0]-t0)*1e6 for x in d]
f,(a,b)=fig(2,4.3,'What the coil sees, cycle by cycle','Simulated board, 12 V in, 5 V and 3 A out, 570,000 cycles a second'); a.plot(t,[x[3] for x in d],color=BLUE); lab(a,'Voltage at the switch (V)'); a.set_yticks([0,4,8,12]); a.set_ylim(-1.5,13); b.plot(t,[x[2] for x in d],color=BLUE); lab(b,'Current in the coil (A)'); b.set_ylim(2.5,3.5); b.set_yticks([2.5,3,3.5]); b.set_xlabel('Time (millionths of a second)'); b.set_xlim(t[0],t[-1]); save(f,'buck-waveforms')
# 2. plugging in at 24 V
no,ye=R('hotplug_24V_no_C1'),R('hotplug_24V_with_C1'); cut=lambda p:[q for q in p if -3<=q[0]<=70]; no,ye=cut(no),cut(ye)
f,a=fig(1,3.9,'One capacitor keeps the chip under its limit','Voltage at the chip after plugging in 24 V through 1 m of cable, simulated'); ref(a,30,'Chip limit, 30 V',70)
a.plot(*zip(*no),color=ORG,label='Without C1'); a.plot(*zip(*ye),color=BLUE,label='With C1 (100 uF)')
for p,c,dy in ((no,ORG,1.2),(ye,BLUE,-3.6)): m=max(p,key=lambda q:q[1]); dot(a,*m,c); a.text(m[0]+1.6,m[1]+(0 if dy>0 else -.2),f'{m[1]:.1f} V peak',va='center' if dy>0 else 'bottom',fontsize=10)
a.set_ylim(0,43); a.set_xlim(-3,70); a.set_yticks([0,10,20,30,40]); a.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:.0f} V')); a.set_xlabel('Time after plugging in (millionths of a second)'); a.legend(frameon=False,loc='lower right',ncols=2,fontsize=10); save(f,'hotplug-24v')
# 3. load step
d=J('step_24V'); up=[x for x in d if 1e-4<=x[0]<=1.05e-3]; t=[x[0]*1e6-200 for x in up][::4]; v=[x[1] for x in up][::4]
f,a=fig(1,3.6,'A sudden load makes the output dip, then recover','Output voltage at 24 V in. The load jumps from 0.5 A to 3 A, then back. Simulated'); a.plot(t,v,color=BLUE); lo=min(zip(v,t)); hi=max(zip(v,t)); dot(a,lo[1],lo[0],BLUE); dot(a,hi[1],hi[0],BLUE); a.text(lo[1]+18,lo[0],f'{lo[0]:.2f} V',va='center'); a.text(hi[1]+18,hi[0],f'{hi[0]:.2f} V',va='center'); print('step',lo,hi)
a.set_ylim(4.4,5.6); a.set_yticks([4.4,4.7,5,5.3,5.6]); a.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:.1f} V')); a.set_xlim(t[0],t[-1]); a.set_xlabel('Time after the load jumps (millionths of a second)'); save(f,'load-step')
# 4. panel curves
M=json.load(open(SOL)); F=M['full']; VB=M['battery_V']; iv=[(v,w/v) for v,w in F if v>.5]; m=M['full_mpp']; dw=M['full_direct']
f,(a,b)=fig(2,5.0,'The battery picks the wrong point on the curve','100 W panel at 25 C in full sun, simulated'); a.plot(*zip(*iv),color=BLUE); lab(a,'Current (A)'); a.set_ylim(0,7); a.set_yticks([0,2,4,6]); b.plot(*zip(*F),color=BLUE); lab(b,'Power (W)'); b.set_ylim(0,118); b.set_yticks([0,25,50,75,100])
for x,y,ax in ((VB,dw/VB,a),(m[0],m[1]/m[0],a),(VB,dw,b),(m[0],m[1],b)): ax.vlines(x,0,y,color=AX,lw=1); dot(ax,x,y,BLUE)
a.text(VB,dw/VB+.35,f'{dw/VB:.1f} A',ha='center',va='bottom'); a.text(m[0]+.35,m[1]/m[0]+.25,f'{m[1]/m[0]:.1f} A',va='bottom'); b.text(VB-.45,dw+2,f'Held at 13 V: {dw:.0f} W',ha='right',va='bottom'); b.text(m[0],m[1]+4,f'Best point, {m[0]:.0f} V: {m[1]:.0f} W',ha='center',va='bottom'); b.set_xlim(0,23.5); b.set_xlabel('Panel voltage (V)'); save(f,'panel-curves')
# 5. sun, cloud, heat
f,a=fig(1,4.0,'Clouds shrink the hill, heat moves it left','Power against voltage for the same 100 W panel, simulated')
for k,c,n in (('full',BLUE,'Full sun, 25 C'),('hot',ORG,'Full sun, 65 C'),('cloud',GRN,'Cloud (35% sun), 25 C')):
    a.plot(*zip(*M[k]),color=c,label=n); x,y=M[k+'_mpp']; dot(a,x,y,c); a.text(x-(0 if k=='full' else .5),y+(4 if k!='cloud' else 2),f'{y:.0f} W at {x:.1f} V',ha='center' if k=='full' else 'right',va='bottom')
a.set_ylim(0,118); a.set_yticks([0,25,50,75,100]); a.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:.0f} W')); a.set_xlim(0,23.5); a.set_xlabel('Panel voltage (V)'); a.legend(frameon=False,loc='upper left',fontsize=10); save(f,'panel-sun-cloud-heat')
# 6. tracker over time
T=[x for x in M['track'] if x[0]<=9]; t=[x[0] for x in T]; f,a=fig(1,3.8,'The tracker follows the panel through a cloud','Panel power with one 0.25 V step every 50 ms, simulated'); a.plot(t,[x[5] for x in T],color=ORG,label='Most the panel can give'); a.plot(t,[x[2] for x in T],color=BLUE,label='What the tracker gets'); a.set_ylim(0,118); a.set_yticks([0,25,50,75,100]); a.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:.0f} W')); a.set_xlim(0,9); a.set_xlabel('Time (seconds)'); a.legend(frameon=False,loc='lower left',fontsize=10); save(f,'tracker-cloud')
# 7. prepaid token: bit layout and what a one-digit typo does
import importlib.util as iu; sp=iu.spec_from_file_location('tok',H+'/05-prepaid-token/sim-token.py'); K=iu.module_from_spec(sp); sp.loader.exec_module(K)
from matplotlib.patches import FancyBboxPatch
D=json.load(open(H+'/05-prepaid-token/data/token.json')); f,a=fig(1,3.7,'What the 66 bits hold','A 50.0 kWh token before scrambling. Model with a made-up key'); a.axis('off'); a.set_xlim(0,22); a.set_ylim(-1.9,3.05); C=['#8a8a8a']*6+['#8a63d2']*4+[BLUE]*24+[GRN]*16+[ORG]*16
for k,b in enumerate(D['bits']): x,y=k%22,2-k//22; a.add_patch(FancyBboxPatch((x+.1,y+.1),.8,.8,boxstyle='round,pad=0,rounding_size=.12',fc=C[k]+'26',ec=C[k],lw=1)); a.text(x+.5,y+.47,b,ha='center',va='center',fontsize=11)
for i,(n,c) in enumerate((('Class and type (6)','#8a8a8a'),('Random (4)','#8a63d2'),('Minute bought (24)',BLUE),('Units (16)',GRN),('Checksum (16)',ORG))): x,y=(i%3)*7.4+.1,-.65-(i//3)*.75; a.add_patch(FancyBboxPatch((x,y-.2),.4,.4,boxstyle='round,pad=0,rounding_size=.08',fc=c,ec='none')); a.text(x+.65,y,n,va='center',fontsize=10)
save(f,'token-layout')
t,p=D['token'],int(D['bits'],2); n=[]
for i in range(20):
    for d in '0123456789':
        if d!=t[i]:
            r=K.Meter(K.A).enter(t[:i]+d+t[i+1:]); assert r[0]=='REJECTED'
            if r[1] is not None: n.append(bin(r[1]^p).count('1'))
from collections import Counter; c=Counter(n); print('typos',len(n),'of 180 fit in 66 bits, mean',sum(n)/len(n),min(n),max(n))
f,a=fig(1,3.7,'One wrong digit scrambles about half the bits',f'Every one-digit typo of the example token that still fits in 66 bits ({len(n)} of 180)'); a.bar(list(c),list(c.values()),width=.8,color=BLUE); a.set_xlabel('Bits that come out wrong, out of 66'); a.set_ylabel('Number of typos'); a.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True)); save(f,'token-typos')
