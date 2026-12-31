"""A small electricity meter simulator that speaks DLMS/COSEM over TCP. Python only, written from the public standard.

python3 meter.py            start the meter on port 4059
python3 meter.py --port N   use another port

The keys are the example keys printed in the standard's own worked example. Never use them for anything real.
"""
import argparse, datetime as dt, math, os, socketserver, struct, threading

# ---------------------------------------------------------------- AES-128 and GCM
def _xt(a): return ((a << 1) ^ 0x1b) & 0xff if a & 0x80 else a << 1
def _sbox():
    p = q = 1; s = [0] * 256
    while True:
        p = p ^ _xt(p)
        q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 0xff
        if q & 0x80: q ^= 0x09
        x = q ^ (q << 1 | q >> 7) ^ (q << 2 | q >> 6) ^ (q << 3 | q >> 5) ^ (q << 4 | q >> 4)
        s[p] = (x & 0xff) ^ 0x63
        if p == 1: break
    s[0] = 0x63; return s
SBOX = _sbox()
def _expand(key):
    w = [list(key[i:i + 4]) for i in range(0, 16, 4)]; r = 1
    for i in range(4, 44):
        t = list(w[i - 1])
        if i % 4 == 0: t = [SBOX[b] for b in t[1:] + t[:1]]; t[0] ^= r; r = _xt(r)
        w.append([a ^ b for a, b in zip(w[i - 4], t)])
    return [sum(w[i:i + 4], []) for i in range(0, 44, 4)]
def aes(key, block):
    k = _expand(key); s = [a ^ b for a, b in zip(block, k[0])]
    for r in range(1, 11):
        s = [SBOX[s[(i + 4 * (i % 4)) % 16]] for i in range(16)]
        if r < 10:
            o = []
            for c in range(0, 16, 4):
                a = s[c:c + 4]; t = a[0] ^ a[1] ^ a[2] ^ a[3]
                o += [a[i] ^ t ^ _xt(a[i] ^ a[(i + 1) % 4]) for i in range(4)]
            s = o
        s = [a ^ b for a, b in zip(s, k[r])]
    return bytes(s)
def _mul(x, y):
    z = 0
    for i in range(127, -1, -1):
        if y >> i & 1: z ^= x
        x = x >> 1 ^ (0xe1 << 120 if x & 1 else 0)
    return z
