# Solar panel + perturb-and-observe tracker, for solar1. Single-diode model fitted to a typical 100 W, 36-cell panel. Usage: python3 sim-mppt.py  (writes data/mppt.json)
# Datasheet-style values: Voc 22.3 V, Isc 5.86 A, Vmp 18.2 V, Imp 5.49 A at 1000 W/m2 and 25 C. Assumed: Rsh 150 ohm, battery 13.0 V, converter 95 %, current +0.05 %/K, silicon band gap 1.12 eV.
import math,json,os
H=os.path.dirname(os.path.abspath(__file__)); VOC,ISC,VMP,IMP,RSH=22.3,5.86,18.2,5.49,150.; KQ=8.617e-5; T0=298.15; VB=13.0; EFF=.95
def cur(v,G,T,n,rs):
    vt=36*n*KQ*T; il=ISC*(1+rs/RSH)*(1+.0005*(T-T0))*G; vt0=36*n*KQ*T0; i0=(ISC-VOC/RSH)/(math.exp(VOC/vt0)-1)*(T/T0)**3*math.exp(1.12/KQ*(1/T0-1/T))
    lo,hi=-20.,il+1
    for _ in range(60):
        i=(lo+hi)/2; f=il-i0*(math.exp(min(700,(v+i*rs)/vt))-1)-(v+i*rs)/RSH-i
        if f>0: lo=i
        else: hi=i
    return (lo+hi)/2
def mpp(G,T,n,rs):
    a,b=5.,24.
    for _ in range(60):
        c,d=a+(b-a)*.382,a+(b-a)*.618
        if c*cur(c,G,T,n,rs)>d*cur(d,G,T,n,rs): b=d
        else: a=c
    return a,a*cur(a,G,T,n,rs)
best=min(((abs(mpp(1,T0,n/100,r/100)[0]-VMP)+abs(mpp(1,T0,n/100,r/100)[1]-VMP*IMP)/5,n/100,r/100) for n in range(100,150,5) for r in range(2,50,4)))
_,n,rs=best; p=lambda v,G=1,T=T0:v*cur(v,G,T,n,rs)
curve=lambda G,T:[(round(k*.1,2),round(max(0,p(k*.1,G,T)),2)) for k in range(0,226) if p(k*.1,G,T)>-.5]
HOT=T0+40; r={'fit':{'n':n,'Rs':rs},'battery_V':VB,'full':curve(1,T0),'cloud':curve(.35,T0),'hot':curve(1,HOT)}
for k,G,T in(('full',1,T0),('cloud',.35,T0),('hot',1,HOT)):
    v,w=mpp(G,T,n,rs); d=p(VB,G,T); r[k+'_mpp']=(round(v,2),round(w,1)); r[k+'_direct']=round(d,1); r[k+'_gain_pct']=round((w/d-1)*100,1); r[k+'_gain_after_converter_pct']=round((w*EFF/d-1)*100,1)
r['battery_A']={'direct':round(cur(VB,1,T0,n,rs),2),'tracked':round(r['full_mpp'][1]*EFF/VB,2)}
# tracker: 0.25 V step every 50 ms, cloud from 1000 to 350 W/m2 between 3 and 4 s, back between 6 and 7 s
v=VB; dv=.25; last=0; log=[]; got=best_=0
for k in range(200):
    t=k*.05; G=1-.65*(min(1,max(0,t-3))-min(1,max(0,t-6))); w=p(v,G); m=mpp(G,T0,n,rs); log.append((round(t,2),round(v,2),round(w,2),round(G,3),round(m[0],2),round(m[1],2)))
    if t>=1.5: got+=w; best_+=m[1]
    if w<last: dv=-dv
    last=w; v+=dv
r['track']=log; r['track_eff_pct']=round(100*got/best_,2); json.dump(r,open(H+'/data/mppt.json','w')); print({k:v for k,v in r.items() if k not in('full','cloud','hot','track')}); print([x[:3] for x in log[:30:3]])
