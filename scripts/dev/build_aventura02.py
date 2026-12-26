"""Piloto: gera imagens, fichas, itens, cenas e diários da aventura 2.
Uso: python scripts/dev/build_aventura02.py <livro-da-campanha.pdf> <livro-basico.pdf>"""
import sys, re, json, copy, hashlib, string, subprocess, tempfile
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw
DEV=Path(__file__).resolve().parent; ROOT=DEV.parent.parent; sys.path.insert(0,str(DEV))
import statblocks as sb
BOOK,BASIC=sys.argv[1],sys.argv[2]; MOD='coracao-de-rubi-t20'; NN='02'
spec=json.load(open(DEV/'specs/spec02.json',encoding='utf-8')); TITLE=spec['title']
A=ROOT/f'assets/aventura-{NN}'; 
for d in ('mapas','tokens','handouts'): (A/d).mkdir(parents=True,exist_ok=True)
tmp=Path(tempfile.mkdtemp())
def img(page,size):
    subprocess.run(['pdfimages','-f',str(page),'-l',str(page),'-png',BOOK,str(tmp/f'p{page}')],check=True)
    for f in sorted(tmp.glob(f'p{page}-*.png')):
        im=Image.open(f)
        if im.size==size: return im.convert('RGB')
    raise SystemExit(f'imagem {size} não encontrada na página {page}')
def webp(im,path,q=88): im.save(path,'WEBP',quality=q)
# ---- mapas: apaga o título, amplia para 100 px por quadrado e alinha a grade impressa com a do Foundry
MAPS=[('1º Andar - Os Mineradores Perdidos','andar-1',32,(959,698),(505,100,955,215),21.5,9.0),
      ('2º Andar - A Sede de Vingança','andar-2',35,(962,684),(500,0,962,190),22.25,13.0),
      ('3º Andar - As Sobras da Guerra','andar-3',38,(962,684),(0,0,420,130),8.0,19.5),
      ('4º Andar - Os Segredos de Tallaka','andar-4',42,(962,654),(0,0,480,135),9.0,3.25)]
maps=[]
for name,slug,page,size,box,ox,oy in MAPS:
    a=np.array(img(page,size)); x0,y0,x1,y1=box
    m=np.zeros(a.shape[:2],np.uint8); m[y0:y1,x0:x1]=((a[y0:y1,x0:x1].min(axis=2)>110)*255).astype(np.uint8)
    a=cv2.inpaint(a,cv2.dilate(m,np.ones((7,7),np.uint8)),5,cv2.INPAINT_TELEA)
    s=100/28.0; im=Image.fromarray(a).resize((round(size[0]*s),round(size[1]*s)),Image.LANCZOS)
    im=im.crop((round(ox*s),round(oy*s),im.width,im.height)); webp(im,A/f'mapas/{slug}.webp')
    maps.append((name,slug,im.size))
# ---- artes
capa=img(29,(1216,1629)); webp(capa,A/'capa.webp')
lab=img(39,(1216,598)); webp(lab,A/'handouts/laboratorio-de-tallaka.webp')
jar=img(36,(637,993)).convert('RGBA')
for xy in [(0,0),(636,0),(0,992),(636,992),(0,500),(636,500)]:
    if min(jar.getpixel(xy)[:3])>235 and jar.getpixel(xy)[3]: ImageDraw.floodfill(jar,xy,(255,255,255,0),thresh=40)
webp(jar,A/'handouts/jaren.webp')
def token(im,box,path):
    im=im.crop(box).convert('RGBA').resize((400,400),Image.LANCZOS)
    mask=Image.new('L',(1600,1600),0); ImageDraw.Draw(mask).ellipse((8,8,1592,1592),fill=255)
    bg=Image.new('RGBA',(400,400),(40,28,28,255)); bg.alpha_composite(im); bg.putalpha(mask.resize((400,400),Image.LANCZOS))
    ImageDraw.Draw(bg).ellipse((3,3,396,396),outline=(130,20,20,255),width=8); webp(bg,path,92)
