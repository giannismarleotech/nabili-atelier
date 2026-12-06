import json,re,html,unicodedata
from pathlib import Path
root=Path(__file__).resolve().parents[1]
house=json.loads((root/'wrangler.jsonc').read_text())['name'].removeprefix('nabili-')
data=json.loads((root/'content/municipalities.json').read_text())
services=[s for s in json.loads((root/'content/search-pages.json').read_text()) if s['kind']=='service']
def slug(s):return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip('-')
def add(file,block):
 t=file.read_text();t=re.sub(r'<!-- municipalities:start -->.*?<!-- municipalities:end -->','',t,flags=re.S)
 t=t.replace('</main>','<!-- municipalities:start -->'+block+'<!-- municipalities:end --></main>')
 if '/municipalities.js' not in t:t=t.replace('</head>','<script defer src="/municipalities.js"></script></head>')
 file.write_text(t)
allgroups=''
for province,names in data['provinces'].items():
 items=''
 for name in names:
  links=''.join(f'<li><a href="/{house}/diensten/{s["slug"]}/">{html.escape(s["title"])}</a></li>' for s in services)
  items+=f'<details class="municipality-item" id="gemeente-{slug(name)}" data-name="{html.escape(name)}"><summary>{html.escape(name)}</summary><p>Deze diensten kun je aanvragen voor jouw project in {html.escape(name)}. De uitvoering en planning worden afgestemd op de locatie en de ondergrond.</p><ul>{links}</ul><p><a href="/{house}/contact/">Bespreek je project in {html.escape(name)}</a></p></details>'
 block=f'<section class="municipality-directory"><h2>Alle gemeenten in deze provincie</h2><p>Kies je gemeente en bekijk alle diensten. We werken vanuit Nevele en bespreken elk project op afspraak.</p><label for="gemeente-zoek">Zoek jouw gemeente</label><input id="gemeente-zoek" type="search" placeholder="Naam van je gemeente" autocomplete="off"/><p class="municipality-count" aria-live="polite"></p>{items}</section>'
 add(root/f'dist/{house}/regios/{province}/index.html',block)
 allgroups+='<section><h2>'+province.replace('-',' ').title()+'</h2><div class="municipality-links">'+''.join(f'<a class="municipality-item" data-name="{html.escape(n)}" href="/{house}/regios/{province}/#gemeente-{slug(n)}">{html.escape(n)}</a>' for n in names)+'</div></section>'
add(root/f'dist/{house}/regios/index.html','<section class="municipality-directory"><h2>Vind jouw gemeente</h2><p>Ons werkgebied omvat alle 285 Vlaamse gemeenten. Kies hieronder je gemeente voor het beschikbare aanbod. Nevele en andere deelgemeenten vallen binnen dit werkgebied.</p><label for="gemeente-zoek">Zoek jouw gemeente</label><input id="gemeente-zoek" type="search" placeholder="Bijvoorbeeld Brugge, Leuven of Genk" autocomplete="off"/><p class="municipality-count" aria-live="polite"></p>'+allgroups+'</section>')
(root/'dist/municipalities.js').write_text('''(()=>{const box=document.querySelector('.municipality-directory');if(!box)return;const input=box.querySelector('input');const rows=[...box.querySelectorAll('.municipality-item')];const norm=s=>s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();input.addEventListener('input',()=>{let count=0;rows.forEach(row=>{row.hidden=!norm(row.dataset.name).includes(norm(input.value.trim()));if(!row.hidden)count++});box.querySelector('.municipality-count').textContent=count?count+(count===1?' gemeente gevonden':' gemeenten gevonden'):'Geen gemeente gevonden. Zoek op de huidige gemeentenaam of neem contact op.'});function openHash(){const id=decodeURIComponent(location.hash.slice(1));const target=document.getElementById(id);if(target?.tagName==='DETAILS')target.open=true}openHash();addEventListener('hashchange',openHash)})();''')
css='''\n/* Municipal directory */\n.municipality-directory input{display:block;width:100%;max-width:580px;font:inherit;color:inherit;background:transparent;border:1px solid #aa874c88;border-radius:12px;padding:16px;margin:12px 0 24px}.municipality-links{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}.municipality-links a{font-size:1rem}.municipality-item[hidden]{display:none!important}.municipality-item{scroll-margin-top:130px}.municipality-directory li{margin:12px 0}.municipality-directory ul{padding-left:22px}@media(max-width:650px){.municipality-links{grid-template-columns:1fr 1fr;gap:18px 12px}.municipality-links a{overflow-wrap:anywhere}}\n'''
f=root/'dist/search-pages.css';text=f.read_text();text=text.split('/* Municipal directory */')[0];f.write_text(text+css)
