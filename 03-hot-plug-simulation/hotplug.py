# Plugging a live supply into the board (ngspice). Compares the input with and without the electrolytic C1. Usage: python3 hotplug.py
import subprocess,os,json
D=os.path.dirname(os.path.abspath(__file__)); LIMIT=30.0   # TPS54331 VIN absolute maximum (datasheet)
# cable: 1 m pair, about 1 uH and 50 mohm (assumed). C2+C3: 2 x 10 uF 50 V 1206, about 4 uF each left at 24 V (assumed). C1: 100 uF, 0.6 ohm (parts listing). F1 30 mohm, Q1 14 mohm
def run(name,v,elec,lc=1e-6):
    n=f"""* hot plug
Vs s 0 {v}
S1 s a c 0 sw
Vc c 0 PULSE(0 1 5u 50n 50n 1 2)
.model sw SW(Ron=5m Roff=10Meg Vt=0.5 Vh=0.1)
Lc a b {lc}
Rc b d 0.094
C2 d e 8u
Re e 0 3m
C4 d 0 0.1u
{'C1 d f 100u' if elec else ''}
{'Re1 f 0 0.6' if elec else ''}
Rl d 0 1k
.tran 20n 120u 0 20n uic
.control
run
wrdata {D}/results/{name}.txt v(d) i(Lc)
.endc
.end
"""
    f=f'{D}/results/{name}.cir'; open(f,'w').write(n); subprocess.run(['ngspice','-b',f],check=True,capture_output=True); r=[list(map(float,l.split())) for l in open(f'{D}/results/{name}.txt')]; pk=max(x[1] for x in r); print(f'{name:22s} supply {v} V, cable {lc*1e6:.1f} uH: peak {pk:.1f} V','OK' if pk<LIMIT else 'OVER 30 V LIMIT',f'inrush {max(x[3] for x in r):.0f} A'); return r
if __name__=='__main__':
    for v in (12,24):
        for e in (0,1): run(f'hotplug_{v}V_{"with" if e else "no"}_C1',v,e)
    for lc in (.3e-6,3e-6): run(f'hotplug_24V_with_C1_{lc*1e6:.1f}uH',24,1,lc)
