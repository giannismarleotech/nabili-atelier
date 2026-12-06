import json,re,html
from html.parser import HTMLParser
from PIL import Image
from pathlib import Path
E=html.escape
regions=json.loads((Path(__file__).resolve().parents[1]/'content/regions.json').read_text())
css='''
.search-page,.search-directory{max-width:1180px;margin:auto;padding:100px 5vw 70px}.search-page h1{font-size:clamp(2.4rem,5vw,4.7rem);line-height:1.08;max-width:960px}.search-page h2,.search-directory h2{font-size:clamp(1.7rem,3vw,2.6rem);line-height:1.2}.search-page p,.search-directory p{font-size:1.05rem;line-height:1.85;max-width:760px}.search-page .search-lead{font-size:1.2rem}.search-page section{margin:60px 0}.search-page figure{margin:40px 0}.search-page figure img{width:100%;height:min(55vw,540px);object-fit:cover;border-radius:26px}.search-page figcaption{font-size:.85rem;margin-top:12px}.search-crumbs{display:flex;flex-wrap:wrap;gap:12px;font-size:.9rem;margin:25px 0;color:#a9884c}.search-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 40px}.search-card{display:block;padding:28px 0;border-bottom:1px solid #aa874c55;text-decoration:none!important}.search-card strong{font-size:1.25rem}.search-card p{font-size:1rem;margin:10px 0}.search-card:hover strong{color:#ae8440}.search-page a,.search-directory a{text-underline-offset:5px}.search-page details{padding:22px 0;border-bottom:1px solid #aa874c55}.search-page summary{cursor:pointer;font-size:1.15rem;font-weight:600}.search-cta{display:inline-block;padding:15px 25px;border:1px solid #ad8b50;border-radius:30px;margin:12px 12px 12px 0;text-decoration:none!important}.search-cta:hover{box-shadow:0 0 25px #caa05a40}.search-footer-links{display:flex;flex-wrap:wrap;gap:20px;max-width:1180px;margin:0 auto;padding:24px 5vw;border-bottom:1px solid #aa874c44}.search-label{letter-spacing:.15em;text-transform:uppercase;font-size:.85rem!important;color:#9a753b}@media(max-width:650px){.search-grid{grid-template-columns:1fr}.search-page,.search-directory{padding:80px 6vw 45px}.search-page h1{font-size:2.5rem}.search-page section{margin:40px 0}}
'''
for house in ['atelier']:
 root=Path(__file__).resolve().parents[1];dist=root/'dist';base='https://nabili-'+house+'.be';brand='Nabili '+house.title();prefix='/'+house
 data=json.loads((root/'content/search-pages.json').read_text().replace('heel Oost-Vlaanderen','heel Vlaanderen'))
 (root/'content/search-pages.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 (root/'content/regions.json').write_text(json.dumps(regions,ensure_ascii=False,indent=2)+'\n')
 template=(dist/house/'expertise/index.html').read_text()
 template=re.sub(r'<link\b(?=[^>]*href="/search-pages.css")[^>]*>','',template)
 template=template.replace(' aria-current="page"','')
 class ImageParser(HTMLParser):
  def handle_starttag(self,tag,attrs):
   a=dict(attrs)
   if tag=='img' and '/assets/recent/' in a.get('src',''):image_alts[a['src']]=a.get('alt','')
 image_alts={};ImageParser().feed((dist/'index.html').read_text())
 def meta_summary(text):
  if len(text)<=180:return text
  sentences=re.split(r'(?<=[.!?])\s+',text)
  return sentences[0] if len(sentences[0])<=180 else text[:177].rsplit(' ',1)[0]+'…'
 def setmeta(t,attr,key,value):
  tag=f'<meta {attr}="{key}" content="{E(value,quote=True)}"/>'
  pattern=r'<meta\b(?=[^>]*'+attr+'="'+re.escape(key)+'")[^>]*>'
  return re.sub(pattern,lambda _:tag,t) if re.search(pattern,t) else t.replace('</head>',tag+'</head>')
 business=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',template,re.S).group(1))['@graph'][0]
 business['areaServed']={'@type':'AdministrativeArea','name':'Vlaanderen','addressCountry':'BE'}
 byslug={x['slug']:x for x in data};services=[x for x in data if x['kind']=='service'];guides=[x for x in data if x['kind']=='guide'];urls=[]
 def path(x):return prefix+('/diensten/' if x['kind']=='service' else '/advies/')+x['slug']+'/'
 def cards(items):return '<div class="search-grid">'+''.join('<a class="search-card" href="'+path(x)+'"><strong>'+E(x['title'])+'</strong><p>'+E(x['summary'])+'</p></a>' for x in items)+'</div>'
 regionlinks='<div class="search-grid">'+''.join(f'<a class="search-card" href="{prefix}/regios/{s}/"><strong>{E(n)}</strong><p>{E(c)}</p></a>' for s,n,c,t in regions)+'</div>'
 def render(route,title,description,body,kind='WebPage',picture=None):
  url=base+route; t=template
  t=re.sub(r'<title>.*?</title>','<title>'+E(title)+' | '+brand+'</title>',t,flags=re.S)
  for attr,key,val in [('name','description',meta_summary(description)),('property','og:title',title+' | '+brand),('property','og:description',meta_summary(description)),('property','og:url',url),('name','twitter:title',title+' | '+brand),('name','twitter:description',meta_summary(description))]:
   t=setmeta(t,attr,key,val)
  t=re.sub(r'<link\b(?=[^>]*rel="canonical")[^>]*>',f'<link rel="canonical" href="{url}"/>',t)
  crumbs=[{'@type':'ListItem','position':1,'name':brand,'item':base+'/'}]
  for segment,label in [('diensten','Diensten'),('advies','Advies'),('regios','Regio’s')]:
   if '/'+segment+'/' in route and route!=prefix+'/'+segment+'/':
    crumbs.append({'@type':'ListItem','position':2,'name':label,'item':base+prefix+'/'+segment+'/'})
  crumbs.append({'@type':'ListItem','position':len(crumbs)+1,'name':title,'item':url})
  if picture:
   for attr,key,val in [('property','og:image',base+picture),('property','og:image:alt',image_alts.get(picture,brand)),('name','twitter:image',base+picture)]:t=setmeta(t,attr,key,val)
  graph=[business,{'@type':'WebSite','@id':base+'/#website','url':base+'/','name':brand,'inLanguage':'nl-BE'}, {'@type':'WebPage','@id':url+'#webpagina','url':url,'name':title,'description':description,'inLanguage':'nl-BE','isPartOf':{'@id':base+'/#website'}}, {'@type':'BreadcrumbList','itemListElement':crumbs}]
  if kind=='Service':graph.append({'@type':'Service','name':title,'url':url,'description':description,'provider':{'@id':base+'/#bedrijf'},'areaServed':{'@type':'AdministrativeArea','name':'Vlaanderen'}})
  if kind=='Article':graph.append({'@type':'Article','headline':title,'mainEntityOfPage':url,'author':{'@type':'Organization','name':brand,'url':base+'/'},'publisher':{'@id':base+'/#bedrijf'},'image':base+picture if picture else business.get('image')})
  t=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False)+'</script>',t,flags=re.S)
  trail=''.join('<a href="'+E(c['item'].removeprefix(base))+'">'+E(c['name'])+'</a><span>/</span>' for c in crumbs[:-1])+'<span aria-current="page">'+E(title)+'</span>'
  main=f'<main id="main" class="search-page"><nav class="search-crumbs" aria-label="Broodkruimel">{trail}</nav><p class="search-label">Vakmanschap in Vlaanderen</p><h1>{E(title)}</h1><p class="search-lead">{E(description)}</p>'+body+f'<section><h2>Vertel ons over jouw project</h2><p>We werken vanuit Nevele in heel Vlaanderen. Bezorg ons de locatie, foto’s, afmetingen en je gewenste planning. Samen bespreken we de ondergrond, afwerking en uitvoering.</p><a class="search-cta" href="{prefix}/contact/">Bespreek jouw project</a><a href="tel:+32488435847">0488 43 58 47</a></section></main>'
  t=re.sub(r'<main\b.*?</main>',lambda _:main,t,flags=re.S)
  t=t.replace('</head>','<link rel="stylesheet" href="/search-pages.css"/></head>')
  target=dist/route.strip('/')/'index.html';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(t);urls.append(url)
 for d in data:
  picture=f'/assets/recent/nabili-{d["image"]}.webp'
  width,height=Image.open(dist/picture.lstrip('/')).size
  alt=image_alts.get(picture,'Afwerking uit het portfolio van '+brand)
  body=f'<figure><img src="{picture}" alt="{E(alt)}" width="{width}" height="{height}" fetchpriority="high"/><figcaption>{E(alt)} · {brand}.</figcaption></figure>'
  body+='<nav class="search-contents" aria-label="Op deze pagina"><strong>Op deze pagina</strong><ul>'+''.join(f'<li><a href="#onderdeel-{i}">{E(heading)}</a></li>' for i,(heading,_) in enumerate(d['sections'],1))+'</ul></nav>'
  body+=''.join(f'<section id="onderdeel-{i}"><h2>'+E(heading)+'</h2><p>'+E(p)+'</p></section>' for i,(heading,p) in enumerate(d['sections'],1))
  if d.get('checklist'):body+='<section class="search-checklist"><h2>Checklist voor jouw gesprek</h2><ul>'+''.join('<li>'+E(v)+'</li>' for v in d['checklist'])+'</ul></section>'
  body+=f'<p><a href="{prefix}/inspiratie/">Bekijk meer foto’s van het werk van {brand}</a></p>' 
  body+='<section><h2>Veelgestelde vragen</h2>'+''.join('<details><summary>'+E(q)+'</summary><p>'+E(a)+'</p></details>' for q,a in d['faq'])+'</section>'
  body+='<section><h2>Meer over jouw afwerking</h2>'+cards([byslug[s] for s in d['related'] if s in byslug])+'</section>'
  if d['sources']:body+='<section><h2>Productinformatie</h2>'+''.join(f'<p><a href="{E(u)}" target="_blank" rel="noopener">{E(l)}</a></p>' for l,u in d['sources'])+'</section>'
  body+=f'<section><h2>Beschikbaar in heel Vlaanderen</h2><p>Van onze uitvalsbasis in Nevele tot projecten in Oost-Vlaanderen, West-Vlaanderen, Antwerpen, Vlaams-Brabant en Limburg.</p><a href="{prefix}/regios/">Bekijk ons werkgebied</a></section>'
  render(path(d),d['title'],d['summary'],body,'Service' if d['kind']=='service' else 'Article',picture)
 render(prefix+'/diensten/','Onze diensten','Ontdek de afwerkingen van '+brand+' voor jouw woning of professionele ruimte in Vlaanderen.',cards(services))
 render(prefix+'/advies/','Advies voor jouw project','Praktische antwoorden over voorbereiding, materiaalkeuze en onderhoud. Bereid jouw gesprek met '+brand+' voor.',cards(guides))
 faqbody=''
 for d in data:
  faqbody+='<section><h2>'+E(d['title'])+'</h2>'+''.join('<details><summary>'+E(q)+'</summary><p>'+E(a)+'</p></details>' for q,a in d['faq'])+'<p><a href="'+path(d)+'">Lees meer over dit onderwerp</a></p></section>'
 render(prefix+'/veelgestelde-vragen/','Veelgestelde vragen over '+('spuitwerken' if house=='air' else 'microcement en Aqua Sensa'),'Antwoorden van '+brand+' over toepassingen, voorbereiding, materiaalkeuze en onderhoud. Bekijk de toelichting bij jouw vraag.',faqbody)
 offer='Spuitwerken' if house=='air' else 'Microcement en decoratieve afwerkingen'
 render(prefix+'/regios/',offer+' in heel Vlaanderen',brand+' werkt vanuit Nevele in heel Vlaanderen. Ontdek ons werkgebied en bespreek jouw project in een van de vijf Vlaamse provincies.',regionlinks)
 for slug,name,cities,para in regions:
  desc=f'{offer} in {name} door {brand}, vanuit Nevele. Ontdek de diensten en bereid jouw projectaanvraag voor.'
  body=f'<section><h2>Jouw project in {name}</h2><p>{E(para)}</p><p>Je kunt een aanvraag doen voor {E(cities)}. Ook voor een andere plaats in Vlaanderen kun je contact opnemen.</p></section><section><h2>Welke afwerking zoek je?</h2>'+cards(services)+'</section>'
  body+=f'<section><h2>Voorbereiding en materiaalkeuze</h2>'+cards(guides[:3])+f'</section><section><h2>Bereikbaarheid en planning</h2><p>Onze vestiging is in Nevele. We bespreken de bereikbaarheid van jouw locatie, de omvang van het werk en de beschikbare uitvoeringsperiode voordat we een planning vastleggen. Vermeld het volledige werfadres in je aanvraag.</p><a href="{prefix}/regios/">Alle regio’s bekijken</a></section>'
  render(prefix+'/regios/'+slug+'/',offer+' in '+name,desc,body)
 (dist/'search-pages.css').write_text(css+'.search-contents,.search-checklist{padding:24px;border:1px solid #aa874c55;border-radius:20px;margin:32px 0}.search-contents li,.search-checklist li{margin:12px 0;line-height:1.6}.search-contents ul,.search-checklist ul{padding-left:22px}.search-page section[id]{scroll-margin-top:130px}')
 footer=f'<nav class="search-footer-links" aria-label="Diensten, advies en werkgebied"><a href="{prefix}/diensten/">Alle diensten</a><a href="{prefix}/advies/">Advies</a><a href="{prefix}/veelgestelde-vragen/">Veelgestelde vragen</a><a href="{prefix}/regios/">Heel Vlaanderen</a></nav>'
 for f in dist.rglob('*.html'):
  t=f.read_text()
  if '<footer' not in t:continue
  if 'search-footer-links' in t:t=re.sub(r'<nav class="search-footer-links".*?</nav>',lambda _:footer,t,flags=re.S)
  else:t=t.replace('<footer',footer+'<footer',1)
  if '/search-pages.css' not in t:t=t.replace('</head>','<link rel="stylesheet" href="/search-pages.css"/></head>')
  if f in [dist/'index.html',dist/house/'index.html',dist/house/'expertise/index.html']:
   t=re.sub(r'<section class="search-directory".*?</section>','',t,flags=re.S)
   t=t.replace('</main>',f'<section class="search-directory"><p class="search-label">Verdiep je in de mogelijkheden</p><h2>Een afwerking voor jouw project</h2>'+cards(services)+f'<p><a href="{prefix}/advies/">Lees ons advies</a> · <a href="{prefix}/regios/">Ons werkgebied in heel Vlaanderen</a></p></section></main>')
  def upd(m):
   obj=json.loads(m.group(1))
   for n in obj.get('@graph',[]):
    if n.get('@id')==base+'/#bedrijf':n['areaServed']=business['areaServed']
   return '<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False)+'</script>'
  t=re.sub(r'<script type="application/ld\+json">(.*?)</script>',upd,t,flags=re.S)
  f.write_text(t)
  source=root/f.relative_to(dist)
  if source.exists() and source.is_file():source.write_text(t)
 old=re.findall(r'<loc>(.*?)</loc>',(dist/'sitemap.xml').read_text()); allurls=sorted(set(old+urls))
 (dist/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+u+'</loc></url>\n' for u in allurls)+'</urlset>\n')
 if (root/'sitemap.xml').exists():(root/'sitemap.xml').write_text((dist/'sitemap.xml').read_text())
 print(house,len(urls),'generated search pages')

# Apply the shared homepage photography and visual style after generation.
import subprocess
subprocess.run(['node',str(root/'scripts/style-search-pages.mjs')],check=True)
