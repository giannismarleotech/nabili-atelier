import json,re,html,unicodedata
from pathlib import Path
from html.parser import HTMLParser
from PIL import Image
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1];config=json.loads((root/'wrangler.jsonc').read_text());h=config['name'].removeprefix('nabili-');base='https://nabili-'+h+'.be';brand='Nabili '+h.title();dist=root/'dist';out=root/'src';out.mkdir(exist_ok=True)
def slug(s):return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip('-')
municipalities=[dict(name=n,slug=slug(n),province=p) for p,names in json.loads((root/'content/municipalities.json').read_text())['provinces'].items() for n in names]
assert len(municipalities)==285 and len({m['slug'] for m in municipalities})==285
regions={r[0]:r[3] for r in json.loads((root/'content/regions.json').read_text()) if r[0] in ['antwerpen','limburg','oost-vlaanderen','west-vlaanderen','vlaams-brabant']}
services=[s for s in json.loads((root/'content/search-pages.json').read_text()) if s['kind']=='service']
local_titles={'muren-en-plafonds':'Muren en plafonds spuiten','nieuwbouw':'Spuitwerken voor nieuwbouw','appartementen':'Appartementen laten spuiten','kantoren-en-dokterspraktijken':'Spuitwerk voor kantoren en praktijken','lakwerk-deuren-maatmeubilair':'Deuren en maatmeubilair lakken','gevels':'Gevels laten spuiten','microcement-badkamers-douches':'Microcement badkamers en douches','naadloze-vloeren':'Naadloze microcementvloeren','keukens-werkbladen':'Microcement keukens en werkbladen','wanden-maatmeubilair':'Decoratieve wanden en maatmeubilair','aqua-sensa':'Aqua Sensa laten plaatsen'}
intakes={
'muren-en-plafonds':['Overzichtsfoto’s van de muren en plafonds','Afmetingen per ruimte en de plafondhoogte','Bestaande afwerking en zichtbare beschadigingen','Gewenste kleuren en te beschermen onderdelen'],
'nieuwbouw':['Bouwplannen en oppervlakten per verdieping','Stand van pleisterwerk en andere voorbereidende werken','Planning van vloeren, keuken en andere vakmensen','Gewenste ingebruikname en contactpersoon op de werf'],
'appartementen':['Verdieping, lift en toegang tot de werkzone','Ruimtes en gemeenschappelijke delen binnen de opdracht','Contactpersoon voor het gebouw of de bewoners','Foto’s van ondergrond en bestaande inrichting'],
'kantoren-en-dokterspraktijken':['Indeling van werkruimtes, gangen en wachtzalen','Beschikbare werkmomenten en dagelijkse bezetting','Meubels en vaste onderdelen die beschermd moeten worden','Gewenste materiaalkeuze en aanspreekpunt voor planning'],
'lakwerk-deuren-maatmeubilair':['Aantal deuren, fronten en zichtbare meubeldelen','Bekend materiaal en bestaande lak- of verflagen','Foto’s van randen, beslag en beschadigingen','Gewenste kleur, glansgraad en afspraken over demontage'],
'gevels':['Overzicht van de gevel en detailfoto’s van de ondergrond','Toegankelijkheid en te beschermen ramen en aansluitingen','Bestaande lagen, beschadigingen en eerdere herstellingen','Gewenste uitstraling en beschikbare uitvoeringsperiode'],
'microcement-badkamers-douches':['Plan van douche, nissen, kranen en afvoer','Bestaande ondergrond en geplande voorbereidende werken','Afspraken met loodgieter en andere betrokken vakmensen','Kleurreferenties en gewenste eerste ingebruikname'],
'naadloze-vloeren':['Oppervlakte en indeling van de vloerzones','Bestaande ondergrond, voegen en zichtbare scheuren','Informatie over vloerverwarming indien aanwezig','Drempels, deurhoogtes en planning van andere werken'],
'keukens-werkbladen':['Materiaal en toestand van het bestaande werkblad','Details van randen, spoelbak, kookzone en spatwand','Onderdelen die vervangen of behouden worden','Gewenste kleur en afspraken over gebruik en onderhoud'],
'wanden-maatmeubilair':['Foto’s van wanden, nissen en meubeldelen','Bekend materiaal en de staat van de ondergrond','Materialen en kleuren die in het interieur behouden blijven','Overgangen, randen en oppervlakken die je samen wilt afwerken'],
'aqua-sensa':['De toepassing en het gebruik van de ruimte','De bestaande ondergrond en details van aansluitingen','Kleur- en textuurreferenties voor de gewenste sfeer','Eventuele vochtbelasting en de geplande voorbereidende werken']}
for s in services:
 s['localTitle']=local_titles[s['slug']];s['intake']=intakes[s['slug']];s['imageSrc']='/assets/recent/nabili-'+s['image']+'.webp';s['imageWidth'],s['imageHeight']=Image.open(dist/s['imageSrc'].lstrip('/')).size
 t=(dist/h/'diensten'/s['slug']/'index.html').read_text();match=re.search(r'<img\b(?=[^>]*src="'+re.escape(s['imageSrc'])+r'")[^>]*alt="([^"]*)"',t);s['imageAlt']=html.unescape(match.group(1)) if match else 'Uit het portfolio van '+brand
