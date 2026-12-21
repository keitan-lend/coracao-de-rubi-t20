"""Lê de volta um compêndio gerado por scripts/build-packs.py (só o 000003.log) e devolve {chave: documento}.
Serve para conferir contagens e conteúdo sem abrir o Foundry. Uso: python read_pack.py packs/aventuras"""
import json, struct, sys
from pathlib import Path
def varint(b, i):
    r = s = 0
    while True:
        x = b[i]; i += 1; r |= (x & 0x7F) << s
        if x < 0x80: return r, i
        s += 7
def read_pack(d):
    data = (Path(d) / '000003.log').read_bytes(); BS = 32768; pos = 0; recs = []; cur = b''
    while pos < len(data):
        be = (pos // BS + 1) * BS
        if be - pos < 7: pos = be; continue
        crc, l, t = struct.unpack('<IHB', data[pos:pos + 7]); pl = data[pos + 7:pos + 7 + l]; pos += 7 + l
        if t == 1: recs.append(pl)
        elif t == 2: cur = pl
        elif t == 3: cur += pl
        elif t == 4: cur += pl; recs.append(cur); cur = b''
        elif t == 0 and l == 0: pos = be
    out = {}
    for rec in recs:
        seq, count = struct.unpack('<QI', rec[:12]); i = 12
        for _ in range(count):
            typ = rec[i]; i += 1
            kl, i = varint(rec, i); key = rec[i:i + kl].decode(); i += kl
            if typ == 1:
                vl, i = varint(rec, i); out[key] = json.loads(rec[i:i + vl]); i += vl
            else: out.pop(key, None)
    return out
if __name__ == '__main__':
    d = read_pack(sys.argv[1]); import collections
    print(dict(collections.Counter(k.split('!')[1] for k in d)))
