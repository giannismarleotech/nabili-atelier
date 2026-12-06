import json,re,html
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1];config=json.loads((root/'wrangler.jsonc').read_text());house=config['name'].removeprefix('nabili-');base='https://nabili-'+house+'.be';brand='Nabili '+house.title();dist=root/'dist'
def meta(t,attr,key,value):
 pattern=r'<meta\b(?=[^>]*'+attr+'="'+re.escape(key)+'")[^>]*>';tag=f'<meta {attr}="{key}" content="{html.escape(value,quote=True)}"/>'
 return re.sub(pattern,lambda _:tag,t) if re.search(pattern,t) else t.replace('</head>',tag+'</head>')
class Head(HTMLParser):
 def __init__(self):super().__init__();self.canonical='';self.description='';self.images=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='link' and a.get('rel')=='canonical':self.canonical=a.get('href','')
  if tag=='meta' and a.get('name')=='description':self.description=a.get('content','')
  if tag=='img' and a.get('src','').startswith('/assets/') and not any(k in a.get('src','') for k in ['logo','brand']):self.images.append(a['src'])
for f in dist.rglob('*.html'):
 if f.name=='404.html':continue
 t=f.read_text();t=t.replace(f'href="/{house}/"','href="/"')
 if f in [dist/'index.html',dist/house/'index.html']:
  title='Airless spuitwerken in Vlaanderen | Nabili Air' if house=='air' else 'Microcement & Aqua Sensa in Vlaanderen | Nabili Atelier'
  description=('Nabili Air uit Nevele verzorgt airless spuitwerk van muren en plafonds, gevels en lakwerk van deuren en maatmeubilair in heel Vlaanderen.' if house=='air' else 'Nabili Atelier uit Nevele brengt microcement en Aqua Sensa aan in badkamers, op vloeren, wanden en werkbladen. Ontdek de mogelijkheden in heel Vlaanderen.')
  t=re.sub(r'<title>.*?</title>','<title>'+html.escape(title)+'</title>',t,flags=re.S);t=meta(t,'name','description',description)
 p=Head();p.feed(t)
 if not p.canonical:continue
 title=html.unescape(re.search(r'<title>(.*?)</title>',t,re.S).group(1))
 for attr,key,val in [('property','og:title',title),('property','og:description',p.description),('property','og:url',p.canonical),('name','twitter:title',title),('name','twitter:description',p.description)]:t=meta(t,attr,key,val)
 def update(m):
  obj=json.loads(m.group(1))
  for n in obj.get('@graph',[]):
   if n.get('@type')=='WebPage':n.update(name=title,description=p.description,url=p.canonical,inLanguage='nl-BE')
   if n.get('@type')=='WebSite':n['publisher']={'@id':base+'/#bedrijf'}
  return '<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False)+'</script>'
 t=re.sub(r'<script type="application/ld\+json">(.*?)</script>',update,t,flags=re.S)
 # Link existing visual service previews directly to their detailed destinations.
 if f in [dist/'index.html',dist/house/'index.html',dist/house/'expertise/index.html']:
  mapping=({'Meer over muren &amp; plafonds':'muren-en-plafonds','Meer over gevels &amp; grote oppervlakken':'gevels'} if house=='air' else {})
  for label,slug in mapping.items():t=re.sub(r'(<a\b[^>]*href=")/'+house+'/expertise/("[^>]*>'+label+'</a>)',r'\g<1>/'+house+'/diensten/'+slug+r'/\g<2>',t)
 f.write_text(t)
 source=root/f.relative_to(dist)
 if source.exists() and source.is_file():source.write_text(t)
# Include real portfolio images on each indexed page in the sitemap.
ns='http://www.sitemaps.org/schemas/sitemap/0.9';im='http://www.google.com/schemas/sitemap-image/1.1'
ET.register_namespace('',ns);ET.register_namespace('image',im)
old=ET.parse(dist/'sitemap.xml');urls=[n.text for n in old.findall('.//{'+ns+'}loc')];doc=ET.Element('{'+ns+'}urlset')
for url in sorted(set(urls)):
 path=urlsplit(url).path;f=dist/path.strip('/')/'index.html' if path!='/' else dist/'index.html';p=Head();p.feed(f.read_text())
 u=ET.SubElement(doc,'{'+ns+'}url');ET.SubElement(u,'{'+ns+'}loc').text=url
 for src in dict.fromkeys(p.images):
  if (dist/src.lstrip('/')).exists():ET.SubElement(ET.SubElement(u,'{'+im+'}image'),'{'+im+'}loc').text=base+src
ET.indent(doc);ET.ElementTree(doc).write(dist/'sitemap.xml',encoding='utf-8',xml_declaration=True)
if (root/'sitemap.xml').exists():(root/'sitemap.xml').write_bytes((dist/'sitemap.xml').read_bytes())
# A branded real 404 response helps visitors recover without indexing a false page.
t=(dist/house/'diensten/index.html').read_text();t=re.sub(r'<main\b.*?</main>',f'<main id="main" class="search-page"><p class="search-label">{brand}</p><h1>Deze pagina is niet gevonden</h1><p>Misschien is de link verouderd of staat er een fout in het adres. Ontdek hieronder onze afwerkingen of neem rechtstreeks contact op.</p><a class="search-cta" href="/{house}/diensten/">Bekijk onze diensten</a><a class="search-cta" href="/{house}/contact/">Contact met Nabili</a></main>',t,flags=re.S)
t=re.sub(r'<script type="application/ld\+json">.*?</script>','',t,flags=re.S);t=re.sub(r'<link\b(?=[^>]*rel="canonical")[^>]*>','',t);t=re.sub(r'<title>.*?</title>','<title>Pagina niet gevonden | '+brand+'</title>',t);t=meta(t,'name','robots','noindex,follow');t=meta(t,'property','og:title','Pagina niet gevonden | '+brand);t=meta(t,'name','twitter:title','Pagina niet gevonden | '+brand);t=re.sub(r'<meta\b(?=[^>]*property="og:url")[^>]*>','',t);t=meta(t,'name','description','Bekijk de diensten van '+brand+' of neem contact op.');(dist/'404.html').write_text(t)
config['assets']['not_found_handling']='404-page';(root/'wrangler.jsonc').write_text(json.dumps(config,indent=2)+'\n')
print(house,'sitemap',len(urls),'pages')
