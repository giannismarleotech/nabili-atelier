import json,re,html
from pathlib import Path
E=html.escape
regions=[
('oost-vlaanderen','Oost-Vlaanderen','Gent, Deinze, Aalter, Eeklo, Aalst, Dendermonde, Lokeren, Sint-Niklaas, Oudenaarde en Ronse','Onze uitvalsbasis ligt in Nevele. Voor een project in Oost-Vlaanderen bespreken we eerst de ruimtes, de bestaande ondergrond en de gewenste uitvoeringsperiode. Bij werken in meerdere fasen helpt een overzicht per verdieping om de bezoeken en uitvoering op elkaar af te stemmen.'),
('west-vlaanderen','West-Vlaanderen','Brugge, Kortrijk, Roeselare, Oostende, Waregem, Tielt, Ieper en Knokke-Heist','Ook projecten in West-Vlaanderen kunnen bij Nabili worden aangevraagd. Gaat het om een tweede verblijf of een woning die tijdelijk leegstaat? Vermeld wie toegang kan geven, wanneer de ruimte beschikbaar is en wanneer ze opnieuw gebruikt moet worden. Zo kunnen voorbereiding, uitvoering en oplevering samen besproken worden.'),
('antwerpen','Antwerpen','Antwerpen, Mechelen, Turnhout, Lier, Herentals, Geel, Mol en Brasschaat','Voor projecten in de provincie Antwerpen stemmen we de verplaatsing en uitvoering af op de omvang van het werk. Bij een kantoor of een appartementsgebouw ontvangen we graag de contactgegevens van de verantwoordelijke voor toegang en planning. Een plattegrond met de werkzones maakt een eerste bespreking concreter.'),
('vlaams-brabant','Vlaams-Brabant','Leuven, Vilvoorde, Zaventem, Halle, Tienen, Diest, Aarschot en Asse','Bij projecten in Vlaams-Brabant helpt een gebundelde aanvraag om de voorbereiding efficiënt te organiseren. Deel foto’s van de huidige toestand, plannen en de volgorde van andere werken. Voor een woning die tijdens de renovatie bewoond blijft bespreken we welke ruimtes op welk moment beschikbaar kunnen zijn.'),
('limburg','Limburg','Hasselt, Genk, Sint-Truiden, Beringen, Lommel, Maasmechelen en Tongeren-Borgloon','Voor een project in Limburg bekijken we de volledige opdracht en de gewenste timing samen. Vermeld naast de afmetingen ook de staat van de ondergrond en welke werkzaamheden nog voorafgaan aan de afwerking. Door de verschillende ruimtes in één aanvraag op te nemen kunnen we de uitvoering als geheel beoordelen.'),
('nevele','Nevele','Nevele, Vosselare, Landegem, Hansbeke, Merendree en Poesele','Nabili is gevestigd aan Vosselaredorp 78A in Nevele. Vanuit deze uitvalsbasis bespreken we zowel een afzonderlijke ruimte als een groter interieurproject. Stuur vooraf foto’s van het geheel én details van aansluitingen. Voor een afspraak neem je eerst contact op, zodat we voldoende tijd voor jouw project kunnen voorzien.'),
('deinze','Deinze','Deinze, Nevele, Petegem-aan-de-Leie, Astene en Bachte-Maria-Leerne','Bij een project in Deinze kan de afwerking van verschillende ruimtes in één geheel worden bekeken. Denk aan de overgang tussen leefruimte, keuken en gang. Vermeld welke delen je samen wilt laten uitvoeren en welke al afgewerkt zijn. Zo kunnen kleur, werkvolgorde en bescherming van de bestaande inrichting vooraf worden besproken.'),
('gent','Gent','Gent, Mariakerke, Wondelgem, Drongen, Sint-Amandsberg en Gentbrugge','Voor een werf in Gent is duidelijke informatie over de toegang nuttig. Vermeld de verdieping, de beschikbaarheid van een lift en de mogelijkheid om materiaal te lossen. Bij een appartement stemmen we ook de bescherming van gemeenschappelijke delen af. Die praktische gegevens bespreken we samen met de afwerking van de ruimtes.'),
('aalter','Aalter','Aalter, Bellem, Lotenhulle, Poeke, Knesselare en Ursel','Plan je werken in Aalter terwijl andere vakmensen nog aan het werk zijn? Deel de voorziene volgorde van de werf en geef aan wanneer de ondergrond klaar is voor beoordeling. Voor nieuwbouw en renovatie bespreken we welke onderdelen eerst moeten worden afgerond en hoe de gekozen afwerking aansluit op ramen, vloeren en vast meubilair.'),
('zulte','Zulte','Zulte, Olsene en Machelen','Bij een renovatie in Zulte ontvangen we graag zowel overzichtsfoto’s als detailbeelden van de bestaande afwerking. Geef aan welke delen behouden blijven. Vooral bij een gedeeltelijke vernieuwing zijn de overgang naar aangrenzende ruimtes en de bescherming van bestaande vloeren belangrijk om vooraf te bespreken.'),
('sint-martens-latem','Sint-Martens-Latem','Sint-Martens-Latem en Deurle','Voor een interieurproject in Sint-Martens-Latem bespreken we de afwerking in samenhang met het aanwezige licht en de gekozen materialen. Bezorg foto’s bij daglicht en vermeld de tinten van vloer, keuken en vast meubilair. Een referentiebeeld is een vertrekpunt om de gewenste sfeer en het haalbare resultaat te bespreken.'),
('nazareth-de-pinte','Nazareth-De Pinte','Nazareth, De Pinte, Eke en Zevergem','Voor projecten in Nazareth-De Pinte maakt een overzicht per ruimte de aanvraag duidelijk. Noteer welke kamers beschikbaar zijn, welke meubels vast staan en of de woning bewoond blijft tijdens de werken. We bespreken hoe de uitvoering kan aansluiten op het dagelijkse gebruik en welke voorbereiding vooraf nodig is.'),
('lievegem','Lievegem','Lovendegem, Waarschoot en Zomergem','Bij een project in Lievegem bekijken we eerst of het om een nieuwe of bestaande ondergrond gaat. Foto’s van scheuren, oude lagen en aansluitingen helpen om de juiste vervolgvragen te stellen. De definitieve voorbereiding wordt op de werkelijke toestand afgestemd. Vermeld ook welke herstellingen of andere werken nog gepland zijn.'),
('evergem','Evergem','Evergem, Sleidinge, Ertvelde en Kluizen','Wil je in Evergem een werkruimte of woning laten afwerken? Geef aan wanneer de ruimtes in gebruik zijn en welke delen tijdelijk vrijgemaakt kunnen worden. Bij een professionele omgeving bespreken we ook de contactpersoon op de locatie en de toegang buiten de normale gebruiksmomenten, voor zover die voor het project mogelijk is.'),
('maldegem','Maldegem','Maldegem, Adegem en Middelburg','Bij een project in Maldegem helpt een duidelijke keuze van de werkzones om de opdracht af te bakenen. Bezorg de afmetingen per ruimte en geef aan of ook deuren, nissen of vaste kasten deel uitmaken van de aanvraag. We bekijken de gewenste samenhang en bespreken welke onderdelen afzonderlijke voorbereiding vragen.'),
('eeklo','Eeklo','Eeklo en het Meetjesland','Voor een project in Eeklo kun je de aanvraag voorbereiden met een korte fotoreeks van de volledige ruimte. Voeg daarna details toe van raamranden, hoeken en bestaande beschadigingen. Vermeld de gewenste sfeer en het gebruik van de ruimte. Zo kunnen we materiaalkeuze en praktische uitvoering tijdens het eerste overleg gericht bespreken.')]
css='''
.search-page,.search-directory{max-width:1180px;margin:auto;padding:100px 5vw 70px}.search-page h1{font-size:clamp(2.4rem,5vw,4.7rem);line-height:1.08;max-width:960px}.search-page h2,.search-directory h2{font-size:clamp(1.7rem,3vw,2.6rem);line-height:1.2}.search-page p,.search-directory p{font-size:1.05rem;line-height:1.85;max-width:760px}.search-page .search-lead{font-size:1.2rem}.search-page section{margin:60px 0}.search-page figure{margin:40px 0}.search-page figure img{width:100%;height:min(55vw,540px);object-fit:cover;border-radius:26px}.search-page figcaption{font-size:.85rem;margin-top:12px}.search-crumbs{display:flex;flex-wrap:wrap;gap:12px;font-size:.9rem;margin:25px 0;color:#a9884c}.search-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 40px}.search-card{display:block;padding:28px 0;border-bottom:1px solid #aa874c55;text-decoration:none!important}.search-card strong{font-size:1.25rem}.search-card p{font-size:1rem;margin:10px 0}.search-card:hover strong{color:#ae8440}.search-page a,.search-directory a{text-underline-offset:5px}.search-page details{padding:22px 0;border-bottom:1px solid #aa874c55}.search-page summary{cursor:pointer;font-size:1.15rem;font-weight:600}.search-cta{display:inline-block;padding:15px 25px;border:1px solid #ad8b50;border-radius:30px;margin:12px 12px 12px 0;text-decoration:none!important}.search-cta:hover{box-shadow:0 0 25px #caa05a40}.search-footer-links{display:flex;flex-wrap:wrap;gap:20px;max-width:1180px;margin:0 auto;padding:24px 5vw;border-bottom:1px solid #aa874c44}.search-label{letter-spacing:.15em;text-transform:uppercase;font-size:.85rem!important;color:#9a753b}@media(max-width:650px){.search-grid{grid-template-columns:1fr}.search-page,.search-directory{padding:80px 6vw 45px}.search-page h1{font-size:2.5rem}.search-page section{margin:40px 0}}
'''
for house in ['atelier']:
 root=Path(__file__).resolve().parents[1];dist=root/'dist';base='https://nabili-'+house+'.be';brand='Nabili '+house.title();prefix='/'+house
 data=json.loads((root/'content/search-pages.json').read_text().replace('heel Oost-Vlaanderen','heel Vlaanderen'))
 (root/'content/search-pages.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 (root/'content/regions.json').write_text(json.dumps(regions,ensure_ascii=False,indent=2)+'\n')
 template=(dist/house/'expertise/index.html').read_text()
 business=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',template,re.S).group(1))['@graph'][0]
 business['areaServed']={'@type':'AdministrativeArea','name':'Vlaanderen','addressCountry':'BE'}
 byslug={x['slug']:x for x in data};services=[x for x in data if x['kind']=='service'];guides=[x for x in data if x['kind']=='guide'];urls=[]
 def path(x):return prefix+('/diensten/' if x['kind']=='service' else '/advies/')+x['slug']+'/'
 def cards(items):return '<div class="search-grid">'+''.join('<a class="search-card" href="'+path(x)+'"><strong>'+E(x['title'])+'</strong><p>'+E(x['summary'])+'</p></a>' for x in items)+'</div>'
 regionlinks='<div class="search-grid">'+''.join(f'<a class="search-card" href="{prefix}/regios/{s}/"><strong>{E(n)}</strong><p>{E(c)}</p></a>' for s,n,c,t in regions)+'</div>'
 def render(route,title,description,body,kind='WebPage'):
  url=base+route; t=template
  t=re.sub(r'<title>.*?</title>','<title>'+E(title)+' | '+brand+'</title>',t,flags=re.S)
  for attr,key,val in [('name','description',description[:220]),('property','og:title',title+' | '+brand),('property','og:description',description[:220]),('property','og:url',url),('name','twitter:title',title+' | '+brand),('name','twitter:description',description[:220])]:
   t=re.sub(r'<meta\b(?=[^>]*'+attr+'="'+key+'")[^>]*>',f'<meta {attr}="{key}" content="{E(val,quote=True)}"/>',t)
  t=re.sub(r'<link\b(?=[^>]*rel="canonical")[^>]*>',f'<link rel="canonical" href="{url}"/>',t)
  graph=[business,{'@type':'WebSite','@id':base+'/#website','url':base+'/','name':brand,'inLanguage':'nl-BE'}, {'@type':'WebPage','@id':url+'#webpagina','url':url,'name':title,'description':description,'inLanguage':'nl-BE','isPartOf':{'@id':base+'/#website'}}, {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':brand,'item':base+'/'},{'@type':'ListItem','position':2,'name':title,'item':url}]}]
  if kind=='Service':graph.append({'@type':'Service','name':title,'url':url,'description':description,'provider':{'@id':base+'/#bedrijf'},'areaServed':{'@type':'AdministrativeArea','name':'Vlaanderen'}})
  if kind=='Article':graph.append({'@type':'Article','headline':title,'mainEntityOfPage':url,'author':{'@type':'Organization','name':brand,'url':base+'/'},'publisher':{'@id':base+'/#bedrijf'}})
  t=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False)+'</script>',t,flags=re.S)
  main=f'<main id="main" class="search-page"><nav class="search-crumbs" aria-label="Broodkruimel"><a href="/">{brand}</a><span>/</span><span>{E(title)}</span></nav><p class="search-label">Vakmanschap in Vlaanderen</p><h1>{E(title)}</h1><p class="search-lead">{E(description)}</p>'+body+f'<section><h2>Vertel ons over jouw project</h2><p>We werken vanuit Nevele in heel Vlaanderen. Bezorg ons de locatie, foto’s, afmetingen en je gewenste planning. Samen bespreken we de ondergrond, afwerking en uitvoering.</p><a class="search-cta" href="{prefix}/contact/">Bespreek jouw project</a><a href="tel:+32488435847">0488 43 58 47</a></section></main>'
  t=re.sub(r'<main\b.*?</main>',lambda _:main,t,flags=re.S)
  t=t.replace('</head>','<link rel="stylesheet" href="/search-pages.css"/></head>')
  target=dist/route.strip('/')/'index.html';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(t);urls.append(url)
 for d in data:
  body=f'<figure><img src="/assets/recent/nabili-{d["image"]}.webp" alt="Afwerking uit het portfolio van {brand}" width="1200" height="800" fetchpriority="high"/><figcaption>Uit het portfolio van {brand}.</figcaption></figure>'
  body+=''.join('<section><h2>'+E(h)+'</h2><p>'+E(p)+'</p></section>' for h,p in d['sections'])
  body+='<section><h2>Veelgestelde vragen</h2>'+''.join('<details><summary>'+E(q)+'</summary><p>'+E(a)+'</p></details>' for q,a in d['faq'])+'</section>'
  body+='<section><h2>Meer over jouw afwerking</h2>'+cards([byslug[s] for s in d['related'] if s in byslug])+'</section>'
  if d['sources']:body+='<section><h2>Productinformatie</h2>'+''.join(f'<p><a href="{E(u)}" target="_blank" rel="noopener">{E(l)}</a></p>' for l,u in d['sources'])+'</section>'
  body+=f'<section><h2>Beschikbaar in heel Vlaanderen</h2><p>Van onze uitvalsbasis in Nevele tot projecten in Oost-Vlaanderen, West-Vlaanderen, Antwerpen, Vlaams-Brabant en Limburg.</p><a href="{prefix}/regios/">Bekijk ons werkgebied</a></section>'
  render(path(d),d['title'],d['summary'],body,'Service' if d['kind']=='service' else 'Article')
 render(prefix+'/diensten/','Onze diensten','Ontdek de afwerkingen van '+brand+' voor jouw woning of professionele ruimte in Vlaanderen.',cards(services))
 render(prefix+'/advies/','Advies voor jouw project','Praktische antwoorden over voorbereiding, materiaalkeuze en onderhoud. Bereid jouw gesprek met '+brand+' voor.',cards(guides))
 offer='Spuitwerken' if house=='air' else 'Microcement en decoratieve afwerkingen'
 render(prefix+'/regios/',offer+' in heel Vlaanderen',brand+' werkt vanuit Nevele in heel Vlaanderen. Ontdek ons werkgebied en bespreek jouw project in een van de vijf Vlaamse provincies.',regionlinks)
 for slug,name,cities,para in regions:
  desc=f'{offer} in {name} door {brand}, vanuit Nevele. Ontdek de diensten en bereid jouw projectaanvraag voor.'
  body=f'<section><h2>Jouw project in {name}</h2><p>{E(para)}</p><p>Je kunt een aanvraag doen voor {E(cities)}. Ook voor een andere plaats in Vlaanderen kun je contact opnemen.</p></section><section><h2>Welke afwerking zoek je?</h2>'+cards(services)+'</section>'
  body+=f'<section><h2>Voorbereiding en materiaalkeuze</h2>'+cards(guides)+f'</section><section><h2>Bereikbaarheid en planning</h2><p>Onze vestiging is in Nevele. We bespreken de bereikbaarheid van jouw locatie, de omvang van het werk en de beschikbare uitvoeringsperiode voordat we een planning vastleggen. Vermeld het volledige werfadres in je aanvraag.</p><a href="{prefix}/regios/">Alle regio’s bekijken</a></section>'
  render(prefix+'/regios/'+slug+'/',offer+' in '+name,desc,body)
 (dist/'search-pages.css').write_text(css)
 footer=f'<nav class="search-footer-links" aria-label="Diensten, advies en werkgebied"><a href="{prefix}/diensten/">Alle diensten</a><a href="{prefix}/advies/">Advies</a><a href="{prefix}/regios/">Heel Vlaanderen</a></nav>'
 for f in dist.rglob('*.html'):
  t=f.read_text()
  if '<footer' not in t:continue
  if 'search-footer-links' not in t:t=t.replace('<footer',footer+'<footer',1)
  if '/search-pages.css' not in t:t=t.replace('</head>','<link rel="stylesheet" href="/search-pages.css"/></head>')
  if f in [dist/'index.html',dist/house/'index.html',dist/house/'expertise/index.html'] and 'class="search-directory"' not in t:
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
 print(house,len(urls),'new pages')
