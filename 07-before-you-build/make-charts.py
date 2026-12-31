# Charts for the four posts, drawn from results/choices.json. Usage: python make-charts.py  (needs matplotlib). Writes images/*.png at 2x for a 680 px column.
import json,os,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.ticker import FuncFormatter as FF
H=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(H+'/results/choices.json'))
BLUE,ORG,GRN,INK,SOFT,GRID,AX='#2a78d6','#eb6834','#1baf7a','#191919','#666666','#e7e7e7','#c2c2c2'
plt.rcParams.update({'font.family':['Helvetica Neue','Arial'],'font.size':10,'text.color':INK,'axes.edgecolor':AX,'axes.labelcolor':SOFT,'xtick.color':SOFT,'ytick.color':SOFT,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.grid':True,'axes.grid.axis':'y','grid.color':GRID,'axes.axisbelow':True,'ytick.major.size':0,'lines.linewidth':2})
def fig(h,title,sub,left=.085):
    f,a=plt.subplots(figsize=(6.8,h)); f.subplots_adjust(left=left,right=.965,top=1-.82/h,bottom=.55/h); f.text(.02,1-.2/h,title,fontsize=13,fontweight='bold',va='center'); f.text(.02,1-.46/h,sub,fontsize=10,color=SOFT,va='center'); return f,a
def save(f,n): f.savefig(f'{H}/images/{n}.png',dpi=200); plt.close(f); print(n)
unit=lambda u,d=0:FF(lambda v,_:f'{v:.{d}f} {u}'); T=1.754; C=D['coil']
def wave(a,n,c,l): w=C[n]['wave']*3; a.plot([k*T/100 for k in range(300)],w,color=c,label=l)
f,a=fig(3.8,'A bigger coil gives a smoother current','Coil current over three cycles at 24 V in, 5 V and 3 A out, calculated')
for n,c,l in (('2.2uH_ideal',ORG,'2.2 uH'),('10uH_5.5A',BLUE,'10 uH (ours)'),('22uH_ideal',GRN,'22 uH')): wave(a,n,c,l)
a.set_ylim(0,6); a.set_yticks([0,2,4,6]); a.yaxis.set_major_formatter(unit('A')); a.set_xlim(0,3*T); a.set_xlabel('Time (millionths of a second)'); a.legend(frameon=False,loc='upper right',ncols=3); save(f,'coil-ripple')
f,a=fig(3.8,'Past its limit, the same coil lets the current spike','10 uH coils rated 5.5 A and 3 A on the same board, calculated with a simple model')
wave(a,'10uH_3.0A',ORG,'Rated 3 A'); wave(a,'10uH_5.5A',BLUE,'Rated 5.5 A (ours)'); a.set_ylim(2,4.2); a.set_yticks([2,2.5,3,3.5,4]); a.yaxis.set_major_formatter(unit('A',1)); a.set_xlim(0,3*T); a.set_xlabel('Time (millionths of a second)'); a.legend(frameon=False,loc='upper right',ncols=2); save(f,'coil-limit')
f,a=fig(3.8,'Less capacitance, deeper dip','Output voltage when the load jumps from 0.5 A to 3 A at 24 V in, simulated'); K=D['caps']
for n,c,dx in (('45uF',BLUE,14),('15uF',ORG,-10)):
    w=K[n]['wave']; t=[k-20 for k in range(len(w))]; a.plot(t,w,color=c,label=n.replace('uF',' uF left')); i=w.index(min(w)); a.plot([t[i]],[w[i]],'o',ms=8,mfc=c,mec='white',mew=2,zorder=5); a.text(t[i]+(5 if n=='45uF' else -4),w[i]-.012,f'{K[n]["lowest_V"]:.2f} V',ha='left' if n=='45uF' else 'right',va='top')
a.set_xlim(-20,200); a.set_ylim(4.38,5.05); a.set_yticks([4.4,4.6,4.8,5]); a.yaxis.set_major_formatter(unit('V',1)); a.set_xlabel('Time after the load jumps (millionths of a second)'); a.legend(frameon=False,loc='lower right'); save(f,'capacitor-dip')
f,a=fig(3.6,'A longer loop pushes the chip over its limit','What the chip sees at 24 V in when 3 A stops in 20 ns. Rough estimate, 0.6 nH per mm'); L=D['loop']; x=range(4); v=[r['chip_sees_V'] for r in L.values()]
a.bar(x,[i-20 for i in v],bottom=20,width=.5,color=[BLUE if i<30 else ORG for i in v]); a.axhline(30,color=SOFT,lw=1.5,ls=(0,(4,2.7))); a.text(-.45,30.15,'Chip limit, 30 V',va='bottom'); [a.text(i,j+.2,f'{j:.1f} V',ha='center',va='bottom',fontweight='bold',bbox=dict(fc='white',ec='none',pad=1)) for i,j in zip(x,v)]
a.set_xticks(list(x),[f"{r['around_mm']:.0f} mm"+(' (ours)' if k=='our board' else '') for k,r in L.items()]); a.set_ylim(20,37); a.set_yticks([20,24,28,32,36]); a.yaxis.set_major_formatter(unit('V')); a.set_xlabel('Distance around the loop. The axis starts at 20 V'); save(f,'loop-kick')
f,a=fig(3.5,'The diode is half of the heat','Loss in each part at 24 V in, 5 V and 3 A out, calculated',.2); a.grid(False); a.xaxis.grid(True,color=GRID); P=D['heat']; n=(('Diode or\nsecond switch','low_side_W'),('Coil','coil_W'),('Chip','chip_W'))
for k,(t,key) in enumerate(n):
    for s,(w,c) in enumerate((('diode_24V',ORG),('switch_24V',BLUE))): y=2-k+(.18 if s==0 else -.18); a.barh(y,P[w][key],height=.32,color=c,label=('With a diode (ours)','With a second switch')[s] if k==0 else None); a.text(P[w][key]+.02,y,f'{P[w][key]:.2f} W',va='center')
a.set_yticks([2,1,0],[t for t,_ in n],color=INK); a.set_xlim(0,1.35); a.set_xlabel('Watts turned into heat'); a.legend(frameon=False,loc='lower right'); save(f,'losses')