def gcm(key, iv, data, aad, encrypt=True):
    """Returns the output and a 12-byte tag."""
    h = int.from_bytes(aes(key, bytes(16)), 'big'); out = b''
    for n in range(0, len(data), 16):
        pad = aes(key, iv + struct.pack('>I', n // 16 + 2)); out += bytes(a ^ b for a, b in zip(data[n:n + 16], pad))
    c = out if encrypt else data; z = lambda b: b + bytes(-len(b) % 16); y = 0
    m = z(aad) + z(c) + struct.pack('>QQ', len(aad) * 8, len(c) * 8)
    for n in range(0, len(m), 16): y = _mul(y ^ int.from_bytes(m[n:n + 16], 'big'), h)
    return out, bytes(a ^ b for a, b in zip(y.to_bytes(16, 'big'), aes(key, iv + b'\0\0\0\1')))[:12]

# ---------------------------------------------------------------- how values look on the wire
class Tagged:
    def __init__(self, tag, value): self.tag, self.value = tag, value
u8 = lambda v: Tagged(17, v); i8 = lambda v: Tagged(15, v); u16 = lambda v: Tagged(18, v); u32 = lambda v: Tagged(6, v)
enum = lambda v: Tagged(22, v); octets = lambda b: Tagged(9, bytes(b)); text = lambda s: Tagged(10, s.encode()); array = lambda l: Tagged(1, l); struct_ = lambda *l: Tagged(2, l)
FMT = {17: '>B', 15: '>b', 18: '>H', 6: '>I', 22: '>B', 16: '>h', 5: '>i', 3: '>B', 21: '>Q'}
def size(n): return bytes([n]) if n < 128 else bytes([0x81, n]) if n < 256 else b'\x82' + struct.pack('>H', n)
def encode(v):
    if v is None: return b'\0'
    if isinstance(v, bool): return bytes([3, v])
    if v.tag in (1, 2): return bytes([v.tag]) + size(len(v.value)) + b''.join(map(encode, v.value))
    if v.tag in (9, 10): return bytes([v.tag]) + size(len(v.value)) + v.value
    return bytes([v.tag]) + struct.pack(FMT[v.tag], v.value)
def take_size(b, i):
    n = b[i]; i += 1
    if n < 128: return n, i
    k = n & 127; return int.from_bytes(b[i:i + k], 'big'), i + k
def decode(b, i=0):
    """Returns a plain Python value and where it ended."""
    t = b[i]; i += 1
    if t == 0: return None, i
    if t in (1, 2):
        n, i = take_size(b, i); o = []
        for _ in range(n): v, i = decode(b, i); o.append(v)
        return o, i
    if t in (9, 10, 12): n, i = take_size(b, i); v = b[i:i + n]; return (v if t == 9 else v.decode()), i + n
    n = struct.calcsize(FMT[t]); v = struct.unpack(FMT[t], b[i:i + n])[0]; return (bool(v) if t == 3 else v), i + n
def clock_bytes(t):   # year, month, day, weekday, hour, minute, second, hundredths, offset from UTC in minutes, status
    off = int(t.utcoffset().total_seconds() // 60); return struct.pack('>HBBBBBBBhB', t.year, t.month, t.day, t.isoweekday(), t.hour, t.minute, t.second, 0, -off, 0)
def clock_time(b): y, mo, d, _, h, mi, s, _, off, _ = struct.unpack('>HBBBBBBBhB', b); return dt.datetime(y, mo, d, h, mi, s, tzinfo=dt.timezone(dt.timedelta(minutes=-off)))
obis = lambda s: bytes(int(x) for x in s.split('.'))

# ---------------------------------------------------------------- the house behind the meter
TZ = dt.timezone(dt.timedelta(hours=3)); START = dt.datetime(2026, 12, 1, tzinfo=TZ)
def load(t):
    """Power in watts at time t: a fridge all day, a morning peak and a bigger evening one. Same time, same answer."""
    h = t.hour + t.minute / 60 + t.second / 3600; bump = lambda c, w, p: p * math.exp(-((h - c) / w) ** 2)
    fridge = 90 if (t.hour * 60 + t.minute + t.day * 7) % 45 < 18 else 5
    return 60 + fridge + bump(6.8, .9, 900) + bump(13, 1.6, 350) + bump(20, 1.7, 1500) + 40 * math.sin(t.day * 5 + h * 3)
def mains(t): return 232 - load(t) / 500 + 1.5 * math.sin(t.hour + t.minute / 17), .97 - .05 * math.exp(-((t.hour - 13) / 4) ** 2)
QUARTER = dt.timedelta(minutes=15)
def quarter_wh(t): return sum(load(t + dt.timedelta(minutes=m)) for m in range(15)) / 60

class Meter:
    """Every readable thing is an object: a class, an address and numbered attributes."""
    def __init__(self, serial='SIM0000000001', now=None):
        self.serial, self.shift = serial, dt.timedelta(0); self.now_ = now; self.relay = True; self.events = []; self.lock = threading.RLock()
        self.title = bytes.fromhex('4D4D4D0000BC614E'); self.ek = bytes(range(16)); self.ak = bytes(range(0xD0, 0xE0)); self.counter = 0x01234567; self.wh = 0.; self.rows = []; self.at = START; self.peak = (0., START); self.limit = None
        self.catch_up()
    def now(self): return (self.now_ or dt.datetime.now(TZ)).replace(microsecond=0) + self.shift
    def catch_up(self):   # fill the memory up to the last full quarter of an hour
        with self.lock:
            while self.at + QUARTER <= self.now():
                e = quarter_wh(self.at) if self.relay else 0.; end = self.at + QUARTER
                if self.at.day == 1 and self.at.hour == 0 and self.at.minute == 0: self.peak = (0., self.at)
                self.wh += e; self.at = end; self.rows.append((end, int(self.wh)))
                if e * 4 > self.peak[0]: self.peak = (e * 4, end)
            self.rows = self.rows[-96 * 40:]   # 40 days, then the oldest row goes
    def live(self):
        t = self.now(); p = load(t) if self.relay else 0.; v, pf = mains(t); return p, v, p / v / pf, pf
    def log(self, code): self.events.append((self.now(), code)); self.events = self.events[-100:]
    def register(self, value, scale, unit): return {2: lambda: u32(int(round(value() / 10 ** scale))), 3: lambda: struct_(i8(scale), enum(unit))}
    def objects(self):
        part = lambda: self.wh + (load(self.at) * (self.now() - self.at).total_seconds() / 3600 if self.relay else 0)
        o = {(1, obis('0.0.42.0.0.255')): {2: lambda: octets(self.serial.encode())}, (1, obis('0.0.96.1.0.255')): {2: lambda: octets(self.serial.encode())},
             (8, obis('0.0.1.0.0.255')): {2: lambda: octets(clock_bytes(self.now()))},
             (3, obis('1.0.1.8.0.255')): self.register(part, 0, 30), (3, obis('1.0.1.7.0.255')): self.register(lambda: self.live()[0], 0, 27),
             (3, obis('1.0.32.7.0.255')): self.register(lambda: self.live()[1], -1, 35), (3, obis('1.0.31.7.0.255')): self.register(lambda: self.live()[2], -2, 33), (3, obis('1.0.13.7.0.255')): self.register(lambda: self.live()[3], -3, 255),
             (4, obis('1.0.1.6.0.255')): {2: lambda: u32(int(self.peak[0])), 3: lambda: struct_(i8(0), enum(27)), 4: lambda: u8(0), 5: lambda: octets(clock_bytes(self.peak[1]))},
             (7, obis('1.0.99.1.0.255')): {2: self.profile, 3: lambda: array([struct_(u16(8), octets(obis('0.0.1.0.0.255')), i8(2), u16(0)), struct_(u16(3), octets(obis('1.0.1.8.0.255')), i8(2), u16(0))]), 4: lambda: u32(900), 7: lambda: u32(len(self.rows)), 8: lambda: u32(96 * 40)},
             (7, obis('0.0.99.98.0.255')): {2: lambda *_: array([struct_(octets(clock_bytes(t)), u8(c)) for t, c in self.events]), 7: lambda: u32(len(self.events))},
             (70, obis('0.0.96.3.10.255')): {2: lambda: self.relay, 3: lambda: enum(int(self.relay)), 4: lambda: enum(4)}}
        o[15, obis('0.0.40.0.0.255')] = {2: lambda: array([struct_(u16(c), u8(0), octets(a), struct_(array([]), array([]))) for c, a in o])}   # the list of everything in here
        for (c, a), d in o.items(): d[1] = lambda a=a: octets(a)
        return o
    def profile(self, span=None):
        rows = self.rows if span is None else [r for r in self.rows if span[0] <= r[0] <= span[1]]
        return array([struct_(octets(clock_bytes(t)), u32(e)) for t, e in rows])
    def push(self): return b'\x0f' + struct.pack('>I', 1) + b'\0' + encode(struct_(octets(self.serial.encode()), octets(clock_bytes(self.now())), u8(self.events[-1][1] if self.events else 0)))   # what a meter sends without being asked

# ---------------------------------------------------------------- the conversation
def tlv(t, b): return bytes([t]) + size(len(b)) + b
def untlv(b):
    i = 0; o = {}
    while i < len(b): t = b[i]; n, i = take_size(b, i + 1); o[t] = b[i:i + n]; i += n
    return o
NAME = bytes.fromhex('060760857405080101')   # application context 1: plain names, no ciphering on top. The last byte is 3 when messages are ciphered
OK, DENIED, UNKNOWN, WRONG = 0, 3, 4, 12
class Session:
    """One reader talking to the meter. Nobody may read energy before both sides have proved who they are."""
    BLOCK = 480
    def __init__(self, meter): self.m = meter; self.open = self.trusted = False; self.stoc = self.ctos = self.peer = b''; self.seen = -1; self.blocks = []
    def seal(self, plain):
        m = self.m; m.counter += 1; ic = struct.pack('>I', m.counter); c, tag = gcm(m.ek, m.title + ic, plain, b'\x30' + m.ak); return b'\x30' + ic + c + tag
    def unseal(self, b):
        ic = struct.unpack('>I', b[1:5])[0]
        if b[0] != 0x30 or ic <= self.seen: raise ValueError('old counter')   # a message that was already used
        p, tag = gcm(self.m.ek, self.peer + b[1:5], b[5:-12], b'\x30' + self.m.ak, False)
        if tag != b[-12:]: raise ValueError('wrong key or changed on the way')
        self.seen = ic; return p
    def handle(self, a):
        if a[0] == 0x60: return self.associate(a)
        if a[0] == 0x62: self.open = self.trusted = False; return bytes.fromhex('6303800100')
        if not self.open: return bytes.fromhex('D80101')          # not connected
        wrap = {0xC8: 0xCC, 0xC9: 0xCD, 0xCB: 0xCF}
        if a[0] in wrap:
            n, i = take_size(a, 1)
            try: p = self.unseal(a[i:i + n])
            except (ValueError, IndexError): return bytes.fromhex('D80106')
            return tlv(wrap[a[0]], self.seal(self.service(p)))
        return bytes.fromhex('D80106')
    def associate(self, a):
        f = untlv(untlv(a)[0x60]); self.open = self.trusted = False; self.peer = f.get(0xA6, b'\0\0')[2:]; self.ctos = f.get(0xAC, b'\0\0')[2:]; good = f.get(0x8B, b'')[-1:] == b'\x05' and len(self.peer) == 8 and 8 <= len(self.ctos) <= 64
        body = tlv(0xA1, NAME[:-1] + b'\x03')
        if not good: return tlv(0x61, body + bytes.fromhex('A203020101') + bytes.fromhex('A305A10302010B'))   # 11: this kind of proof is not accepted
        self.open = True; self.seen = -1; self.stoc = os.urandom(16)
        info = self.seal(bytes.fromhex('0800065F1F0400') + bytes.fromhex('00101D') + struct.pack('>HH', 1024, 7))
        return tlv(0x61, body + bytes.fromhex('A203020100') + bytes.fromhex('A305A10302010E') + tlv(0xA4, tlv(4, self.m.title)) + bytes.fromhex('88020780') + bytes.fromhex('890760857405080205') + tlv(0xAA, tlv(0x80, self.stoc)) + tlv(0xBE, tlv(4, tlv(0x28, info))))
    def proof(self, title, ic, challenge): return b'\x10' + ic + gcm(self.m.ek, title + ic, b'', b'\x10' + self.m.ak + challenge)[1]
    def service(self, p):
        k, kind, inv = p[0], p[1], p[2:3]; self.m.catch_up()
        if k == 0xC0 and kind == 2: return self.block(inv, struct.unpack('>I', p[3:7])[0] + 1)
        c, a, n = struct.unpack('>H', p[3:5])[0], p[5:11], p[11]; o = self.m.objects().get((c, a)); hello = c == 15 and a == obis('0.0.40.0.0.255')
        if k == 0xC0:
            if not self.trusted: return b'\xC4\x01' + inv + b'\x01' + bytes([DENIED])
            if o is None or n not in o: return b'\xC4\x01' + inv + b'\x01' + bytes([UNKNOWN])
            v = o[n]
            if p[12]:   # only part of a list: from one time to another
                sel, _ = decode(p, 14)
                if c != 7 or p[13] != 1: return b'\xC4\x01' + inv + b'\x01' + bytes([DENIED])
                d = encode(v((clock_time(sel[1]), clock_time(sel[2]))))
            else: d = encode(v())
            if len(d) <= self.BLOCK: return b'\xC4\x01' + inv + b'\0' + d
            self.blocks = [d[i:i + self.BLOCK] for i in range(0, len(d), self.BLOCK)]; return self.block(inv, 1)
        if k == 0xC1:
            if not self.trusted or (c, n) != (8, 2): return b'\xC5\x01' + inv + bytes([DENIED])
            new = clock_time(decode(p, 13)[0]); old = self.m.now(); self.m.shift += new - old; self.m.log(4); return b'\xC5\x01' + inv + bytes([OK])   # clock changed: goes in the log
        if k == 0xC3:
            arg = decode(p, 13)[0] if p[12] else None
            if hello and n == 1:   # the reader's answer to our challenge
                good = arg == self.proof(self.peer, arg[1:5], self.stoc); self.trusted = good
                if not good: return b'\xC7\x01' + inv + bytes([DENIED]) + b'\0'
                self.m.counter += 1; return b'\xC7\x01' + inv + b'\0\1\0' + encode(octets(self.proof(self.m.title, struct.pack('>I', self.m.counter), self.ctos)))
            if not self.trusted: return b'\xC7\x01' + inv + bytes([DENIED]) + b'\0'
            if c == 70 and n in (1, 2): self.m.relay = n == 2; self.m.log(60 + n); return b'\xC7\x01' + inv + b'\0\0'
            if (c, n) == (4, 1): self.m.peak = (0., self.m.now()); self.m.log(12); return b'\xC7\x01' + inv + b'\0\0'
            return b'\xC7\x01' + inv + bytes([UNKNOWN]) + b'\0'
        return bytes.fromhex('D80102')
    def block(self, inv, n):
        if not 1 <= n <= len(self.blocks): return b'\xC4\x02' + inv + b'\1' + struct.pack('>I', n) + b'\1' + bytes([WRONG])
        b = self.blocks[n - 1]; return b'\xC4\x02' + inv + bytes([n == len(self.blocks)]) + struct.pack('>I', n) + b'\0' + size(len(b)) + b

# ---------------------------------------------------------------- TCP: eight bytes in front of every message
def recv(sock, n):
    b = b''
    while len(b) < n:
        x = sock.recv(n - len(b))
        if not x: raise ConnectionError
        b += x
    return b
class Line(socketserver.BaseRequestHandler):
    def handle(self):
        s = Session(self.server.meter)
        try:
            while True:
                ver, src, dst, n = struct.unpack('>HHHH', recv(self.request, 8))
                if ver != 1 or n == 0 or n > 4096: return
                try: r = s.handle(recv(self.request, n))
                except (IndexError, KeyError, ValueError, TypeError, struct.error): r = bytes.fromhex('D80102')   # garbage in: say so and carry on
                self.request.sendall(struct.pack('>HHHH', 1, dst, src, len(r)) + r)
        except (ConnectionError, OSError): pass
class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = daemon_threads = True
    def __init__(self, addr, meter): self.meter = meter; super().__init__(addr, Line)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--port', type=int, default=4059); a = p.parse_args()
    print('meter listening on 127.0.0.1 port', a.port); Server(('127.0.0.1', a.port), Meter()).serve_forever()