token(jar,(140,0,500,360),A/'tokens/jaren.webp')
token(lab,(70,0,520,450),A/'tokens/k.webp')
# ---- blocos de estatística
_crop=sb.crop
def cols(W,H): return lambda pdf,p:[[l.rstrip() for l in _crop(pdf,p,x,W,0,H).split('\n') if l.strip()] for x in (0,W)]
def prep(L,name,nd):
    L=[re.sub(r'^[a-zA-Z]\s{3,}','',re.sub(r'^\s+','',l)) for l in L]; L[0]=f'{name} ND {nd}'; t='\n'.join(L)
    if name=='Troll Rubi':   # o quadro lateral entra no meio da coluna
        t=re.sub(r'(2d6\+10\s*\n\s*pontos de dano\.).*?(?=Garras Rubi)',r'\1\n',t,flags=re.S)
    return re.sub(r'(?m)^[^\n]{0,3}?(For \d)',r'\1',t)
sb.columns=cols(290.5,755); B=sb.blocks(BOOK,43,46)
assert len(B)==len(spec['creatures']), len(B)
blocks=[{'name':n,'token':t,'nd':nd,'text':prep(L,n,nd)} for (n,t),(p,_,nd,L) in zip(spec['creatures'],B)]
sb.columns=cols(290.5,755); basic=sb.blocks(BASIC,296,297)
for n,pg in (('Lobo',296),('Gorlogg',297)):
    hit=[b for b in basic if n.lower() in b[1].lower()]
    assert len(hit)==1,(n,[b[1] for b in basic])
    blocks.append({'name':n,'token':None,'nd':hit[0][2],'text':prep(hit[0][3],n,hit[0][2])})
bf,af=tmp/'blocks.json',tmp/'actors.json'; bf.write_text(json.dumps(blocks,ensure_ascii=False),encoding='utf-8')
subprocess.run(['node',str(DEV/'statblock-harness/build.mjs'),str(bf),str(af),'2'],check=True)
actors=json.load(open(af,encoding='utf-8'))
tplitem=json.load(open(DEV/'specs/modelo-poder.json',encoding='utf-8'))
# ---- ajustes e números do livro (o parser do sistema não grava ataques/perícias de ameaças de forma confiável)
SK={'atletismo':'atle','furtividade':'furt','sobrevivência':'sobr','conhecimento':'conh','misticismo':'mist','religião':'reli','intimidação':'inti','enganação':'enga','intuição':'intu','cura':'cura','ladinagem':'ladi','acrobacia':'acro','guerra':'guer','investigação':'inve','diplomacia':'dipl','atuação':'atua'}
def flat(t): return re.sub(r'\s+',' ',re.sub(r'-\n','',t))
def book_numbers(t):
    f=flat(t); g=lambda rx:int(re.search(rx,f).group(1))
    sk={'inic':g(r'Iniciativa \+?(-?\d+)'),'perc':g(r'Percepção \+?(-?\d+)'),'fort':g(r'Fort \+?(-?\d+)'),'refl':g(r'Ref \+?(-?\d+)'),'vont':g(r'Von \+?(-?\d+)')}
    m=re.search(r'Perícias (.*?)(?:Equipamento|Tesouro|$)',f)
    for n,v in re.findall(r'([A-Za-zÀ-ú]+) \+(\d+)',m.group(1) if m else ''):
        if n.lower() in SK: sk[SK[n.lower()]]=int(v)
    atr=re.search(r'For ([^,]+), Des ([^,]+), Con ([^,]+), Int ([^,]+), Sab ([^,]+), Car (\S+)',f).groups()
    atr=[int(x.replace('–','-')) if re.fullmatch(r'[–-]?\d+',x) else 0 for x in atr]
    atk={}
    for key,label in (('luta','Corpo a Corpo'),('pont','À Distância')):
        m=re.search(label+r' (.*?)(?=À Distância| [A-ZÀ-Ú][\wÀ-ú-]+(?: [\wÀ-ú-]+){0,3} (?:\(|Se |Uma |Contra |Os |As |O )|For [-–\d])',f)
        atk[key]=[(n.strip().lower(),int(v)) for n,v in re.findall(r'([A-Za-zÀ-ú ]+?) \+ ?(\d+) \(',m.group(1))] if m else []
    return g(r'Defesa (\d+)'),sk,atr,atk
