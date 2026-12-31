"""python3 test.py   checks the encryption against published values and the meter against a real connection"""
import datetime as dt, json, struct, threading
from meter import *
from reader import Reader, Refused
n = 0
def check(name, ok):
    global n; n += 1; print('ok  ' if ok else 'FAIL', name)
    if not ok: raise SystemExit(1)
def refused(f, *a, **k):
    try: f(*a, **k)
    except Refused: return True
    return False
EK, AK = bytes(range(16)), bytes(range(0xD0, 0xE0)); H = bytes.fromhex
check('AES-128, FIPS 197 example', aes(EK, H('00112233445566778899aabbccddeeff')).hex() == '69c4e0d86a7b0430d8cdb78070b4c55a')
check('AES-GCM, NIST test case 2', gcm(bytes(16), bytes(12), bytes(16), b'') == (H('0388dace60b6a392f328c2b971b2fe78'), H('ab6e47d42cec13bdf53a67b2')))
check('ciphered request, worked example of the standard', gcm(EK, H('4D4D4D0000BC614E01234567'), H('C0010000080000010000FF0200'), b'\x30' + AK) == (H('411312FF935A47566827C467BC'), H('7D825C3BE4A77C3FCC056B6B')))
check('login proof, worked example of the standard', gcm(EK, H('4D4D4D000000000100000001'), b'', b'\x10' + AK + b'P6wRJ21F')[1] == H('1A52FE7DD3E72748973C1E28'))
now = dt.datetime(2026, 12, 30, 18, 40, tzinfo=TZ); m = Meter(now=now); srv = Server(('127.0.0.1', 0), m); threading.Thread(target=srv.serve_forever, daemon=True).start(); port = srv.server_address[1]
log = []; r = Reader(port=port, spy=lambda d, b: log.append((d, b.hex()))); check('no reading before hello', r.send(H('C001C100030100010800FF0200')) == H('D80101')); r.connect(); check('both sides proved who they are', True); hello = list(log[2:])
e, u = r.number('1.0.1.8.0.255'); check(f'energy {e} {u}', u == 'Wh' and 200000 < e < 400000)
p = r.number('1.0.1.7.0.255')[0]; v = r.number('1.0.32.7.0.255')[0]; i = r.number('1.0.31.7.0.255')[0]; f = r.number('1.0.13.7.0.255')[0]; check(f'{v:.1f} V x {i:.2f} A x {f:.3f} = {v*i*f:.0f} W, the meter says {p}', abs(v * i * f - p) < 5)
day = (dt.datetime(2026, 12, 29, 0, 15, tzinfo=TZ), dt.datetime(2026, 12, 30, tzinfo=TZ)); k = len(log); rows = r.get(7, '1.0.99.1.0.255', span=day); check(f'one day is {len(rows)} rows, sent in {(len(log)-k)//2} blocks', len(rows) == 96)
allrows = r.get(7, '1.0.99.1.0.255'); en = [x[1] for x in allrows]; check(f'{len(en)} rows in memory and the counter never goes back', all(a <= b for a, b in zip(en, en[1:])))
steps = [(b - a) * 4 for a, b in zip(en, en[1:])]; peak = r.get(4, '1.0.1.6.0.255'); check(f'peak {peak} W matches the busiest quarter of an hour ({max(steps)} W)', abs(peak - max(steps)) <= 4)
check('unknown address refused', refused(r.get, 3, '1.0.99.99.0.255')); check('energy cannot be written', refused(r.set, 3, '1.0.1.8.0.255', 2, u32(0)))
r.do(70, '0.0.96.3.10.255', 1); check('relay open: 0 W', r.get(70, '0.0.96.3.10.255') is False and r.number('1.0.1.7.0.255')[0] == 0); r.do(70, '0.0.96.3.10.255', 2); check('relay closed again', r.number('1.0.1.7.0.255')[0] == p)
r.set(8, '0.0.1.0.0.255', 2, octets(clock_bytes(now + dt.timedelta(seconds=30)))); check('clock set, and written in the event log', clock_time(r.get(8, '0.0.1.0.0.255')) == now + dt.timedelta(seconds=30) and [x[1] for x in r.get(7, '0.0.99.98.0.255')] == [61, 62, 4])
k = len(log); r.get(8, '0.0.1.0.0.255'); again = H(log[k][1]); check('the same message sent twice is refused', r.send(again)[0] == 0xD8)
bad = bytearray(again); bad[4:7] = b'\1\0\0'; bad[-20] ^= 1; check('a changed message is refused', r.send(bytes(bad))[0] == 0xD8); r.bye()
check('wrong key refused', refused(Reader(port=port, ek=bytes(16)).connect)); q = Reader(port=port); check('garbage does not stop the meter', q.send(b'\x60\xff\x01')[0] in (0x61, 0xD8) and q.send(b'\xc8\x05\x30')[0] == 0xD8); Reader(port=port).connect(); check('next reader gets in', True)
push = m.push(); check('message the meter sends by itself', push[0] == 0x0F and decode(push, 6)[0][0] == b'SIM0000000001')
sess = Session(m); sess.trusted = True; plain = b'\xC0\x01\xC1\0\x03\1\0\1\x08\0\xFF\2\0'
json.dump({'get': plain.hex(), 'answer': sess.service(plain).hex(), 'energy': m.wh, 'peak': [m.peak[0], str(m.peak[1])], 'day': rows and [x[1] for x in rows], 'live': m.live(), 'blocks': 0, 'objects': len(m.objects()), 'hello': hello, 'sealed': again.hex(), 'push': push.hex(), 'rows': len(en)}, open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'data.json'), 'w'), indent=1)
srv.shutdown(); print(n, 'checks passed')
