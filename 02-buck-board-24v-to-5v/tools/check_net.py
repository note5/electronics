# Compares the KiCad netlist with design.py, pin by pin. Usage: python3 tools/check_net.py NETLIST.xml
import sys,os,xml.etree.ElementTree as E
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from design import PARTS
want={(r,p):n for r,v in PARTS.items() for p,n in v[5].items()}; got={(x.get('ref'),x.get('pin')):n.get('name').lstrip('/') for n in E.parse(sys.argv[1]).iter('net') for x in n.iter('node')}
bad=[(k,want.get(k),got.get(k)) for k in sorted(set(want)|set(got)) if want.get(k)!=got.get(k)]; print('PASS' if not bad else 'FAIL',len(want),'pins',bad[:20]); sys.exit(bool(bad))