def fix_actor(a,text):
    name=a['name']; s=a['system']
    if name in ('Guardião de Rubi','Abominação Rubi','Troll Rubi'):
        for i in a['items']:
            if i['type']=='poder' and i['name'] in ('Pancada','Garras'):
                i['name']+=' Rubi'; d=i['system']['description']; d['value']=d['value'].replace('<p>Rubi ','<p>'); i['system']['rolls']=[]
    a['items']=[i for i in a['items'] if not i['name'].startswith('Estas feras') and i['name']!='Recarga']
    for i in a['items']:
        if i['name']=='Bomba de Ácido' and 'Recarga' not in i['system']['description']['value']: i['system']['description']['value']=i['system']['description']['value'].replace('</p>',' Recarga (movimento).</p>')
    if name=='Stroka':
        p=copy.deepcopy(next(i for i in a['items'] if i['name']=='Contra-golpe')); p['name']='Bloqueio com Escudo'
        p['system']['description']['value']='<p>Uma vez por rodada, quando sofre dano, Stroka recebe redução de dano 5 contra este dano.</p>'; a['items'].append(p)
        w=copy.deepcopy(next(i for i in a['items'] if i['type']=='arma')); w['name']='Escudo pesado (ataque)'; w['img']='icons/svg/combat.svg'
        d=next(r for r in w['system']['rolls'] if r['type']=='dano'); d['parts']=[['1d6+4','impacto','weapon'],['','','']]; w['system'].update({'criticoM':20,'criticoX':2,'preco':0,'espacos':0}); a['items'].append(w)
    # tamanho, dano dos ataques naturais e sobras do parser
    m=re.search(r'(?:Construto|Humanoide|Monstro|Animal|Espírito|Morto-vivo)[^\n]*?(Minúsculo|Pequeno|Médio|Grande|Enorme|Colossal)',text)
    if m:
        if re.search(r'Animal (Médio|Grande|Pequeno|Enorme)',text): s['detalhes']['tipo']='ani'
        t={'Minúsculo':'min','Pequeno':'peq','Médio':'med','Grande':'gra','Enorme':'eno','Colossal':'col'}[m[1]]
        s['tracos']['tamanho']=t; dim={'min':0.5,'peq':0.8,'med':1,'gra':2,'eno':3,'col':4}[t]; a['prototypeToken'].update({'width':dim,'height':dim})
    for i in a['items']:
        if i['type']=='poder': d=i['system']['description']; d['value']=re.sub(r' ?\d? ?For \d+, Des .*?(?=</p>)','',d['value'])
        if i['type']!='arma': continue
        d=next(r for r in i['system']['rolls'] if r['type']=='dano'); d['parts']=d['parts'][:2]+[p for p in d['parts'][2:] if p and p[0]]
        for stem,tipo in (('Pancada','impacto'),('Garra','corte'),('Mordida','perfuracao')):
            if i['name'].startswith(stem): d['parts'][0][1]=tipo
        if name=='Jaren' and i['name']=='Espada longa': d['parts']=d['parts'][:2]+[['2d4','acido','']]
    if name=='Jaren': a['items']=[i for i in a['items'] if not (i['type']=='consumivel' and i['name']=='Ácido')]; a['items'].append(dict(copy.deepcopy(tplitem),name='Frascos de Ácido (x10)',type='tesouro',img='icons/svg/item-bag.svg',effects=[],system={'description':{'value':'','unidentified':''},'qtd':10}))
    defesa,sk,atr,atk=book_numbers(text)
    for k,v in zip(('for','des','con','int','sab','car'),atr): s['atributos'][k]['base']=v
    nd=str(s['attributes']['nd']); niv=1 if '/' in nd else int(nd); half=niv//2 if '/' not in nd else 0; tr=6 if niv>14 else 4 if niv>6 else 2
    for k in ('luta','pont'):
        if atk[k]: sk[k]=atk[k][0][1]
    for k,p in s['pericias'].items():
        p.pop('value',None); p['outros']=0; p['treinado']=False
        if k in sk:
            ab=p.get('atributo') or T20AB[k]; base=half+s['atributos'][ab]['base']+(SIZE[s['tracos']['tamanho']] if k=='furt' else 0)
            p['treinado']=sk[k]>=base+tr; p['outros']=sk[k]-base-(tr if p['treinado'] else 0)
    for i in a['items']:
        if i['type']!='arma': continue
        key=next(r for r in i['system']['rolls'] if r['type']=='ataque'); skill=key['parts'][1][0] or 'luta'
        pool=atk.get(skill) or atk['luta']; stem=i['name'].split()[0].lower()[:5]
        hit=[v for n,v in pool if stem in n] or [v for n,v in atk['luta']+atk['pont'] if stem in n]
        assert hit,(name,i['name'],atk)
        dif=hit[-1 if '(ataque)' in i['name'] else 0]-sk[skill]; key['parts'][2][0]=str(dif) if dif else ''
    # Defesa: o sistema soma Des (menos com armadura pesada), armadura e escudo à base
    eq=[i['system'] for i in a['items'] if i['type']=='equipamento' and i['system'].get('equipado')]
    armor=next((e for e in eq if e.get('tipo') in ('leve','pesada')),None); shield=next((e for e in eq if e.get('tipo')=='escudo'),None)
    soma=sum(e['armadura']['value'] for e in (armor,shield) if e)+(0 if armor and armor['tipo']=='pesada' else s['atributos']['des']['base'])
    s['attributes']['defesa'].update({'base':defesa-soma,'outros':0})
    m=re.search(r'CD (\d+)',flat(text).split('Magias',1)[1]) if 'Magias' in text else None
    s['attributes']['cd']=int(m.group(1)) if m else 0
    tes=s['detalhes'].get('tesouro') or ''
    s['detalhes']['tesouro']='Nenhum.' if tes.startswith('Nenhum') else tes
    return {'def':defesa,**sk}
