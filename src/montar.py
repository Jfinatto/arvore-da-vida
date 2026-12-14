"""Monta index.html, silhuetas.png e CREDITOS.md na raiz do repositório.

Uso, de dentro da pasta src:
    python montar.py              consulta o PhyloPic para nomes novos e remonta tudo
    python montar.py --sem-busca  só remonta, usando o que já está em cache.json
Precisa de Python 3 e do Pillow (pip install pillow).
"""
import json, os, re, sys, unicodedata, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
OUT = RAIZ
IMGDIR = os.path.join(AQUI, 'img_cache')
CACHE = os.path.join(AQUI, 'cache.json')
os.makedirs(IMGDIR, exist_ok=True)
API = 'https://api.phylopic.org'
UA = {'User-Agent': 'arvore-da-vida/1.0'}
BUSCAR = '--sem-busca' not in sys.argv

def get(url, raw=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        b = r.read()
    return b if raw else json.loads(b)

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn').lower()

def slug(s):
    return re.sub(r'^-|-$', '', re.sub(r'[^a-z0-9]+', '-', norm(s)))

# ---- dados (mesma lógica do JavaScript da página) ----
linhas = open(os.path.join(AQUI, 'dados.txt'), encoding='utf-8').read().split('\n')
top = {'n': 'Biosfera', 's': '', 'r': 'b', 'c': [], 'p': None}
pilha = [(top, -1)]
for l in linhas:
    if not l.strip():
        continue
    d = len(l) - len(l.lstrip())
    t = l.strip()
    partes = [x.strip() for x in t[2:].split('|')]
    o = {'n': partes[0], 's': partes[1] if len(partes) > 1 else '', 'r': t[0], 'c': []}
    while pilha[-1][1] >= d:
        pilha.pop()
    o['p'] = pilha[-1][0]
    o['p']['c'].append(o)
    pilha.append((o, d))

slugs = set()
todos = []
def walk(o):
    todos.append(o)
    o['grp'] = bool(o['c']) or o['r'] != 'e'
    if o['p']:
        k = slug(o['n'])
        if k in slugs:
            k = slug(o['n'] + '-' + o['p']['n'])
        while k in slugs:
            k += '-2'
        o['id'] = k
    else:
        o['id'] = ''
    slugs.add(o['id'])
    for c in o['c']:
        walk(c)
walk(top)

def limpo(s):
    s = re.sub(r'\(.*?\)', '', s).split(' e ')[0].strip()
    if not s or not s[0].isupper() or not re.fullmatch(r'[A-Za-z\- ]+', s):
        return None
    w = s.split()
    return ' '.join(w[:2])

def linhagem(o):
    while o:
        if o['n'] == 'Vírus':
            return 'vi'
        o = o['p']
    return ''

# ---- PhyloPic ----
cache = json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}
build = None
OK = ('publicdomain', '/by/', '/by-sa/')

def lic_curta(h):
    if 'publicdomain/zero' in h: return 'CC0'
    if 'publicdomain' in h: return 'domínio público'
    m = re.search(r'/licenses/([a-z\-]+)/([\d.]+)', h)
    return f'CC {m.group(1).upper()} {m.group(2)}' if m else 'licença livre'

def consulta(nome):
    if nome in cache:
        return cache[nome]
    res = None
    try:
        u = f'{API}/nodes?build={build}&filter_name={urllib.parse.quote(nome.lower())}&embed_items=true&embed_primaryImage=true&page=0'
        d = get(u)
        for it in d.get('_embedded', {}).get('items', []):
            nomes = [norm(x['text']) for x in it['names'][0]] if it.get('names') else []
            pi = it.get('_embedded', {}).get('primaryImage')
            if not pi:
                continue
            lk = pi['_links']
            lic = lk.get('license', {}).get('href', '')
            if not any(x in lic for x in OK):
                continue
            ras = sorted(lk.get('rasterFiles', []), key=lambda r: int(r['sizes'].split('x')[0]))
            if not ras:
                continue
            uuid = pi['uuid']
            autor = pi.get('attribution') or lk.get('contributor', {}).get('title', 'PhyloPic')
            res = {'uuid': uuid, 'url': ras[0]['href'], 'autor': autor, 'lic': lic_curta(lic), 'nome': ' '.join(nomes)}
            break
    except Exception as e:
        print('erro', nome, e, file=sys.stderr)
        return None
    cache[nome] = res
    return res

OVR = {'animais': 'Panthera leo', 'cordados': 'Thunnus', 'vertebrados': 'Canis lupus', 'mamiferos': 'Ursus arctos',
       'placentarios': 'Cervus elaphus', 'artropodes': 'Apis mellifera', 'moluscos': 'Helix pomatia', 'plantas': 'Quercus',
       'angiospermas': 'Helianthus annuus', 'fungos': 'Amanita muscaria', 'ascomicetos': 'Morchella',
       'basidiomicetos': 'Agaricus bisporus', 'alveolados': 'Paramecium', 'pitons': 'Python',
       'corais-najas-e-mambas': 'Naja', 'magnoliideas': 'Magnolia', 'angiospermas-antigas': 'Nymphaea'}
SEM = {'eucariontes', 'protistas', 'bacterias', 'arqueias'}

