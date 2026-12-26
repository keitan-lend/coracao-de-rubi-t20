"""Gera as aventuras 1, 3, 4, 5 e 6 (a 2 vem de build_aventura02.py).
Uso: python scripts/dev/build.py <livro-da-campanha.pdf> <livro-basico.pdf> <pasta-do-sistema>"""
import sys, re, json, copy, hashlib, string, subprocess, tempfile, glob, unicodedata
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
DEV=Path(__file__).resolve().parent; ROOT=DEV.parent.parent; sys.path.insert(0,str(DEV))
import fontblocks as fb
BOOK,BASIC,SYS=sys.argv[1],sys.argv[2],Path(sys.argv[3]); MOD='coracao-de-rubi-t20'; tmp=Path(tempfile.mkdtemp())
AL=string.ascii_letters+string.digits
def sid(*p):
    h=int(hashlib.sha1('|'.join(map(str,p)).encode()).hexdigest(),16); return ''.join(AL[(h//62**i)%62] for i in range(16))
ST={"coreVersion":"14.370","systemId":"tormenta20","systemVersion":"1.6.7","createdTime":None,"modifiedTime":None,"lastModifiedBy":None,"compendiumSource":None,"duplicateSource":None,"exportSource":None}
def load(n): return json.load(open(DEV/'specs'/n,encoding='utf-8'))
ACT,ARMA,HAB,PODER=(load(n) for n in ('modelo-ator.json','modelo-arma.json','modelo-habilidade.json','modelo-poder.json'))
def norm(s): return re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()).strip()
def pack(*d):
    out={}
    for x in d:
        for f in glob.glob(str(SYS/'src/packs'/x/'**/*.json'),recursive=True):
            j=json.load(open(f,encoding='utf-8'))
            if 'type' in j and 'name' in j and 'system' in j: out[norm(j['name'])]=j
    return out
EQUIP,SPELLS,BEASTS=pack('equipamentos'),pack('magias'),pack('ameacas')

# ---------------------------------------------------------------- imagens
def raw(page,size):
    pre=tmp/f'p{page}'
    if not list(tmp.glob(f'p{page}-*.png')): subprocess.run(['pdfimages','-f',str(page),'-l',str(page),'-png',BOOK,str(pre)],check=True)
    fs=sorted(tmp.glob(f'p{page}-*.png'))
    for i,f in enumerate(fs):
        im=Image.open(f)
        if im.size==size and im.mode!='L':
            out=im.convert('RGBA')
            if i+1<len(fs):
                m=Image.open(fs[i+1])
                if m.size==size and m.mode=='L': out.putalpha(m)
            return out
    raise SystemExit(f'imagem {size} não encontrada na página {page}')
def adir(n,sub=''):
    d=ROOT/f'assets/aventura-{n:02d}'/sub; d.mkdir(parents=True,exist_ok=True); return d
def url(n,sub,name): return f'modules/{MOD}/assets/aventura-{n:02d}/{sub}/{name}.webp'
def cut_white(im):
    im=im.copy(); w,h=im.size
    for xy in [(0,0),(w-1,0),(0,h-1),(w-1,h-1),(0,h//2),(w-1,h//2)]:
        px=im.getpixel(xy)
        if min(px[:3])>235 and px[3]: ImageDraw.floodfill(im,xy,(255,255,255,0),thresh=40)
    return im
def token(im,box,path):
    im=im.crop(box).resize((400,400),Image.LANCZOS)
    mask=Image.new('L',(1600,1600),0); ImageDraw.Draw(mask).ellipse((8,8,1592,1592),fill=255)
    bg=Image.new('RGBA',(400,400),(40,28,28,255)); bg.alpha_composite(im); bg.putalpha(mask.resize((400,400),Image.LANCZOS))
    ImageDraw.Draw(bg).ellipse((3,3,396,396),outline=(130,20,20,255),width=8); bg.save(path,'WEBP',quality=92)
def arena():
    d=ROOT/'assets/comum'; d.mkdir(parents=True,exist_ok=True)
    noise=Image.effect_noise((750,500),22).filter(ImageFilter.GaussianBlur(1.2)).resize((3000,2000),Image.BICUBIC)
    Image.merge('RGB',[noise.point(lambda v,b=b:max(0,min(255,b+(v-128)//2))) for b in (74,68,62)]).save(d/'arena.webp','WEBP',quality=80)

# ---------------------------------------------------------------- fichas a partir do texto do livro
def fixcase(s): return re.sub(r'\b\w*[a-zà-ú][A-ZÀ-Ú]\w*\b',lambda m:m[0].capitalize(),s)
def tidy(s): return fixcase(re.sub(r'\s+',' ',re.sub(r' (?![aeoéàEOAÉÀx]\b)[A-Za-z](?= |$)','',s))).strip()
STD={'iniciativa','defesa','pontos de vida','deslocamento','pontos de mana','corpo a corpo','à distância','atributos','perícias','equipamento','tesouro'}
SK={'acrobacia':'acro','adestramento':'ades','atletismo':'atle','atuação':'atua','cavalgar':'cava','conhecimento':'conh','cura':'cura','diplomacia':'dipl','enganação':'enga','furtividade':'furt','guerra':'guer','intimidação':'inti','intuição':'intu','investigação':'inve','jogatina':'joga','ladinagem':'ladi','misticismo':'mist','nobreza':'nobr','pilotagem':'pilo','religião':'reli','sobrevivência':'sobr'}
T20AB=dict(acro='des',ades='car',atle='for',atua='car',cava='des',conh='int',cura='sab',dipl='car',enga='car',fort='con',furt='des',guer='int',inic='des',inti='car',intu='sab',inve='int',joga='car',ladi='des',luta='for',mist='int',nobr='int',perc='sab',pilo='des',pont='des',refl='des',reli='sab',sobr='sab',vont='sab')
SIZE=dict(min=5,peq=2,med=0,gra=-2,eno=-5,col=-10)
TAM={'minúsculo':'min','pequeno':'peq','médio':'med','grande':'gra','enorme':'eno','colossal':'col'}
DIM=dict(min=0.5,peq=0.8,med=1,gra=2,eno=3,col=4)
DTYPES={'ácido':'acido','corte':'corte','eletricidade':'eletricidade','essência':'essencia','fogo':'fogo','frio':'frio','impacto':'impacto','luz':'luz','perfuração':'perfuracao','psíquico':'psiquico','trevas':'trevas'}
def num(x):
    x=x.replace('–','-').replace('+','').replace('.','')
    return int(x) if re.fullmatch(r'-?\d+',x) else 0
def dano_tipo(n):
    n=n.lower()
    for tipo,keys in (('corte',('espada','machad','garra','cimitarra','foice','alfanje','montante','katana','lâmina','tentáculo cortante')),
                      ('perfuracao',('adaga','lança','mordida','arco','besta','pistola','chifre','florete','ferrão','presa','dardo','azagaia','virote','mosquete','rapieira','pico','agulha','espinho'))):
        if any(k in n for k in keys): return tipo
    return 'impacto'
ATK=re.compile(r'([^,.;()+]{3,60}?)(?: ?x ?(\d+))? ?\+ ?(\d+) \(([^()]*)\)')
def weapons(text,ranged):
    out=[]
    for name,qtd,bonus,inside in ATK.findall(text):
        name=re.sub(r'^\s*(?:e|ou)\s+','',name).strip()
        dmg=re.search(r'\d+d\d+(?: ?[+–-] ?\d+)?',inside)
        if not dmg or not name: continue
        rest=inside[dmg.end():]
        m=re.search(r'(?:, ?)(\d\d)',rest); x=re.search(r'x(\d)',rest)
        parts=[[dmg[0].replace(' ','').replace('–','-'),dano_tipo(name),'weapon'],['','','']]
        for d,t in re.findall(r'mais (\d+d\d+(?:\+\d+)?)(?: (?:de )?(\w+))?',rest): parts.append([d,DTYPES.get(t,parts[0][1]),''])
        q={'duas':2,'dois':2,'três':3,'quatro':4,'seis':6}.get(name.split()[0].lower())
        if q: name=' '.join(name.split()[1:])
        out.append(dict(name=name[:1].upper()+name[1:],bonus=int(bonus),parts=parts,crit=int(m[1]) if m else 20,mult=int(x[1]) if x else 2,qtd=int(qtd or q or 1),ranged=ranged,inside=inside))
    return out
def arma(w,skill_total):
    a=copy.deepcopy(ARMA); a['name']=w['name']; a['img']='icons/svg/combat.svg'; s=a['system']
    s['description']={'value':f"<p>{w['name']}: +{w['bonus']} ({tidy(w['inside'])}).</p>",'unidentified':''}; s['source']=''
    dif=w['bonus']-skill_total
    s['rolls']=[{"name":"Ataque","key":"ataque0","type":"ataque","parts":[["1d20","",""],["pont" if w['ranged'] else "luta","",""],[str(dif) if dif else "","",""]],"adaptavel":"","versatil":""},
                {"name":"Dano","key":"dano1","type":"dano","parts":w['parts'],"versatil":"","adaptavel":""}]
    s.update({'criticoM':w['crit'],'criticoX':w['mult'],'qtd':w['qtd'],'preco':0,'peso':0,'espacos':0,'alcance':'medium' if w['ranged'] else 'none','proposito':'distancia' if w['ranged'] else 'corpo-a-corpo'})
    s['propriedades']={k:False for k in s['propriedades']}
    return a
def habil(label,text):
    m=re.match(r'^(.*?)\s*\((.*)\)\s*$',label); name,par=(m[1],m[2].lower()) if m else (label,'')
    a=copy.deepcopy(HAB); a['name']=name; a['img']='icons/svg/aura.svg'; s=a['system']
    body=''.join(f'<p>{tidy(x)}</p>' for x in text.split('\n') if tidy(x))
    s['description']={'value':body,'unidentified':''}
    ex=next((v for k,v in (('padrão','action'),('movimento','move'),('completa','full'),('livre','free'),('reação','reaction')) if k in par),'')
    c=re.search(r'(\d+) pm',par)
    s['ativacao']={"execucao":ex,"custo":int(c[1]) if c else 0,"qtd":"","condicao":"","special":""}; s['rolls']=[]
    return a

# linhas que o recorte perde por caírem no topo de outra coluna (conferidas no livro)
FALTAM={'Cavaleiro do Leopardo Negro':[['Iniciativa','+17, Percepção +15']],
 'Eridibus (Bisão da Montanha)':[['Iniciativa','+21, Percepção +28, percepção às cegas'],['Defesa','64, Fort +34, Ref +28, Von +20, redução de dano 20, resistência a magia +5'],['Pontos de Vida','700']]}
def actor_from_block(b,name):
    b=dict(b,entries=FALTAM.get(name,[])+b['entries'])
    a=copy.deepcopy(ACT); s=a['system']; a['name']=name; a['items']=[]; a['effects']=[]; a['flags']={}
    ent=[(tidy(k) if k not in('•','atributos') else k, v) for k,v in b['entries']]
    get=lambda lab:' '.join(v for k,v in ent if k.lower()==lab)
    flat=fixcase(re.sub(r'\s+',' ',' '.join(f'{k} {v}' for k,v in ent)))
    def f(rx,default=0,warn=True):
        m=re.search(rx,flat,re.I)
        if not m:
            if warn: print('   aviso:',name,'sem',rx)
            return default
        return num(m[1])
    sk={'inic':f(r'Iniciativa \+?([–-]?\d+)'),'perc':f(r'Percepção \+?([–-]?\d+)'),'fort':f(r'\bFort \+?([–-]?\d+)'),'refl':f(r'\bRef \+?([–-]?\d+)'),'vont':f(r'\bVon \+?([–-]?\d+)')}
    defesa=f(r'Defesa (\d+)'); pv=f(r'Pontos de Vida ([\d.]+)'); pm=f(r'Pontos de Mana (\d+)',warn=False)
    m=re.search(r'for ([–\-\d—]+),? des ([–\-\d—]+),? con ([–\-\d—]+),? int ([–\-\d—]+),? sab ([–\-\d—]+),? car ([–\-\d—]+)',flat,re.I)
    atr=[num(x.strip(',.')) for x in m.groups()] if m else [0]*6
    if not m: print('   aviso:',name,'sem atributos')
    for k,v in zip(('for','des','con','int','sab','car'),atr): s['atributos'][k]['base']=v
    per=re.search(r'Perícias (.*?)(?:Equipamento|Tesouro|$)',flat,re.I)
    for n,v in re.findall(r'([A-Za-zÀ-ú]+) \+(\d+)',per[1] if per else ''):
        if n.lower() in SK: sk[SK[n.lower()]]=int(v)
    mel=weapons(get('corpo a corpo'),False); rng=weapons(get('à distância'),True)
    if name.startswith('Rhond'):     # seis armas listadas em tópicos, todas com o bônus do Armamento
        txt=get('corpo a corpo')+' '+' '.join('• '+v for k,v in ent if k=='•'); bonus=int(re.search(r'x6 \+(\d+)',txt)[1])
        mel=[]
        for arma_,inside in re.findall(r'• ([^(•]+?) ?\((\d+d\d+[^()]*)\)',txt):
            mel+=weapons(f'{arma_} +{bonus} ({inside})',False)
        print('   Rhond:',[w['name'] for w in mel])
    if mel: sk['luta']=mel[0]['bonus']
    if rng: sk['pont']=rng[0]['bonus']
    if not mel and not rng and get('corpo a corpo'): print('   aviso:',name,'ataque não lido:',get('corpo a corpo'))
    t=b['type'].lower()
    size=next((v for k,v in TAM.items() if k in t),'med'); s['tracos']['tamanho']=size
    s['detalhes']['tipo']=next((v for k,v in (('humanoide','hum'),('animal','ani'),('construto','con'),('espírito','esp'),('morto-vivo','mor'),('monstro','mon')) if t.startswith(k)),'mon')
    race=re.search(r'\((.*?)\)',b['type']); s['detalhes']['raca']=race[1] if race else ''
    nd=str(b['nd']); niv=1 if '/' in nd else int(nd); half=0 if '/' in nd else niv//2; tr=6 if niv>14 else 4 if niv>6 else 2
    s['attributes']['nd']=nd
    for k,p in s['pericias'].items():
        p.pop('value',None); p['outros']=0; p['treinado']=False
        if k in sk:
            ab=p.get('atributo') or T20AB[k]; base=half+s['atributos'][ab]['base']+(SIZE[size] if k=='furt' else 0)
            p['treinado']=sk[k]>=base+tr; p['outros']=sk[k]-base-(tr if p['treinado'] else 0)
    s['attributes']['pv']={'value':pv,'min':-pv//2,'max':pv,'temp':0}; s['attributes']['pm']={'value':pm,'min':0,'max':pm,'temp':0}
    mv=s['attributes']['movement']
    for k in ('walk','fly','swim','climb','burrow'): mv[k]={'base':0,'bonus':[]}
    d=get('deslocamento'); w=re.match(r'\s*(\d+)m',d); mv['walk']['base']=int(w[1]) if w else 0
    for k,rx in (('fly','voo'),('swim','nata[çr]\\w*'),('climb','escal\\w*'),('burrow','escava\\w*')):
        m=re.search(rx+r' (\d+)m',d,re.I)
        if m: mv[k]['base']=int(m[1])
    s['attributes']['sentidos']={'value':[v for k,v in (('no escuro','escuro'),('penumbra','penumbra'),('faro','faro'),('às cegas','cegas')) if k in flat.split('Defesa')[0].lower()],'custom':''}
    res=re.search(r'Von \+?\d+,? ?(.*?) ?Pontos de Vida',flat,re.I); res=tidy(res[1]).strip(' ,.') if res else ''
    s['detalhes']['resistencias']=res
    R=s['tracos']['resistencias']
    for v in R.values(): v.update({'value':0,'base':0,'imunidade':False,'vulnerabilidade':False,'excecao':0})
    for trecho in re.findall(r'imunidade a ([^;]*?)(?=, redução|, cura|;|$)',res,re.I):
        for k,v in DTYPES.items():
            if re.search(rf'\b{k}\b',trecho,re.I): R[v]['imunidade']=True
    m=re.search(r'redução de (?:(\w+) )?dano (\d+)',res,re.I)
    if m and not re.search(r'redução de dano \d+/',res): R[DTYPES.get((m[1] or '').lower(),'dano')]['base']=int(m[2])
    ic=s['tracos'].get('ic')
    if isinstance(ic,dict): ic['value']=[]
    atq=lambda l:'; '.join(f"{w['name']} +{w['bonus']} ({tidy(w['inside'])})" for w in l)
    s['detalhes'].update({'ataquescac':tidy(get('corpo a corpo')),'ataquesad':tidy(get('à distância')),'equipamento':tidy(get('equipamento')),'movimento':'','biography':{'value':'','public':''}})
    tes=re.sub(r'^Tesouro\s+','',tidy(get('tesouro'))); s['detalhes']['tesouro']='Nenhum.' if tes.startswith('Nenhum') else tes
    # itens: ataques, habilidades, magias, armaduras
    a['items']+= [arma(w,sk['pont' if w['ranged'] else 'luta']) for w in mel+rng]
    habs=[]; 
    for k,v in ent:
        if k=='•' and habs: habs[-1][1]+='\n• '+v
        elif k.lower() not in STD and k!='•': habs.append([k,v])
        elif k.lower() in STD: habs.append(None) if False else None
    a['items']+=[habil(k,v) for k,v in habs]
    magias=norm(' '.join(v for k,v in habs if k.lower().startswith('magias')))
    if magias:
        for n,sp in SPELLS.items():
            if re.search(rf'\b{n}\b',magias): a['items'].append(copy.deepcopy(sp))
    eq=norm(get('equipamento')); soma=0; heavy=False
    for tipo in (('leve','pesada'),('escudo',)):
        hits=[(n,e) for n,e in EQUIP.items() if e['system'].get('tipo') in tipo and re.search(rf'\b{n}\b',eq)]
        if not hits and tipo==('escudo',) and 'escudo' in eq: print('   aviso:',name,'escudo não identificado:',eq[:80])
        if hits:
            e=copy.deepcopy(max(hits,key=lambda h:len(h[0]))[1]); e['system']['equipado']=1; a['items'].append(e)
            soma+=e['system']['armadura']['value']; heavy=heavy or e['system']['tipo']=='pesada'
    s['attributes']['defesa'].update({'base':defesa-soma-(0 if heavy else atr[1]),'outros':0})
    cd=re.search(r'Magias\b.*?CD (\d+)',flat); s['attributes']['cd']=int(cd[1]) if cd else 0
    tk=a['prototypeToken']; tk.update({'name':name,'width':DIM[size],'height':DIM[size]})
    return a,{'def':defesa,**sk}

# ---------------------------------------------------------------- aventuras
def B(i,name=None,**k): return dict(src='book',i=i,name=name,**k)
def S(sys_,name=None,**k): return dict(src='sys',key=sys_,name=name,**k)
def L(page,key,name,**k): return dict(src='basic',page=page,key=key,name=name,**k)
def N(name,**k): return dict(src='nome',name=name,**k)      # NPC sem ficha no livro
def P(name,desc,changes=(),page=0): return dict(kind='partner',name=name,desc=desc,changes=list(changes),page=page)
def I(name,typ,desc,page,**k): return dict(kind='item',name=name,type=typ,desc=desc,page=page,**k)
RH={'Arcanista':'Aniquilação: suas magias ignoram as imunidades dos lefeu. Devastação: suas magias de dano recebem gratuitamente um dos benefícios de Magia Ampliada.',
 'Bárbaro':'Poder Gigante: em fúria, o dano da arma aumenta em um passo. Poder Esmagador: em fúria, some o dobro da Força ao dano corpo a corpo com a arma.',
 'Bardo':'Compasso: habilidades e magias de bardo não ficam mais caras em área de Tormenta. Fortíssimo: criaturas sob sua Inspiração ignoram as imunidades dos lefeu.',
 'Bucaneiro':'Zombaria: ao usar Panache contra lefeu ou criatura da Tormenta, recupera 3 PM em vez de 1. Astúcia: dobra o bônus de Esquiva Sagaz contra eles.',
 'Caçador':'Abater: o dano de Marca da Presa ganha um dado do mesmo tipo. Predador Rubro: recebe os bônus de Explorador em área de Tormenta; se já os tiver, +2.',
 'Cavaleiro':'Honra Artoniana: +2 no bônus de Duelo contra lefeu ou criatura da Tormenta. Indômito: assume Posturas como ação livre, sem custo extra em área de Tormenta.',
 'Clérigo':'Ira Divina: suas magias ignoram as imunidades dos lefeu. Arma Eclesiástica: suas magias divinas custam 1 PM a menos.',
 'Druida':'Garras Rubras: melhorias e encantos passam para as armas naturais na Forma Selvagem. Elementos Alienígenas: ataques e magias ignoram as imunidades dos lefeu.',
 'Guerreiro':'Ataque Superior: +4 no Ataque Especial contra lefeu ou criatura da Tormenta. Ataque Veloz: usa Ataque Extra até duas vezes por rodada.',
 'Inventor':'Ferramenta de Precisão: ao atacar lefeu ou criatura da Tormenta, recebe Encontrar Fraqueza. Participação na Construção: a arma conta como feita por você e seu dano aumenta em um passo.',
 'Ladino':'Ponto Cego: flanqueia lefeu e criaturas da Tormenta, e o Ataque Furtivo os afeta. Chacina: os dados do Ataque Furtivo aumentam uma categoria.',
 'Lutador':'Pancada: a arma usa o dano desarmado de Briga, com um dado extra, e aceita habilidades de ataque desarmado. Rajada: usa Ataque Relâmpago até duas vezes por ação agredir.',
 'Nobre':'Arauto: +2 no bônus de Gritar Ordens, sem custo extra em área de Tormenta. Soberania: ao usar Orgulho contra lefeu, aplica o bônus também ao dano.',
 'Paladino':'Punição Divina: Golpe Divino causa 2 dados extras contra lefeu. Juízo Final: dobra o bônus de Aura Sagrada; Aura Ardente afeta lefeu e ignora suas defesas.'}
ADV={
1:dict(title='Forja de Heróis',capa=(13,(1213,1629)),resumo='aventura urbana em Yuvalin, com os primeiros serviços dos heróis',
  handouts=[('Yuvalin','yuvalin',11,(1213,694)),('Quadro de Serviços','quadro-de-servicos',18,(1213,693)),('Ezequias','ezequias',23,(552,1042))],
  tokens={'ezequias':(23,(552,1042),(120,30,440,350))},cidade=True,
  atores=[B(0,'Estátua Animada'),B(1,'Mamãe Glop'),B(2,'Zelin Alexevich'),B(3,'Milla Hofforva',disp=0),B(4,'Ruschel Vodorov',disp=0),B(5,'Igor Raitter',disp=0),B(6,'Stagh'),
     S('glop'),S('bandido'),S('chefe bandido'),dict(src='a2',name='Gorlogg'),S('aranha gigante'),S('turba zumbi'),N('Ezequias Heldret',token='ezequias',disp=1)],
  cenas=['Entranhas da Fundição','Covil da Mamãe Glop','Oficina do Stagh','Bandidos no Serviço','Gorloggs','Aranha Gigante','Turba Zumbi','Estátuas Animadas','Chefe Bandido','Emboscada Reversa'],
  itens=[I('Éter Elemental (Frio)','consumivel','Aplique em uma arma ou munição com uma ação padrão: +1d4 de dano de frio até o fim da cena. Preço T$ 60.',27,preco=60),
         P('Stahg Familiar','Seu familiar concede +1 na CD das suas magias de frio.',page=27)]),
3:dict(title='Blefe Fatal',capa=(47,(1216,1629)),resumo='jogo, leilão e intrigas em Bac Arat',
  handouts=[('Bac Arat','bac-arat',54,(570,1629)),('Rà','ra',58,(689,975))],tokens={'ra':(58,(689,975),(190,60,490,360))},
  atores=[B(0,'Assassino Putrefato'),B(2,'Enxame de Papa-dim'),B(5,'Rà',token='ra'),B(6,'Sihnion & Sillion'),B(7,'Siora'),
     S('vampiro','Dazan, o Vampiro Falido',defesa=36,remove='Presença Majestosa'),S('esqueleto de elite','Guarda de Aslavi'),S('aparicao','Oficial do Portão'),S('esqueleto'),S('hidra','Guardiã do Cofre'),S('cultista da traicao','Irmã Medusa')],
  cenas=['Portões da Morte','Fim de Jogo','Sangue & Ouro','Floresta dos Papa-Dim','Medusas Barraqueiras','Cofre da Mansão','Assassinos Putrefatos'],
  itens=[I('Pingente da Sereia Adormecida','equipamento','Você fica imune a sono e sua recuperação de PV e PM é sempre confortável. Com uma ação de movimento e 1 PM, remove fadiga de uma criatura em alcance curto. Acessório menor, T$ 3.000.',60,preco=3000),
         I('Cálices Encantados de Mulk','equipamento','Com a palavra de comando, um cálice torna venenoso o líquido dentro dele (Fort CD Int; enjoado e perde 4d12 PV por rodada, por 10 rodadas) e o outro o transforma em antídoto. Acessório médio, T$ 7.500.',60,preco=7500),
         I('Adaga do Último Suspiro','equipamento','Adaga formidável assassina sanguinária. Gaste 2 PM e toque um cadáver para ver a última cena que ele viu. Arma específica, T$ 70.000.',60,preco=70000),
         I('Manoplas do Mestre Moldador','equipamento','Molde rocha e minérios comuns com as mãos. Lança Transmutar Objetos, com um aprimoramento extra (+3 PM: execução completa e duração permanente); se já conhecer a magia, o custo diminui em 1 PM. Acessório médio, T$ 21.000.',60,preco=21000),
         I('Pulmão da Montanha','equipamento','Fole rúnico capaz de aspirar e expirar energias elementais, necessário para forjar aço-rubi. Artefato.',60)]),
4:dict(title='Caravana Cartesiana',capa=(63,(1215,1629)),resumo='viagem com a cidade voadora de Vectora e além',
  handouts=[('Caravana','caravana',66,(1213,693)),('Confronto','confronto',73,(1213,693))],tokens={},
  atores=[B(0,'Aaron Sauer'),B(1,'Bando Pirata'),B(2,'Bhalorg'),B(3,'Capitã Alurra'),B(4,'Ginete de Serpe'),B(5,'Goblin'),B(6,'Kaminari & Raijin'),B(7,'Pudim Alvinegro'),B(8,'Revoada de Serpes'),
     B(9,'Thalliathos'),B(10,'Turba de Zumbis do Pântano'),B(11,'Verme do Gelo Larva'),B(12,'Verme do Pântano'),S('serpe'),S('dragao adulto','Thalliathos (Forma de Dragão)')],
  cenas=['Templo Ozora','Pudim Alvinegro','Prisioneiros no Navio','Chama do Rei','Jantar à Luz de Chamas','Chuva de Goblins','Montanha dos Ventos','Guardião do Inverno','Ases nas Alturas'],
  itens=[P('Masaru (Iniciante)','Você recebe +2 em testes de ataque corpo a corpo.',[('ataque',2)],67),
         P('Masaru (Veterano)','Além do bônus de iniciante, uma vez por rodada causa 3d6 de dano de eletricidade, fogo ou frio em um alvo atingido por seu ataque corpo a corpo.',[('ataque',2)],67),
         P('Masaru (Mestre)','Além dos benefícios anteriores, uma vez por cena você pode usar um dos jutsus de Masaru como ação livre (veja o livro).',[('ataque',2)],67)]),
5:dict(title='Mentes Malignas que Planejam Destruição',capa=(85,(1216,1629)),resumo='Yuvalin sob ataque',
  handouts=[('Príncipe Conrad','principe-conrad',94,(695,983)),('ARQUEMIS-B','arquemis-b',98,(1216,619))],
  tokens={'principe-conrad':(94,(695,983),(290,40,590,340)),'arquemis-b':(98,(1216,619),(700,40,1220,560))},
  atores=[B(0,'ARQUEMIS-B',token='arquemis-b'),B(1,'Bateria de Artilharia'),B(2,"Ber'baram"),B(3,"Manada de Ber'baram"),B(4,'Corvo de Krauser'),B(5,'Diligência Dracocérbera'),B(6,'Golem de Reconhecimento'),
     B(7,'Grupo de Assalto de Elite'),B(8,'Hidra Helicoide'),B(9,'Príncipe Conrad Kor Kovith',token='principe-conrad'),B(10,'Reator da Tormenta'),
     S('golem de ferro'),S('capitaobaluarte','Capitão-Baluarte'),S('capelao de guerra'),L(295,'Leopardo','Cavaleiro do Leopardo Negro')],
  cenas=['Hidra Helicoide','Diligência Dracocérbera','Corvo de Krauser','Muros Externos','Jardins-Estufa','Bairro Boêmio','Distrito da Bigorna','Ber-baram','Sede da Guilda','Kanpeki','Portões da Fundição','Príncipe do Submundo','Batalha contra o ARQUEMIS-B','Reator da Tormenta'],
  itens=[P(n,d,page=p) for n,d,p in (('Mestre Muramune','Parceiro combatente e guardião mestre.',92),('Penellope','Parceira guardiã veterana.',94),('Goro Okazaki','Parceiro combatente veterano.',94),('Artemis','Parceira médica veterana.',94),('Galix','Parceiro destruidor veterano.',94))]),
6:dict(title='Horizonte de Sangue',capa=(105,(1216,1629)),resumo='expedição final à área de Tormenta',
  handouts=[('Cidade Rubra','cidade-rubra',115,(1216,682)),('Interior da Cidade Rubra','cidade-rubra-interior',116,(1216,682)),('O Coração','o-coracao',122,(1213,693))],tokens={'ezequias':(23,(552,1042),(120,30,440,350))},
  atores=[B(0,'Adramalek, Cardeal da Dominação'),B(1,'Elemental Corrompido'),B(2,'Eridibus (Centopeia-Dragão)'),B(3,'Eridibus (Bisão da Montanha)'),B(4,'Eridibus (Lula Abissal)'),B(5,'Esmagador Coletivo'),
     B(6,'Ezequias Heldret',token='ezequias'),B(7,'Hashmalan, Cardeal da Assimilação'),B(8,'Ezzayn'),B(9,'Sarektril'),B(10,'Zirradak'),B(11,'Queklain, Cardeal da Devoção'),B(12,'Rhond, Deus das Armas'),
     L(315,'Thuwarokk','Thuwarokk'),L(316,'Aharadak','Sacerdote de Aharadak')],
  cenas=['Amostra Grátis','Fauna Lefeu','Carmesim','Travessia do Elemental','O Arauto Carmesim','Eridibus','Cardeal da Dominação','Hashmalan','Ritual da Essência','Rhond'],
  itens=[P('Reynard, o Arquimago','Você recebe +5 em Misticismo e Vontade, +20 PM e pode lançar Globo de Invulnerabilidade e Relâmpago Flamejante de Reynard.',[('system.pericias.mist.bonus',5),('system.pericias.vont.bonus',5),('system.attributes.pm.bonus.total',20)],108),
         I('Armadura Rubra','equipamento','Armadura de matéria vermelha, de qualquer tipo do livro básico, com três melhorias e três encantos. Ajusta-se ao usuário e concede resistência a Tormenta +5.',109),
         I('Espada da Tormenta','equipamento','Espada bastarda aumentada atroz de matéria vermelha, ameaçadora e formidável; +5 em testes para não ser desarmado. Arma específica maior, T$ 46.600.',126,preco=46600)]
        +[I(f'Armas de Rhond: {k}','poder',v+' Vale apenas empunhando a arma.',109,cls=k) for k,v in RH.items()])}
A2=json.load(open(glob.glob(str(ROOT/'packs-src/aventuras/02*'))[0],encoding='utf-8'))
TPL=json.load(open(DEV/'scene-v14-modelo.json',encoding='utf-8'))
def fx(name,changes):
    return {"_id":sid('fx',name),"name":name,"type":"base","img":"icons/svg/aura.svg","system":{"changes":[{"key":k,"value":str(v),"type":"add","phase":"initial"} for k,v in changes]},"disabled":False,"transfer":True,"flags":{"tormenta20":{}},"_stats":ST}
def extra(d):
    if d['kind']=='partner':
        a=copy.deepcopy(PODER); n=f"{d['name']} (Parceiro)"; a.update({'name':n,'img':'icons/svg/mystery-man.svg','effects':[fx(n,d['changes'])] if d['changes'] else []})
    elif d['type']=='poder':
        a=copy.deepcopy(PODER); n=d['name']; a.update({'name':n,'img':'icons/svg/aura.svg','effects':[]}); a['system'].update({'tipo':'geral','subtipo':'Armas de Rhond'})
    else:
        a={'name':d['name'],'type':d['type'],'img':'icons/svg/item-bag.svg','effects':[],'system':{'qtd':1,'preco':d.get('preco',0),'espacos':1}}
        if d['type']=='equipamento': a['system']['tipo']='acessorio'
        n=d['name']
    a.update({'_id':sid('item',n),'folder':None,'sort':0,'flags':{},'ownership':{'default':0},'_stats':ST})
    a['system'].update({'description':{'value':f"<p>{d['desc']}</p>",'unidentified':''},'source':f"Coração de Rubi (p. {d['page']})"})
    return a
def save(pk,name,doc):
    p=ROOT/'packs-src'/pk; p.mkdir(parents=True,exist_ok=True); (p/name).write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf-8')
def slug(s): return norm(s).replace(' ','-')
arena(); numbers={}
ranges={1:(26,28),3:(59,62),4:(80,84),5:(101,104),6:(123,128)}
for n,c in ADV.items():
    NN=f'{n:02d}'; title=c['title']; print('== Aventura',n,title)
    raw(*c['capa']).convert('RGB').save(adir(n)/'capa.webp','WEBP',quality=88)
    for hname,hs,page,size in c['handouts']:
        cut_white(raw(page,size)).save(adir(n,'handouts')/f'{hs}.webp','WEBP',quality=88)
    for tn,(page,size,box) in c['tokens'].items():
        token(cut_white(raw(page,size)),box,adir(n,'tokens')/f'{tn}.webp')
    if c.get('cidade'):
        subprocess.run(['pdfimages','-f','8','-l','8','-png',BOOK,str(tmp/'c')],check=True)
        big=max((Image.open(f) for f in tmp.glob('c-*.png') if Image.open(f).size[0]!=1243 and Image.open(f).mode!='L'),key=lambda i:i.size[0]*i.size[1])
        big.convert('RGB').save(adir(n,'handouts')/'mapa-de-yuvalin.webp','WEBP',quality=90); c['handouts'].append(('Mapa de Yuvalin','mapa-de-yuvalin',8,big.size))
    fid={t:sid('folder',t,NN) for t in ('Actor','Scene','JournalEntry','Item')}
    folders=[]
    for t in fid:
        r=sid('root',t)
        for i,nm,par,col in ((r,'Coração de Rubi',None,'#6b0606'),(fid[t],f'{NN} - {title}',r,'#c01c28')):
            folders.append({"_id":i,"type":t,"name":nm,"folder":par,"sorting":"a","sort":0,"color":col,"flags":{},"description":"","_stats":ST})
    blocks=fb.blocks(BOOK,*ranges[n]); actors=[]
    for sp in c['atores']:
        src=sp['src']; nums=None
        if src=='book': a,nums=actor_from_block(blocks[sp['i']],sp['name'])
        elif src=='basic':
            bl=next(b for b in fb.blocks(BASIC,sp['page']+6,sp['page']+7,760) if sp['key'].lower() in b['name'].lower()); a,nums=actor_from_block(bl,sp['name'])
        elif src=='a2': a=copy.deepcopy(next(x for x in A2['actors'] if x['name']==sp['name']))
        elif src=='sys':
            a=copy.deepcopy(BEASTS[sp['key']]); a.pop('_key',None)
            if sp.get('name'): a['name']=sp['name']; a.setdefault('prototypeToken',{})['name']=sp['name']
            if sp.get('remove'): a['items']=[i for i in a['items'] if i['name']!=sp['remove']]
            if sp.get('defesa'):   # o livro troca a Defesa: ajusta a base pela diferença para a ficha oficial (45)
                a['system']['attributes']['defesa']['base']-=45-sp['defesa']
        else:
            a=copy.deepcopy(ACT); a['name']=sp['name']; a['items']=[]
            for p in a['system']['pericias'].values(): p.pop('value',None); p['outros']=0; p['treinado']=False
            a['system']['tracos']['tamanho']='med'; a['system']['attributes']['nd']='1'; a['system']['attributes']['pv']={'value':0,'min':0,'max':0,'temp':0}; a['system']['attributes']['defesa']['base']=10; a['prototypeToken'].update({'name':sp['name'],'width':1,'height':1})
        nm=a['name']; disp=sp.get('disp',-1)
        a.update({'_id':sid('actor',NN,nm),'folder':fid['Actor'],'_stats':ST}); a.setdefault('ownership',{'default':0})
        tk=a.setdefault('prototypeToken',{'name':nm}); tk['disposition']=disp; tk.pop('randomImg',None)
        if sp.get('token'):
            a['img']=url(n,'tokens',sp['token']); tk.setdefault('texture',{})['src']=a['img']
        elif src in ('book','basic','nome'):
            a['img']='icons/svg/mystery-man.svg'; tk['texture']=dict(tk.get('texture',{}),src=a['img'])
        for k,it in enumerate(a['items']):
            it['_id']=sid('ai',NN,nm,k); it['_stats']=ST; it['folder']=None; it.pop('_key',None); it.pop('uuid',None); it['sort']=(k+1)*100000
            for m,e in enumerate(it.get('effects') or []): e['_id']=sid('ae',NN,nm,k,m); e.pop('_key',None); e['_stats']=ST
        for m,e in enumerate(a.get('effects') or []): e['_id']=sid('aae',NN,nm,m); e.pop('_key',None)
        actors.append(a)
        if nums: numbers[f'{NN} {nm}']=nums
    scenes=[]
    for k,sname in enumerate(c['cenas']):
        sc=copy.deepcopy(TPL); sc.update({'_id':sid('scene',NN,sname),'name':sname,'folder':fid['Scene'],'sort':(k+1)*100000,'width':3000,'height':2000,'shiftX':0,'shiftY':0,'flags':{},'_stats':ST})
        sc['grid'].update({'size':100,'alpha':0.25}); lv=sc['levels'][0]; lv['name']=sname; lv['_stats']=ST; lv['background']['src']=f'modules/{MOD}/assets/comum/arena.webp'; scenes.append(sc)
    journal=[{"_id":sid('journal',NN,hs),"name":hn,"folder":fid['JournalEntry'],"sort":(k+1)*100000,"ownership":{"default":0},"flags":{},"_stats":ST,
        "pages":[{"_id":sid('page',NN,hs),"name":hn,"type":"image","title":{"show":True,"level":1},"image":{"caption":""},"text":{"format":1},"video":{"controls":True,"volume":0.5},"src":url(n,'handouts',hs),"system":{},"sort":0,"ownership":{"default":-1},"flags":{},"_stats":ST}]}
        for k,(hn,hs,*_) in enumerate(c['handouts'])]
    ex=[extra(d) for d in c['itens']]
    for e in ex: save('extras-itens',f"item_{e['_id']}.json",dict(e,_key=f"!items!{e['_id']}"))
    aid=sid('adventure',NN)
    adv={"_id":aid,"_key":f"!adventures!{aid}","name":title,"img":f"modules/{MOD}/assets/aventura-{NN}/capa.webp","caption":f"Coração de Rubi, Aventura {n} - {title}",
      "description":f"<p>Aventura {n} de Coração de Rubi: {c['resumo']}. Traz fichas, itens, cenas e handouts; a história está no livro.</p>",
      "actors":actors,"scenes":scenes,"journal":journal,"items":[dict(copy.deepcopy(e),folder=fid['Item']) for e in ex],"folders":folders,"tables":[],"macros":[],"cards":[],"playlists":[],"combats":[],"folder":None,"sort":n*100000,"flags":{},"_stats":ST}
    save('aventuras',f'{NN}-{slug(title)}_{aid}.json',adv)
    ids=[x['_id'] for x in actors+scenes+journal+adv['items']+folders]
    print(f'   atores {len(actors)} | cenas {len(scenes)} | handouts {len(journal)} | itens {len(ex)} | ids duplicados {len(ids)-len(set(ids))}')
(ROOT/'docs/numeros-do-livro-demais.json').write_text(json.dumps(numbers,ensure_ascii=False,indent=1),encoding='utf-8')

import ajustes; ajustes.main()
