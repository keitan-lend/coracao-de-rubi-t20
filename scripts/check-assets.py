#!/usr/bin/env python3
"""Confere se toda imagem referenciada pelas aventuras (token, mapa, handout) existe em assets/.
Uso: python scripts/check-assets.py          (depois de rodar convert-images.py)"""
import json, glob, re, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent
PREFIX = 'modules/coracao-de-rubi-t20/'
refs = {}
def add(p, onde):
    if isinstance(p, str) and p.startswith(PREFIX + 'assets/'):
        refs.setdefault(p[len(PREFIX):], set()).add(onde)
for f in sorted(glob.glob(str(root / 'packs-src' / '*' / '*_*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if not d.get('_key', '').startswith('!adventures!'): continue
    n = d['name']
    add(d.get('img'), f"{n}: capa")
    for a in d['actors']:
        add(a.get('img'), f"{n}: ator {a['name']}"); add(a.get('prototypeToken', {}).get('texture', {}).get('src'), f"{n}: token de {a['name']}")
    for s in d['scenes']:
        for lv in s.get('levels', []): add(lv.get('background', {}).get('src'), f"{n}: cena {s['name']}")
    for j in d['journal']:
        for p in j['pages']: add(p.get('src'), f"{n}: diário {j['name']}")
faltam = sorted(p for p in refs if not (root / p).exists())
print(f'{len(refs)} imagens referenciadas; {len(faltam)} ausentes em assets/')
for p in faltam:
    print('  falta', p, '<-', '; '.join(sorted(refs[p]))[:110])
sys.exit(1 if faltam else 0)
