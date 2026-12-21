"""Lê fichas de ameaça pelas fontes do PDF: título em Tormenta20, rótulos em versalete negrito, texto em regular.
Cada ficha vira {name, nd, page, type, entries:[(rótulo, texto)]}."""
import re, pdfplumber
STOP={'de','da','do','das','dos','e','em','a','o','com','para','por','à','ao'}
def title(s):
    w=s.lower().split()
    return ' '.join(x if i and x in STOP else x[:1].upper()+x[1:] for i,x in enumerate(w))
def white(c):
    v=c.get('non_stroking_color'); v=tuple(v) if isinstance(v,(list,tuple)) else (v,)
    return v in ((0,0,0,0),(1,1,1),(1,))
def clean(l):
    """Tira os ornamentos soltos (fonte diferente da do resto da linha) do começo e do fim."""
    ch=list(l['chars']); t=l['text']
    fam=lambda c:'T' if 'Tormenta' in c['fontname'] else 'S' if 'SourceSans' in c['fontname'] else 'O'
    w=t.split()
    while len(w)>1 and len(w[0])==1 and ch and fam(ch[0])!=fam(ch[1]) and w[0]!='•': w.pop(0); ch.pop(0)
    while len(w)>1 and len(w[-1])==1 and len(ch)>1 and fam(ch[-1])!=fam(ch[-2]): w.pop(); ch.pop()
    return dict(l,text=' '.join(w),chars=ch or l['chars'])

def lines(pdf,p0,p1,bottom):
    with pdfplumber.open(pdf) as d:
        for n in range(p0-1,p1):
            pg=d.pages[n]
            for x0 in (0,pg.width/2):
                col=pg.crop((x0,0,x0+pg.width/2,bottom))
                col=col.filter(lambda o: o.get('object_type')!='char' or 'Tormenta20' in o['fontname'] or not white(o))
                for l in col.extract_text_lines():
                    yield n+1,clean(l)
def isT(l): return 'Tormenta20' in l['chars'][0]['fontname']
def bold_prefix(l):
    n=0
    for c in l['chars']:
        if 'Bold' in c['fontname'] and 'SourceSans' in c['fontname']: n+=1
        else: break
    if not n: return '',l['text']
    k=0
    for i,ch in enumerate(l['text']):
        if not ch.isspace(): k+=1
        if k==n: return l['text'][:i+1].strip(),l['text'][i+1:].strip()
    return l['text'].strip(),''
def join(a,b):
    if not a: return b
    if a.endswith('-') and b[:1].islower(): return a[:-1]+b
    return a+' '+b
def done(t): return bool(re.search(r'\.\s*\)?$',t) or re.fullmatch(r'(Nenhum|Padrão|Metade|Dobro)',t)) and t.count('(')==t.count(')')
def blocks(pdf,p0,p1,bottom=742):
    out=[]; heads=[]; cur=None
    for page,l in lines(pdf,p0,p1,bottom):
        t=l['text'].strip()
        if len(t)<=2 and not t.isdigit(): continue                       # ornamentos da margem
        if re.match(r'^((\S)\2){4}',t.replace(' ','')): continue                          # legenda de arte com sombra
        if isT(l):
            if l['chars'][0]['size']<11 or l['chars'][0]['size']>=24 or all(len(w)==1 for w in t.split()): continue
            m=re.match(r'^(.*?)\s*ND\s*(\d+(?:/\d+)?|S\+?)$',t,re.I)
            if not m and not (out and not out[-1]['entries'] and not out[-1]['type']): cur=None
            if m:
                name=' '.join(heads+([m[1]] if m[1] else [])); heads=[]
                cur={'name':name,'nd':m[2],'page':page,'type':'','entries':[]}; out.append(cur)
            elif out and not out[-1]['entries'] and not out[-1]['type'] and out[-1]['page']==page:
                cur=out[-1]; cur['name']=(cur['name']+' '+t).strip()
            else: heads.append(t)
            continue
        heads=[]
        if cur is None: continue
        f=l['chars'][0]['fontname']
        col=l['chars'][0].get('non_stroking_color')
        if 'SourceSans' not in f or (isinstance(col,(tuple,list)) and len(col)==4 and col[0]<0.1 and col[2]>0.5): continue   # título de quadro lateral
        if not cur['entries'] and re.search(r'-It\b|-It$',f) and not cur['type']: cur['type']=t; continue
        lab,rest=bold_prefix(l)
        m=re.search(r'\bfor\s+[–\-\d—]+,\s*des\b.*',t,re.I)
        if m: cur['entries'].append(['atributos',m[0]]); continue
        if lab and len(lab)>1:
            cur['entries'].append([title(lab),rest])
        elif t.startswith('•') and cur['entries']:
            cur['entries'].append(['•',t[1:].strip()])
        elif cur['entries']:
            cur['entries'][-1][1]=join(cur['entries'][-1][1],t)
        if cur['entries']:
            last=cur['entries'][-1]
            m=re.search(r'\bTesouro\b\s*',last[1],re.I)
            if last[0]!='Tesouro' and m and re.match(r'(Nenhum|Padrão|Metade|Dobro|Moedas|Um|Uma)',last[1][m.end():]):
                resto=last[1][m.end():]; last[1]=last[1][:m.start()].strip(); cur['entries'].append(['Tesouro',resto])
            if cur['entries'][-1][0]=='Tesouro' and done(cur['entries'][-1][1]): cur=None
    for b in out:
        b['name']=' '.join(w for w in b['name'].split() if len(w)>1 or w in '&eo')
        b['name']=re.sub(r'^(?:[a-z]+ )+(?=[A-ZÀ-Ú])','',b['name'])
    return out
