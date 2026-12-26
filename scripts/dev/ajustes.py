"""Ajustes aplicados sobre packs-src depois da geração. Pode rodar várias vezes.
Origem: livro básico T20 v1.3 (cap. 7) e as marcas lidas pelo módulo tormenta20-correcoes."""
import json, glob, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; FX='tormenta20-correcoes'

MORTOS={'Turba Zumbi','Esqueleto','Guarda de Aslavi','Oficial do Portão','Dazan, o Vampiro Falido'}
TIPO={**{n:'mor' for n in MORTOS},'Irmã Medusa':'mon'}
INT_NULA={'Glop','Mamãe Glop','Turba Zumbi','Esqueleto','Guarda de Aslavi','Golem de Ferro','Esmagador Coletivo'}
CRIT={'Stagh',"Ber'baram","Manada de Ber'baram",'Elemental Corrompido','Esmagador Coletivo','Thuwarokk'}
METADE={'Eridibus (Bisão da Montanha)','Thuwarokk'}
FLAGS={'Turba Zumbi':{'fraquezaZumbi':True},'Oficial do Portão':{'incorporeo':True}}
CONDICOES={'Cavaleiro do Leopardo Negro':['medo'],'Sacerdote de Aharadak':['confuso'],'Serpe':['paralisado'],
  'Thuwarokk':['cansaco','metabolismo','metamorfose','paralisado','veneno']}
IMUNE={'Thuwarokk':['acido','eletricidade','fogo','frio','luz','trevas']}
RD={'Sacerdote de Aharadak':{k:10 for k in ('acido','eletricidade','fogo','frio','luz','trevas')}}
# CD diferente do livro: (ator, item ou None para todos) -> (errada, certa)
CD={('Irmã Medusa',None):(22,26),('Thalliathos (Forma de Dragão)','Aura Aterradora'):(21,31)}
CD_FICHA={'Irmã Medusa':26,'Cavaleiro do Leopardo Negro':28}
NOMES={'fort':'Fortitude','ref':'Reflexos','von':'Vontade'}
SAVE=re.compile(r'\b(Fort(?:itude)?|Ref(?:lexos)?|Von(?:t|tade)?)\s+\(?CD\s*(\d+)\)?([^).;]*)')
SAVE2=re.compile(r'teste de (Fortitude|Reflexos|Vontade)\s*\(CD\s*(\d+)\)([^.]*\.[^.]*)')

def resistencia(item):
    """Preenche resistencia.txt e a CD das habilidades que citam um teste na descrição."""
    s=item['system']; r=s.get('resistencia')
    if item['type']=='poder' and r is None and item['name']=='Pancada Rubi': r=s['resistencia']={'atributo':'','bonus':0,'txt':''}
    if item['type']!='poder' or not isinstance(r,dict): return
    t=re.sub(r'<[^>]+>',' ',s.get('description',{}).get('value',''))
    m=SAVE.search(t) or SAVE2.search(t)
    if not m: return
    nome=NOMES[m[1][:3 if m[1][0]!='F' else 4].lower()]; fim=m[3].lower()
    if not r.get('txt'):
        r['txt']=nome+(' Metade' if 'metade' in fim else ' Parcial' if 'parcial' in fim else ' Evita' if 'evita' in fim else '')
    item.setdefault('flags',{}).setdefault(FX,{})['cd']=int(m[2])

def ajustar(a):
    n=a['name']; s=a['system']
    if n in TIPO: s['detalhes']['tipo']=TIPO[n]
    flags=dict(FLAGS.get(n,{}))
    if n in INT_NULA: flags['intNula']=True
    if n in CRIT: flags['imuneCritico']=True
    if n in METADE: flags['danoMetade']=['corte','impacto','perfuracao']
    if flags: a.setdefault('flags',{}).setdefault(FX,{}).update(flags)
    R=s['tracos']['resistencias']
    for k in IMUNE.get(n,[]): R[k]['imunidade']=True
    for k,v in RD.get(n,{}).items(): R[k]['base']=v
    for r in R.values():                      # RD gravada no campo antigo
        if r.get('value') and not r.get('base'): r['base']=r['value']
    if n in CONDICOES:
        ic=s['tracos'].setdefault('ic',{'value':[],'custom':''})
        ic['value']+=[c for c in CONDICOES[n] if c not in ic['value']]
    if n in CD_FICHA: s['attributes']['cd']=CD_FICHA[n]
    for (ator,nome),(de,para) in CD.items():
        if ator!=n: continue
        for i in a['items']:
            d=i['system'].get('description')
            if d and (nome is None or i['name']==nome): d['value']=re.sub(rf'CD {de}\b',f'CD {para}',d['value'])
    if s['tracos']['tamanho']!='med': s['pericias']['furt']['size']=True
    if s['tracos']['tamanho']=='col': a['prototypeToken'].update(width=6,height=6)
    for i in a['items']:
        resistencia(i)
        if n=='Dazan, o Vampiro Falido' and i['name']=='Espada longa x2':   # livro: x2 +36
            i['name']='Espada longa'; i['system']['qtd']=2
            next(r for r in i['system']['rolls'] if r['type']=='ataque')['parts'][2][0]='11'

def main():
    for f in glob.glob(str(ROOT/'packs-src/aventuras/*.json')):
        d=json.loads(Path(f).read_text(encoding='utf-8'))
        col=set()
        for a in d['actors']:
            ajustar(a)
            if a['system']['tracos']['tamanho']=='col': col.add(a['_id'])
        for sc in d['scenes']:
            for t in sc.get('tokens',[]):
                if t.get('actorId') in col: t.update(width=6,height=6)
        Path(f).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__': main()
