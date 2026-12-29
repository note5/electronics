# Switching simulation of the board: peak-current-mode TPS54331 model with the real R, C, L values. Usage: python3 buck.py
# Datasheet: Vref 0.8, gm 92 uS, gain 800, 12 A/V, 570 kHz, Rds 80 mohm, SS 2 uA, limit 5.8 A typ, min on 105 ns. Assumed: slope compensation 0.25 A/us, COMP offset 0.5 V, 45 uF left in C7-C9
import math,cmath,json,os
from multiprocessing import Pool
D=os.path.dirname(os.path.abspath(__file__)); L,DCR,CO,ESR=10e-6,.068,45e-6,.002; RT,RB=10e3,1.91e3; RZ,CZ,CP=30e3,1e-9,47e-12; CSS=10e-9; FS=570e3; VF,RON=.5,.08; SL=.25e6
def sim(a):
    vin,loads,T,start=a; dt=5e-9; per=round(1/FS/dt); il=0.; vc=0.; vz=0.; vcomp=.0; ss=0.; on=False; k=0; out=[]; t=0.; offs=.5; il0=0
    if start:   # begin in steady state
        ss=1.; vc=5*.998; il=loads[0][1]; vcomp=vz=offs+(il+.4+SL*1e-6)/12
    n=int(T/dt); io=0.; acc=[0]*5
    for i in range(n):
        if k==0: on=vcomp>offs+.013; ton=0   # 160 mA pulse skipping
        while loads and t>=loads[0][0]: io=loads.pop(0)[1]
        vo=(vc+ESR*(il-io)); iload=io if vo>.5 else io*max(vo,0)/.5
        if on:
            ton+=1
            if ton*dt>105e-9 and (il+SL*ton*dt>=12*(vcomp-offs) or il>5.8 or ton>=.93*per): on=False
        if on: v=vin-il*(RON+DCR)-vo
        elif il>0: v=-VF-il*DCR-vo
        else: v=0.
        il+=v/L*dt; il=max(il,0.) if not on else il; vc+=(il-iload)/CO*dt
        fb=vo*RB/(RT+RB); ie=92e-6*(min(.8,ss)-fb); ie=max(-7e-6,min(7e-6,ie)); iz=(vcomp-vz)/RZ; vcomp+=(ie-iz-(vcomp-offs)/8.7e6)/CP*dt; vz+=iz/CZ*dt; vcomp=max(0.,min(1.15,vcomp)); ss=min(1.,ss+2e-6/CSS*dt)
        if i%10==0: out.append((t,vo,il,vin if on else (-VF if il>0 else vo)))
        k=(k+1)%per; t+=dt
    return out
def loop(vin,io,co):
    ro=5/io; best=None; pm=None; pf=0
    for e in range(2000,6000):
        f=10**(e/1000); s=2j*math.pi*f; zo=1/(1/ro+s*co/(1+s*ESR*co)); zc=1/(1/8.7e6+s*CP+1/(RZ+1/(s*CZ))); he=1/(1+s/(math.pi*FS)/ .8+(s/(math.pi*FS))**2); g=12*zo*92e-6*zc*RB/(RT+RB)*he; m=abs(g)
        if m<1: return round(f/1000,1),round(180+math.degrees(cmath.phase(g)))
if __name__=='__main__':
    cases={'start_12V_3A':(12,[(0,3.)],7e-3,0),'start_24V_3A':(24,[(0,3.)],7e-3,0),'step_12V':(12,[(0,.5),(2e-4,3.),(6e-4,.5)],1.1e-3,1),'step_24V':(24,[(0,.5),(2e-4,3.),(6e-4,.5)],1.1e-3,1),'steady_12V':(12,[(0,3.)],8e-4,1),'steady_24V':(24,[(0,3.)],8e-4,1)}
    with Pool(6) as p: R=dict(zip(cases,p.map(sim,cases.values())))
    for n,r in R.items():
        json.dump(r,open(f'{D}/results/{n}.json','w'))
        if n[:5]=='start': v=[x[1] for x in r]; t10=next(x[0] for x in r if x[1]>.5); t90=next(x[0] for x in r if x[1]>4.5); print(n,f'final {sum(v[-2000:])/2000:.3f} V, overshoot {max(v)-5:.3f} V, rise {1e3*(t90-t10):.1f} ms, peak coil current {max(x[2] for x in r):.2f} A')
        elif n[:4]=='step': a=[x for x in r if 2e-4<=x[0]<6e-4]; b=[x for x in r if x[0]>=6e-4]; print(n,f'0.5 to 3 A: lowest {min(x[1] for x in a):.3f} V; 3 to 0.5 A: highest {max(x[1] for x in b):.3f} V')
        else: a=r[-3000:]; print(n,f'average {sum(x[1] for x in a)/len(a):.3f} V, ripple {1e3*(max(x[1] for x in a)-min(x[1] for x in a)):.1f} mV, coil {min(x[2] for x in a):.2f} to {max(x[2] for x in a):.2f} A')
    for co in (30e-6,45e-6,66e-6): print(f'loop with {co*1e6:.0f} uF:',{io:loop(24,io,co) for io in (.5,3)},'(crossover kHz, phase margin deg)')
