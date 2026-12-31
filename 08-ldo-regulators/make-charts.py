# Charts for the five LDO posts, drawn from results/ldo.json. Usage: python make-charts.py  (needs matplotlib). Writes images/*.png at 2x for a 680 px column.
import json,os,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.ticker import FuncFormatter as FF
H=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(H+'/results/ldo.json'))
BLUE,ORG,GRN,INK,SOFT,GRID,AX='#2a78d6','#eb6834','#1baf7a','#191919','#666666','#e7e7e7','#c2c2c2'
plt.rcParams.update({'font.family':['Helvetica Neue','Arial'],'font.size':10,'text.color':INK,'axes.edgecolor':AX,'axes.labelcolor':SOFT,'xtick.color':SOFT,'ytick.color':SOFT,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.grid':True,'axes.grid.axis':'y','grid.color':GRID,'axes.axisbelow':True,'ytick.major.size':0,'lines.linewidth':2})
def fig(h,title,sub,left=.085):
    f,a=plt.subplots(figsize=(6.8,h)); f.subplots_adjust(left=left,right=.965,top=1-.82/h,bottom=.55/h); f.text(.02,1-.2/h,title,fontsize=13,fontweight='bold',va='center'); f.text(.02,1-.46/h,sub,fontsize=10,color=SOFT,va='center'); return f,a
def save(f,n): f.savefig(f'{H}/images/{n}.png',dpi=200); plt.close(f); print(n)
unit=lambda u,d=0:FF(lambda v,_:f'{v:.{d}f} {u}')
f,a=fig(3.7,'From 5 V, half an amp is already a lot','Chip temperature in a box at 40 C, 3.3 V out, 100 degrees per watt, calculated')
x=[k/100 for k in range(101)]; y=[40+1.7*100*i for i in x]; n=sum(v<=150 for v in y); a.plot(x[:n],y[:n],color=BLUE,lw=2); a.plot(x[n-1:],y[n-1:],color=ORG,lw=2,ls=(0,(4,2.7)))
a.axhline(150,color=SOFT,lw=1.5,ls=(0,(4,2.7))); a.text(.01,154,'Shuts off at about 150 C',va='bottom'); a.plot([.5],[125],'o',ms=8,mfc=BLUE,mec='white',mew=2,zorder=5); a.text(.52,116,'0.5 A, 125 C',va='center'); a.text(.99,160,'never gets here',ha='right',color=SOFT)
a.set_xlim(0,1); a.set_ylim(20,220); a.set_yticks([40,80,120,160,200]); a.yaxis.set_major_formatter(unit('C')); a.xaxis.set_major_formatter(unit('A',1)); a.set_xlabel('Current to the load'); save(f,'ldo-heat')
f,a=fig(3.7,'Two chips share the heat','How much hotter each chip gets than the air around it, calculated'); T=D['one_or_two']
for g,k in enumerate(('most','normal')):
    for i,(v,c,l) in enumerate(((T[k]['one chip'],ORG,'One chip for everything'),(T[k]['two chips'][0],BLUE,'Two chips: WiFi side'),(T[k]['two chips'][1],GRN,'Two chips: radio side'))): X=g+(i-1)*.25; a.bar(X,v,.22,color=c,label=l if g==0 else None); a.text(X,v+3,f'{v} C',ha='center',va='bottom')
a.set_xticks([0,1],['Highest load','Normal load']); a.set_ylim(0,195); a.set_yticks([0,50,100,150]); a.yaxis.set_major_formatter(unit('C')); a.legend(frameon=False,loc='upper right'); save(f,'ldo-one-or-two')
f,a=fig(3.7,'Below 3.5 V the output follows the battery','3.3 V output while the radio sends, 0.15 A, worst case dropout, calculated'); R=D['battery_board_at_0.15A']; x=[float(k) for k in R]
a.plot(x,x,color=SOFT,lw=1.5,ls=(0,(4,2.7)),label='Cell'); a.plot([3,3.5,4.2],[2.8,3.3,3.3],color=BLUE,lw=2,label='Board'); a.axhline(2.7,color=ORG,lw=1.5); a.text(4.19,2.73,'Lowest the parts accept, 2.7 V',ha='left',va='bottom'); a.plot([3.5],[3.3],'o',ms=8,mfc=BLUE,mec='white',mew=2,zorder=5)
a.set_xlim(4.2,3.0); a.set_ylim(2.5,4.3); a.set_yticks([2.5,3,3.5,4]); a.yaxis.set_major_formatter(unit('V',1)); a.xaxis.set_major_formatter(unit('V',1)); a.set_xlabel('Cell voltage, full on the left'); a.legend(frameon=False,loc='upper right'); save(f,'ldo-dropout')
f,a=fig(3.5,'The regulator can use far more than the board','Current while asleep, each step on the scale is ten times more',.24); a.grid(False); a.xaxis.grid(True,color=GRID)
for k,(l,v,c,t) in enumerate((('Rest of the board',6,SOFT,'6 uA'),('AMS1117-3.3',5000,ORG,'5,000 uA'),('AP7361C-33',60,BLUE,'60 uA'),('TPS7A0233',.025,GRN,'0.025 uA'))): a.plot([.01,v],[3-k]*2,color=c,lw=2); a.plot([v],[3-k],'o',ms=10,color=c); a.text(v*1.5,3-k,t,va='center')
a.set_xscale('log'); a.minorticks_off(); a.set_xlim(.01,60000); a.set_xticks([.01,.1,1,10,100,1000,10000],['0.01','0.1','1','10','100','1,000','10,000']); a.set_ylim(-.5,3.5); a.set_yticks([3,2,1,0],['Rest of the board','AMS1117-3.3','AP7361C-33','TPS7A0233'],color=INK); a.set_xlabel('Microamps'); save(f,'ldo-sleep')
f,a=fig(2.7,'Aiming for the middle leaves room for errors','Output with 100k and 47k, 1% resistors, worst case, calculated',.05); a.grid(False); J=D['adjustable']; a.set_yticks([]); a.spines['left'].set_visible(False)
a.axvspan(3.4,4.4,ymin=.25,ymax=.6,color='#d8efe5'); a.text(3.41,.68,'What the modem takes, 3.4 to 4.4 V',va='center'); a.plot([J['lowest'],J['highest']],[.42]*2,color=BLUE,lw=9,solid_capstyle='butt'); a.text(3.88,.12,f"{J['lowest']} to {J['highest']} V",ha='center',va='center'); a.plot([J['swapped']],[.42],'o',ms=10,color=ORG); a.text(J['swapped'],.68,'Swapped, 1.82 V',ha='center',va='center')
a.set_xlim(1.5,4.6); a.set_ylim(0,1); a.xaxis.set_major_formatter(unit('V',1)); save(f,'ldo-adjust')
