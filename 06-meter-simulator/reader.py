"""Reads the simulated meter the way a utility would. Start meter.py first, then: python3 reader.py [--port N]"""
import argparse, os, socket, struct
from meter import gcm, obis, decode, encode, octets, u16, struct_, array, clock_bytes, clock_time, tlv, untlv, take_size, recv
UNITS = {27: 'W', 30: 'Wh', 33: 'A', 35: 'V', 255: ''}
class Refused(Exception): pass
class Reader:
    def __init__(self, host='127.0.0.1', port=4059, ek=bytes(range(16)), ak=bytes(range(0xD0, 0xE0)), spy=None):
        self.s = socket.create_connection((host, port), 5); self.ek, self.ak = ek, ak; self.title = bytes.fromhex('4D4D4D0000000001'); self.n = 0; self.spy = spy or (lambda *a: None)
    def send(self, b):
        self.spy('ask', b); self.s.sendall(struct.pack('>HHHH', 1, 1, 1, len(b)) + b); _, _, _, n = struct.unpack('>HHHH', recv(self.s, 8)); r = recv(self.s, n); self.spy('answer', r); return r
    def seal(self, p): self.n += 1; ic = struct.pack('>I', self.n); c, t = gcm(self.ek, self.title + ic, p, b'\x30' + self.ak); return b'\x30' + ic + c + t
    def unseal(self, b):
        p, t = gcm(self.ek, self.peer + b[1:5], b[5:-12], b'\x30' + self.ak, False)
        if t != b[-12:]: raise Refused('the meter used another key')
        return p
    def ask(self, p):
        r = self.send(tlv({0xC0: 0xC8, 0xC1: 0xC9, 0xC3: 0xCB}[p[0]], self.seal(p)))
        if r[0] == 0xD8: raise Refused('service error ' + r[1:].hex())
        n, i = take_size(r, 1); return self.unseal(r[i:i + n])
    def connect(self):
        """1. say hello and send a challenge  2. answer the meter's challenge  3. check the meter's answer to ours"""
        ours = os.urandom(16); info = self.seal(bytes.fromhex('01000000065F1F0400') + bytes.fromhex('00101D') + b'\x04\0')
        body = tlv(0xA1, bytes.fromhex('060760857405080103')) + tlv(0xA6, tlv(4, self.title)) + bytes.fromhex('8A020780') + bytes.fromhex('8B0760857405080205') + tlv(0xAC, tlv(0x80, ours)) + tlv(0xBE, tlv(4, tlv(0x21, info)))
        f = untlv(untlv(self.send(tlv(0x60, body)))[0x61])
        if f[0xA2][-1] != 0: raise Refused('hello refused')
        self.peer = f[0xA4][2:]; theirs = f[0xAA][2:]; mac = lambda title, ic, c: b'\x10' + ic + gcm(self.ek, title + ic, b'', b'\x10' + self.ak + c)[1]
        self.n += 1; r = self.do(15, '0.0.40.0.0.255', 1, octets(mac(self.title, struct.pack('>I', self.n), theirs)))
        if r != mac(self.peer, r[1:5], ours): raise Refused('this is not the real meter')
    def get(self, c, a, n=2, span=None):
        sel = b'\0' if span is None else b'\1\1' + encode(struct_(struct_(u16(8), octets(obis('0.0.1.0.0.255')), u16(2), u16(0)), octets(clock_bytes(span[0])), octets(clock_bytes(span[1])), array([])))
        r = self.ask(b'\xC0\x01\xC1' + struct.pack('>H', c) + obis(a) + bytes([n]) + sel); d = b''
        while r[1] == 2:   # a long answer comes in numbered blocks
            last, no = r[3], struct.unpack('>I', r[4:8])[0]
            if r[8]: raise Refused('block error')
            k, i = take_size(r, 9); d += r[i:i + k]
            if last: return decode(d)[0]
            r = self.ask(b'\xC0\x02\xC1' + struct.pack('>I', no))
        if r[3]: raise Refused({3: 'not allowed', 4: 'no such object'}.get(r[4], r[4]))
        return decode(r, 4)[0]
    def set(self, c, a, n, v):
        r = self.ask(b'\xC1\x01\xC1' + struct.pack('>H', c) + obis(a) + bytes([n]) + b'\0' + encode(v))
        if r[3]: raise Refused('not allowed')
    def do(self, c, a, n, v=None):
        r = self.ask(b'\xC3\x01\xC1' + struct.pack('>H', c) + obis(a) + bytes([n]) + (b'\0' if v is None else b'\1' + encode(v)))
        if r[3]: raise Refused('not allowed')
        return decode(r, 6)[0] if r[4] else None
    def number(self, a, c=3): v = self.get(c, a); s, u = self.get(c, a, 3); return v * 10 ** s, UNITS[u]
    def bye(self): self.send(bytes.fromhex('6203800100')); self.s.close()
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--port', type=int, default=4059); a = p.parse_args(); r = Reader(port=a.port); r.connect()
    print('meter   ', r.get(1, '0.0.96.1.0.255').decode()); print('clock   ', clock_time(r.get(8, '0.0.1.0.0.255')))
    for n, o in (('energy', '1.0.1.8.0.255'), ('power', '1.0.1.7.0.255'), ('voltage', '1.0.32.7.0.255'), ('current', '1.0.31.7.0.255'), ('factor', '1.0.13.7.0.255')): v, u = r.number(o); print(f'{n:8} {v:.10g} {u}')
    v, u = r.number('1.0.1.6.0.255', 4); print('peak     %g %s at %s' % (v, u, clock_time(r.get(4, '1.0.1.6.0.255', 5)))); now = clock_time(r.get(8, '0.0.1.0.0.255')); import datetime as dt
    print('\nlast hour, every 15 minutes')
    for t, e in r.get(7, '1.0.99.1.0.255', span=(now - dt.timedelta(hours=1), now)): print('  ', clock_time(t).strftime('%b %d %H:%M'), e, 'Wh')
    print('\neverything in this meter'); [print('  ', f'class {c:3}', '.'.join(map(str, x))) for c, _, x, _ in r.get(15, '0.0.40.0.0.255')]; r.bye()