pedidos = []
for o in todos:
    if not o['grp'] or not o['p'] or linhagem(o) == 'vi' or o['id'] in SEM:
        continue
    cand = [OVR[o['id']]] if o['id'] in OVR else []
    folhas = [c for c in o['c'] if not c['grp']]
    for c in folhas[:3]:
        n = limpo(c['s'])
        if n: cand.append(n)
    n = limpo(o['s'])
    if n: cand.append(n)
    o['cand'] = cand
    pedidos += cand
pedidos = [p for p in dict.fromkeys(pedidos) if p not in cache]

if BUSCAR and pedidos:
    build = get(API + '/')['build']
    print(len(pedidos), 'nomes para consultar')
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(consulta, pedidos))
    json.dump(cache, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

# ---- escolha por grupo (filhos sem imagem herdam do primeiro descendente com imagem) ----
escolha = {}
def escolher(o):
    for c in o['c']:
        escolher(c)
    if not o['grp'] or not o['p'] or linhagem(o) == 'vi' or o['id'] in SEM:
        return
    for n in o.get('cand', []):
        r = cache.get(n)
        if r:
            escolha[o['id']] = r
            return
    for c in o['c']:
        if c['id'] in escolha:
            escolha[o['id']] = escolha[c['id']]
            return
escolher(top)

def baixar(r):
    dest = os.path.join(IMGDIR, r['uuid'] + '.png')
    if not os.path.exists(dest):
        try:
            open(dest, 'wb').write(get(r['url'], raw=True))
        except Exception as e:
            print('falha imagem', r['url'], e, file=sys.stderr)
            return None
    return r['uuid']

unicos = {r['uuid']: r for r in escolha.values()}
with ThreadPoolExecutor(6) as ex:
    list(ex.map(baixar, unicos.values()))
img = {k: [r['uuid'], r['autor'], r['lic']] for k, r in escolha.items() if os.path.exists(os.path.join(IMGDIR, r['uuid'] + '.png'))}
usados = {v[0] + '.png' for v in img.values()}
for arq in os.listdir(IMGDIR):
    if arq not in usados:
        os.remove(os.path.join(IMGDIR, arq))
grupos = [o for o in todos if o['grp'] and o['p']]
print(f'{len(img)} de {len(grupos)} grupos com silhueta; {len(unicos)} imagens')

sem = [o['n'] for o in grupos if o['id'] not in img and linhagem(o) != 'vi']
print('sem silhueta:', len(sem))

# ---- sprite: todas as silhuetas numa imagem só ----
from PIL import Image
CEL, PAD, COLS = 160, 10, 24
ids = sorted({v[0] for v in img.values()})
pos = {u: i for i, u in enumerate(ids)}
ROWS = (len(ids) + COLS - 1) // COLS
sp = Image.new('LA', (CEL * COLS, CEL * ROWS), (0, 0))
for u, i in pos.items():
    a = Image.open(os.path.join(IMGDIR, u + '.png')).convert('RGBA').getchannel('A')
    a = a.crop(a.getbbox()) if a.getbbox() else a
    a.thumbnail((CEL - 2 * PAD, CEL - 2 * PAD), Image.LANCZOS)
    x = (i % COLS) * CEL + (CEL - a.width) // 2
    y = (i // COLS) * CEL + (CEL - a.height) // 2
    sp.paste(Image.merge('LA', (Image.new('L', a.size, 0), a)), (x, y))
sp.save(os.path.join(OUT, 'silhuetas.png'), optimize=True)
img2 = {k: [pos[v[0]], v[1], v[2]] for k, v in img.items()}
html = open(os.path.join(AQUI, 'modelo.html'), encoding='utf-8').read()
html = html.replace('@@DATA@@', open(os.path.join(AQUI, 'dados.txt'), encoding='utf-8').read().rstrip())
html = html.replace('@@ICONS@@', open(os.path.join(AQUI, 'icones.js'), encoding='utf-8').read())
html = html.replace('const IMG={};/*IMG*/', f'const SPR={{c:{COLS},r:{ROWS}}};const IMG=' + json.dumps(img2, ensure_ascii=False, separators=(',', ':')) + ';')
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
print('sprite', len(ids), 'imagens', COLS, 'x', ROWS, os.path.getsize(os.path.join(OUT, 'silhuetas.png')) // 1024, 'KB')

# ---- créditos ----
nomes = {o['id']: o['n'] for o in todos}
por_img = {}
for k, r in escolha.items():
    if k in img:
        por_img.setdefault(r['uuid'], (r, []))[1].append(nomes[k])
md = ['# Créditos das silhuetas', '',
      'Todas as silhuetas vêm do [PhyloPic](https://www.phylopic.org), usadas conforme a licença de cada uma',
      '(CC0, domínio público, CC BY ou CC BY-SA). Elas foram reduzidas e reunidas em `silhuetas.png`.',
      'Os grupos sem silhueta usam desenhos próprios (`src/icones.js`).', '',
      '| Usada em | Autor | Licença | Original |', '|---|---|---|---|']
for u, (r, gs) in sorted(por_img.items(), key=lambda x: norm(x[1][1][0])):
    usado = ', '.join(gs).replace('|', '/')
    md.append(f"| {usado} | {r['autor'].replace('|', '/')} | {r['lic']} | [ver](https://www.phylopic.org/images/{u}) |")
open(os.path.join(OUT, 'CREDITOS.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('créditos:', len(por_img), 'imagens')