T20AB=dict(acro='des',ades='car',atle='for',atua='car',cava='des',conh='int',cura='sab',dipl='car',enga='car',fort='con',furt='des',guer='int',inic='des',inti='car',intu='sab',inve='int',joga='car',ladi='des',luta='for',mist='int',nobr='int',perc='sab',pilo='des',pont='des',refl='des',reli='sab',sobr='sab',vont='sab',alfa='int',alqu='int',arme='int',arte='int',cozi='int',enge='int')
SIZE=dict(min=5,peq=2,med=0,gra=-2,eno=-5,col=-10)
numbers={}
for a,b in zip(actors,blocks): numbers[a['name']]=fix_actor(a,b['text'])
# ---- ids, itens, parceiros
AL=string.ascii_letters+string.digits
def sid(*p):
    h=int(hashlib.sha1('|'.join(map(str,p)).encode()).hexdigest(),16); return ''.join(AL[(h//62**i)%62] for i in range(16))
ST={"coreVersion":"14.370","systemId":"tormenta20","systemVersion":"1.6.7","createdTime":None,"modifiedTime":None,"lastModifiedBy":None,"compendiumSource":None,"duplicateSource":None,"exportSource":None}
def fx(name,changes,use=None):
    e={"_id":sid('fx',name),"name":name,"type":"base","img":"icons/svg/aura.svg","system":{"changes":[{"key":k,"value":str(v),"type":"add","phase":"initial"} for k,v in changes]},
       "disabled":bool(use),"transfer":True,"flags":{"tormenta20":{}},"_stats":ST}
    if use: e["system"].update({"onuse":True,"abilityUse":{"description":"","automatic":False,"aumenta":False,"custo":use,"names":[],"types":["self"]}})
    return e
def item(name,typ,desc,page,folder=None,effects=(),img_='icons/svg/item-bag.svg',**system):
    d={"_id":sid('item',name),"name":name,"type":typ,"img":img_,"effects":list(effects),"flags":{},"folder":folder,"sort":0,"ownership":{"default":0},"_stats":ST,
       "system":{"description":{"value":f"<p>{desc}</p>","unidentified":""},"source":f"Coração de Rubi (p. {page})"}}
    d['system'].update(system); return d
def partner(name,desc,changes,page,img_='icons/svg/mystery-man.svg'):
    d=copy.deepcopy(tplitem); n=f'{name} (Parceiro)'
    d.update({"_id":sid('item',n),"name":n,"img":img_,"folder":None,"effects":[fx(n,changes)],"_stats":ST})
    d['system'].update({"description":{"value":f"<p>{desc}</p>","unidentified":""},"source":f"Coração de Rubi (p. {page})"})
    return d
ktok=f'modules/{MOD}/assets/aventura-{NN}/tokens/k.webp'
extras=[
 partner('K','Parceiro veterano. Você recebe +2 na Defesa e, uma vez por cena, pode rolar novamente um teste de perícia recém-realizado.',[('system.attributes.defesa.bonus',2)],43,ktok),
 partner('Lonien','Parceira veterana. Você recebe +2 em testes de resistência e, uma vez por cena, se for reduzido a 0 PV ou menos, cura 4d8+4 PV.',[(f'system.pericias.{p}.bonus',2) for p in ('fort','refl','vont')],44),
 item('Manopla dos Anões','equipamento','Uma vez por rodada, você pode gastar 1 PM para receber +2 em Força por 1 rodada. Acessório menor, preço T$ 9.000.',43,
      effects=[fx('Manopla dos Anões',[('system.atributos.for.bonus',2)],use=1)],tipo='acessorio',preco=9000,espacos=1,qtd=1)]
loot=[
 item('Tabuletas de Tallaka','tesouro','Um inventor pode usar estas informações para receber +10 em testes para fabricar itens de aço-rubi.',36,qtd=1),
 item('Desenhos sobre Trolls','tesouro','Cada herói que os estudar recebe 1d6 de bônus, usado uma única vez em um teste de ataque contra um troll ou para aumentar a CD de uma magia contra um troll.',39,qtd=1),
 item('Pedaço de Aço-Rubi','tesouro','Pode ser usado para uma melhoria de aço-rubi sem custo.',41,qtd=2),
]
# K usa a ficha do guardião de rubi, com Inteligência maior; Lonien não tem ficha no livro
def clone_actor(src,name,tok,disp):
    a=copy.deepcopy(src); a['name']=name; a['img']=tok; a['prototypeToken'].update({'name':name,'disposition':disp}); a['prototypeToken']['texture']['src']=tok; return a
base={a['name']:a for a in actors}
k=clone_actor(base['Guardião de Rubi'],'K',ktok,0); k['system']['atributos']['int']['base']=2
lon=copy.deepcopy(base['Lobo']); lon=clone_actor(lon,'Lonien','icons/svg/mystery-man.svg',1); lon['items']=[]
lon['system']=json.load(open(DEV/'statblock-harness/npc_template.json',encoding='utf-8')); lon['system']['tracos']['tamanho']='med'; lon['system']['attributes']['nd']='1'; lon['system']['detalhes']['tipo']='hum'; lon['prototypeToken'].update({'width':1,'height':1})
actors+= [k,lon]
fid={t:sid('folder',t,NN) for t in ('Actor','Scene','JournalEntry','Item')}
def folder(i,t,name,parent,color): return {"_id":i,"type":t,"name":name,"folder":parent,"sorting":"a","sort":0,"color":color,"flags":{},"description":"","_stats":ST}
folders=[]
for t in fid:
    r=sid('root',t); folders+=[folder(r,t,'Coração de Rubi',None,'#6b0606'),folder(fid[t],t,f'{NN} - {TITLE}',r,'#c01c28')]
for a in actors:
    a['_id']=sid('actor',NN,a['name']); a['folder']=fid['Actor']; a['_stats']=ST
    for n,i in enumerate(a['items']):
        i['_id']=sid('ai',NN,a['name'],n); i['_stats']=ST; i.pop('_key',None); i.pop('uuid',None)
        for m,e in enumerate(i.get('effects') or []): e['_id']=sid('ae',NN,a['name'],n,m); e.pop('_key',None); e['_stats']=ST
items=[dict(copy.deepcopy(i),folder=fid['Item']) for i in extras+loot]
TPL=json.load(open(DEV/'scene-v14-modelo.json',encoding='utf-8'))
def scene(n,m):
    name,slug,(w,h)=m; sc=copy.deepcopy(TPL)
    sc.update({'_id':sid('scene',NN,slug),'name':name,'folder':fid['Scene'],'sort':(n+1)*100000,'width':w,'height':h,'shiftX':0,'shiftY':0,'flags':{},'_stats':ST})
    sc['grid'].update({'size':100,'alpha':0.1}); lv=sc['levels'][0]; lv['name']=name; lv['_stats']=ST
    lv['background']['src']=f'modules/{MOD}/assets/aventura-{NN}/mapas/{slug}.webp'; return sc
def journal(n,name,slug):
    return {"_id":sid('journal',NN,slug),"name":name,"folder":fid['JournalEntry'],"sort":(n+1)*100000,"ownership":{"default":0},"flags":{},"_stats":ST,
      "pages":[{"_id":sid('page',NN,slug),"name":name,"type":"image","title":{"show":True,"level":1},"image":{"caption":""},"text":{"format":1},"video":{"controls":True,"volume":0.5},
      "src":f"modules/{MOD}/assets/aventura-{NN}/handouts/{slug}.webp","system":{},"sort":0,"ownership":{"default":-1},"flags":{},"_stats":ST}]}
aid=sid('adventure',NN)
adv={"_id":aid,"_key":f"!adventures!{aid}","name":TITLE,"img":f"modules/{MOD}/assets/aventura-{NN}/capa.webp","caption":f"Coração de Rubi, Aventura 2 - {TITLE}",
 "description":"<p>Aventura 2 de Coração de Rubi: exploração de uma câmara anã de quatro andares. Traz fichas, itens, parceiros, mapas e handouts; a história está no livro.</p>",
 "actors":actors,"scenes":[scene(n,m) for n,m in enumerate(maps)],"journal":[journal(0,'Jaren','jaren'),journal(1,'Laboratório de Tallaka','laboratorio-de-tallaka')],
 "items":items,"folders":folders,"tables":[],"macros":[],"cards":[],"playlists":[],"combats":[],"folder":None,"sort":200000,"flags":{},"_stats":ST}
def save(pack,name,doc):
    p=ROOT/'packs-src'/pack; p.mkdir(parents=True,exist_ok=True); (p/name).write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf-8')
save('aventuras',f'02-o-segredo-das-minas_{aid}.json',adv)
for i in extras: save('extras-itens',f"item_{i['_id']}.json",dict(i,_key=f"!items!{i['_id']}"))
ids=[x['_id'] for x in actors+adv['scenes']+adv['journal']+items+folders]
(ROOT/'docs/numeros-do-livro.json').write_text(json.dumps(numbers,ensure_ascii=False,indent=1),encoding='utf-8')
print('atores',len(actors),'| itens',len(items),'| cenas',len(maps),'| ids duplicados',len(ids)-len(set(ids)))

import ajustes; ajustes.main()