# Only the new local routes use the Worker. Other pages and assets retain static delivery.
config['main']='src/local-worker.mjs';config['assets']['binding']='ASSETS';config['assets']['run_worker_first']=[f'/{h}/gemeenten',f'/{h}/gemeenten/*',f'/{h}/regios/*','/sitemap-gemeenten.xml'];(root/'wrangler.jsonc').write_text(json.dumps(config,indent=2)+'\n')
for f in [dist/h/'regios/index.html',*[(dist/h/'regios'/p/'index.html') for p in regions]]:
 t=f.read_text()
 # The old province anchor entries become links to a standalone municipality page.
 for m in municipalities:
  old=f'/{h}/regios/{m["province"]}/#gemeente-{m["slug"]}'
  t=t.replace('href="'+old+'"','href="/'+h+'/gemeenten/'+m['slug']+'/"')
  marker=f'<summary>{html.escape(m["name"])}'
  if marker in t:
   # Keep provincial accordions, with an explicit municipality page and localized service destinations.
   pattern=r'(<details class="municipality-item" id="gemeente-'+re.escape(m['slug'])+r'".*?)(</details>)'
   def replace_details(match):
    block=match.group(1)
    for service in services:block=block.replace(f'/{h}/diensten/{service["slug"]}/',f'/{h}/gemeenten/{m["slug"]}/{service["slug"]}/')
    if 'Bekijk alle diensten in ' not in block:block+=f'<p><a href="/{h}/gemeenten/{m["slug"]}/">Bekijk alle diensten in {html.escape(m["name"])}</a></p>'
    return block+match.group(2)
   t=re.sub(pattern,replace_details,t,flags=re.S)
 if 'id="gemeenten-overzicht"' not in t:t=t.replace('</main>',f'<section id="gemeenten-overzicht"><h2>Een eigen pagina voor jouw gemeente</h2><p>Bekijk per gemeente het volledige aanbod en de uitleg per dienst.</p><a class="search-cta" href="/{h}/gemeenten/">Alle 285 gemeenten bekijken</a></section></main>')
 f.write_text(t)
# Remove old city URLs from the static sitemap, as they now permanently redirect.
ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'};tree=ET.parse(dist/'sitemap.xml');doc=tree.getroot();slugs={m['slug'] for m in municipalities}
for node in list(doc):
 loc=node.find('s:loc',ns)
 if loc is not None:
  parts=urlsplit(loc.text).path.strip('/').split('/')
  if len(parts)==3 and parts[:2]==[h,'regios'] and parts[2] in slugs and parts[2] not in regions:doc.remove(node)
ET.register_namespace('',ns['s']);ET.register_namespace('image','http://www.google.com/schemas/sitemap-image/1.1');ET.indent(tree);tree.write(dist/'sitemap.xml',encoding='utf-8',xml_declaration=True)
robots=(dist/'robots.txt').read_text();entry='Sitemap: '+base+'/sitemap-gemeenten.xml'
if entry not in robots:robots=robots.rstrip()+'\n'+entry+'\n'
(dist/'robots.txt').write_text(robots)
t=(dist/h/'diensten/index.html').read_text();before,rest=t.split('<main',1);_,after=rest.split('</main>',1)
after=after.replace('>Heel Vlaanderen</a>','>Heel Vlaanderen</a><a href="/'+h+'/gemeenten/">Alle gemeenten</a>')
business=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',t,re.S).group(1))['@graph'][0]
data=dict(house=h,brand=brand,base=base,services=services,municipalities=municipalities,regions=regions,beforeMain=before,afterMain=after,business=business)
(out/'local-data.mjs').write_text('export default '+json.dumps(data,ensure_ascii=False)+';\n')
print(h,'municipality pages',len(municipalities),'service pages',len(municipalities)*len(services))

cssfile=dist/'search-pages.css'
css=cssfile.read_text().split('/* Local service pages */')[0]
cssfile.write_text(css+'/* Local service pages */\n.local-checklist{padding-left:22px}.local-checklist li{margin:12px 0;line-height:1.6}.search-page #lokale-aanvraag{scroll-margin-top:130px}.search-cta{max-width:100%;overflow-wrap:anywhere}\n')

# Apply the shared homepage photography and visual style after generation.
import subprocess
subprocess.run(['node',str(root/'scripts/style-search-pages.mjs')],check=True)
