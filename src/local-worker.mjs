import {enhance} from './search-visuals.mjs';
import data from './local-data.mjs';
const {house,brand,base,services,municipalities,regions,beforeMain,afterMain,business}=data;
const root=`/${house}/gemeenten/`;
const byMunicipality=new Map(municipalities.map(m=>[m.slug,m]));
const byService=new Map(services.map(s=>[s.slug,s]));
const escape=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const json=value=>JSON.stringify(value).replace(/</g,'\\u003c');
const cityPath=m=>`${root}${m.slug}/`;
const servicePath=(m,s)=>`${cityPath(m)}${s.slug}/`;
const corePath=s=>`/${house}/diensten/${s.slug}/`;
const provinceName=slug=>({'antwerpen':'Antwerpen','limburg':'Limburg','oost-vlaanderen':'Oost-Vlaanderen','vlaams-brabant':'Vlaams-Brabant','west-vlaanderen':'West-Vlaanderen'}[slug]);
const offering=house==='air'?'Spuitwerken':'Microcement en decoratieve afwerkingen';
const cards=(m)=>'<div class="search-grid">'+services.map(s=>`<a class="search-card" href="${servicePath(m,s)}"><strong>${escape(s.localTitle)} in ${escape(m.name)}</strong><p>${escape(s.summary)}</p></a>`).join('')+'</div>';
const enquiry=(m,s)=>{
 const subject=`${s?s.localTitle:offering} in ${m.name}`;
 const body=`Beste Nabili,\n\nIk wil graag ${s?s.localTitle.toLowerCase():'een afwerking'} bespreken voor een project in ${m.name}.\n\nWerfadres:\nSoort ruimte en oppervlakte:\nBestaande ondergrond:\nGewenste planning:\nMijn telefoonnummer:\n\nMet vriendelijke groeten,`;
 return `mailto:info@nabili.be?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
};
function contact(m,s){return `<section class="local-contact"><h2>Bespreek jouw ${s?'afwerking':'project'} in ${escape(m.name)}</h2><p>Bezorg ons het werfadres, foto’s en je gewenste planning. Vanuit Nevele bespreken we de voorbereiding en uitvoering op jouw locatie.</p><a class="search-cta" href="${escape(enquiry(m,s))}">Mail over jouw project in ${escape(m.name)}</a><a class="search-cta" href="tel:+32488435847">Bel 0488 43 58 47</a><p><a href="/${house}/contact/">Alle contactgegevens</a></p></section>`;}
function practical(m,s){
 const checks=s?s.intake:['Het volledige werfadres en de gewenste afwerking','Foto’s van de ruimte en bestaande ondergrond','Afmetingen en bereikbaarheid van de werkzone','De gewenste uitvoeringsperiode'];
 return `<section><h2>Een aanvraag voor ${escape(m.name)} voorbereiden</h2><p>${brand} is gevestigd in Nevele en neemt aanvragen aan in ${escape(m.name)}, in de provincie ${escape(provinceName(m.province))}. We spreken de uitvoering op het werfadres af. De planning hangt samen met de omvang van het werk, de voorbereiding en de beschikbare periode.</p><ul class="local-checklist">${checks.map(x=>`<li>${escape(x)}</li>`).join('')}</ul><p>${escape(regions[m.province]||'Geef ook aan wie toegang geeft en welke andere werkzaamheden nog gepland zijn.')}</p></section>`;
}
function relatedCities(m){
 const same=municipalities.filter(x=>x.province===m.province&&x.slug!==m.slug);const i=municipalities.filter(x=>x.province===m.province).findIndex(x=>x.slug===m.slug);const picks=Array.from({length:Math.min(4,same.length)},(_,j)=>same[(i+j)%same.length]);
 return `<section><h2>Meer plaatsen in ${escape(provinceName(m.province))}</h2><p>${picks.map(x=>`<a href="${cityPath(x)}">${escape(x.name)}</a>`).join(' · ')}</p><p><a href="${root}">Alle Vlaamse gemeenten</a> · <a href="/${house}/regios/${m.province}/">Het werkgebied in ${escape(provinceName(m.province))}</a></p></section>`;
}
function render(m,s){
 const route=m?(s?servicePath(m,s):cityPath(m)):root;
 const title=m?`${s?s.localTitle:offering} in ${m.name}`:`${offering} in alle Vlaamse gemeenten`;
 const description=m?(s?`${s.localTitle} in ${m.name} door ${brand} uit Nevele. Lees over de toepassing, voorbereiding en uitvoering en bespreek jouw project.`:`${brand} werkt vanuit Nevele voor projecten in ${m.name}. Ontdek alle diensten en bespreek de afwerking, voorbereiding en planning voor jouw locatie.`):`Vind ${brand} voor jouw gemeente. Bekijk het aanbod voor alle 285 Vlaamse gemeenten en ga rechtstreeks naar de dienst die bij jouw project past.`;
 let crumbs=[{name:brand,url:'/'},{name:'Gemeenten',url:root}];if(m)crumbs.push({name:m.name,url:cityPath(m)});if(s)crumbs.push({name:s.localTitle,url:route});
 let content='';
 if(!m){
  content='<section class="municipality-directory"><h2>Zoek je gemeente</h2><p>Onze uitvalsbasis is Nevele. We bedienen heel Vlaanderen, met projectafspraken op locatie. Kies je gemeente en vervolgens je dienst.</p><label for="gemeente-zoek">Naam van je gemeente</label><input id="gemeente-zoek" type="search" placeholder="Bijvoorbeeld Gent, Brugge of Hasselt" autocomplete="off"/><p class="municipality-count" aria-live="polite"></p>';
  for(const province of Object.keys(regions))content+=`<section><h2>${escape(provinceName(province))}</h2><div class="municipality-links">${municipalities.filter(x=>x.province===province).map(x=>`<a class="municipality-item" data-name="${escape(x.name)}" href="${cityPath(x)}">${escape(x.name)}</a>`).join('')}</div></section>`;
  content+='</section>';
 }else if(!s){
  content=`<p class="search-label">Uitvalsbasis Nevele · werkgebied ${escape(m.name)}</p><section><h2>Welke afwerking zoek je in ${escape(m.name)}?</h2>${cards(m)}</section>${practical(m)}<section><h2>Van de eerste vraag tot de uitvoering</h2><p>Begin met de ruimtes die je wilt laten afwerken. Op de dienstenpagina’s voor ${escape(m.name)} vind je uitleg over de toepassing en de gegevens die we nodig hebben om jouw vraag te bespreken. De ondergrond en de gewenste uitstraling worden samen beoordeeld. Daarna stemmen we af wat vóór de uitvoering klaar moet zijn en welke afspraken gelden voor oplevering en onderhoud.</p><p><a href="/${house}/werkwijze/">Lees de werkwijze van ${brand}</a> · <a href="/${house}/inspiratie/">Bekijk het Nabili-portfolio</a></p></section><section><h2>Veelgestelde vragen voor ${escape(m.name)}</h2><details><summary>Is Nabili gevestigd in ${escape(m.name)}?</summary><p>Onze uitvalsbasis is Vosselaredorp 78A in Nevele (Deinze). ${escape(m.name)} maakt deel uit van ons werkgebied in heel Vlaanderen. Deze pagina beschrijft het aanbod op jouw locatie.</p></details><details><summary>Hoe vraag ik advies voor mijn project?</summary><p>Mail de gewenste dienst, het werfadres, foto’s en je planning. Geef aan welke ruimtes je wilt aanpakken. We bespreken de verdere beoordeling en mogelijke uitvoering.</p></details></section>${contact(m)}${relatedCities(m)}`;
 }else{
  content=`<p class="search-label">Uitvalsbasis Nevele · uitvoering op jouw locatie</p><p>${escape(s.summary)}</p><a class="search-cta" href="${escape(enquiry(m,s))}">Bespreek ${escape(s.localTitle.toLowerCase())} in ${escape(m.name)}</a><figure><img src="${s.imageSrc}" alt="${escape(s.imageAlt)}" width="${s.imageWidth}" height="${s.imageHeight}" fetchpriority="high"/><figcaption>${escape(s.imageAlt)} · voorbeeld van de afwerking uit het Nabili-portfolio.</figcaption></figure>`;
  content+='<nav class="search-contents" aria-label="Op deze pagina"><strong>Op deze pagina</strong><ul>'+s.sections.map(([head],i)=>`<li><a href="#onderdeel-${i+1}">${escape(head)}</a></li>`).join('')+`<li><a href="#lokale-aanvraag">Jouw aanvraag in ${escape(m.name)}</a></li></ul></nav>`;
  content+=s.sections.map(([head,text],i)=>`<section id="onderdeel-${i+1}"><h2>${escape(head)}</h2><p>${escape(text)}</p></section>`).join('');
  content+=`<div id="lokale-aanvraag">${practical(m,s)}</div><section><h2>Vragen over ${escape(s.localTitle.toLowerCase())}</h2>${s.faq.map(([q,a])=>`<details><summary>${escape(q)}</summary><p>${escape(a)}</p></details>`).join('')}</section>`;
  if(s.sources.length)content+='<section><h2>Meer over het materiaal</h2>'+s.sources.map(([label,url])=>`<p><a href="${escape(url)}" target="_blank" rel="noopener">${escape(label)}</a></p>`).join('')+'</section>';
  content+=`<section><h2>Je project verder voorbereiden</h2><p><a href="${corePath(s)}">Meer over ${escape(s.localTitle.toLowerCase())}</a> · <a href="/${house}/advies/">Praktisch advies</a> · <a href="/${house}/inspiratie/">Bekijk ons werk</a></p></section>${contact(m,s)}<section><h2>Andere diensten in ${escape(m.name)}</h2><div class="search-grid">${services.filter(x=>x.slug!==s.slug).map(x=>`<a class="search-card" href="${servicePath(m,x)}"><strong>${escape(x.localTitle)} in ${escape(m.name)}</strong></a>`).join('')}</div><p><a href="${cityPath(m)}">Het volledige aanbod in ${escape(m.name)}</a></p></section>`;
 }
 const graph=[business,{'@type':'WebSite','@id':base+'/#website',url:base+'/',name:brand,inLanguage:'nl-BE',publisher:{'@id':base+'/#bedrijf'}},{'@type':'WebPage','@id':base+route+'#webpagina',url:base+route,name:title,description,inLanguage:'nl-BE',isPartOf:{'@id':base+'/#website'}},{'@type':'BreadcrumbList',itemListElement:crumbs.map((c,i)=>({'@type':'ListItem',position:i+1,name:c.name,item:base+c.url}))}];
 if(s)graph.push({'@type':'Service','@id':base+route+'#dienst',name:`${s.localTitle} in ${m.name}`,serviceType:s.localTitle,description:s.summary,url:base+route,provider:{'@id':base+'/#bedrijf'},areaServed:{'@type':'AdministrativeArea',name:m.name,containedInPlace:{'@type':'AdministrativeArea',name:provinceName(m.province)}}});
 const picture=s?s.imageSrc:services[0].imageSrc;
 let head=beforeMain.replace(/<title>[\s\S]*?<\/title>/,`<title>${escape(title)} | ${brand}</title>`).replace(/<script type="application\/ld\+json">[\s\S]*?<\/script>/,'').replace(/<link\b(?=[^>]*rel="canonical")[^>]*>/,`<link rel="canonical" href="${base+route}"/>`);
 for(const [attr,key,value] of [['name','description',description],['property','og:title',title+' | '+brand],['property','og:description',description],['property','og:url',base+route],['property','og:image',base+picture],['property','og:image:alt',s?s.imageAlt:brand],['name','twitter:title',title+' | '+brand],['name','twitter:description',description],['name','twitter:image',base+picture]]){
  const pattern=new RegExp(`<meta\\b(?=[^>]*${attr}="${key.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')}")[^>]*>`);const tag=`<meta ${attr}="${key}" content="${escape(value)}"/>`;head=pattern.test(head)?head.replace(pattern,()=>tag):head.replace('</head>',tag+'</head>');
 }
 head=head.replace('</head>',`<script type="application/ld+json">${json({'@context':'https://schema.org','@graph':graph})}</script>${!m?'<script defer src="/municipalities.js"></script>':''}</head>`);
 const trail=crumbs.map((c,i)=>i===crumbs.length-1?`<span aria-current="page">${escape(c.name)}</span>`:`<a href="${c.url}">${escape(c.name)}</a><span>/</span>`).join('');
 return enhance(head+`<main id="main" class="search-page"><nav class="search-crumbs" aria-label="Broodkruimel">${trail}</nav><h1>${escape(title)}</h1><p class="search-lead">${escape(description)}</p>${content}</main>`+afterMain);
}
export function allRoutes(){return [root,...municipalities.flatMap(m=>[cityPath(m),...services.map(s=>servicePath(m,s))])];}
export function sitemap(){return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+allRoutes().map(p=>`<url><loc>${base+p}</loc></url>`).join('')+'</urlset>';}
export function localPage(path){
 const parts=path.slice(root.length).split('/').filter(Boolean);
 if(path===root)return render(null,null);
 if(!path.startsWith(root)||parts.length>2)return null;
 const m=byMunicipality.get(parts[0]);if(!m)return null;
 const s=parts[1]?byService.get(parts[1]):null;if(parts[1]&&!s)return null;
 if(path!==(s?servicePath(m,s):cityPath(m)))return null;
 return render(m,s);
}
export default {async fetch(request,env){
 const url=new URL(request.url);let path=url.pathname;
 const isLocal=path===root.slice(0,-1)||path.startsWith(root);
 const old=path.match(new RegExp(`^/${house}/regios/([^/]+)/?$`));
 if(old&&byMunicipality.has(old[1])&&!Object.hasOwn(regions,old[1]))return Response.redirect(url.origin+cityPath(byMunicipality.get(old[1])),301);
 if(!isLocal&&path!=='/sitemap-gemeenten.xml')return env.ASSETS.fetch(request);
 if(!['GET','HEAD'].includes(request.method))return new Response('Method not allowed',{status:405,headers:{Allow:'GET, HEAD'}});
 if(isLocal&&!path.endsWith('/')){path+='/';if(localPage(path))return Response.redirect(url.origin+path,308);}
 const body=path==='/sitemap-gemeenten.xml'?sitemap():localPage(path);
 if(body===null)return env.ASSETS.fetch(request);
 return new Response(request.method==='HEAD'?null:body,{headers:{'Content-Type':path==='/sitemap-gemeenten.xml'?'application/xml; charset=utf-8':'text/html; charset=utf-8','Content-Language':'nl-BE','Cache-Control':'public, max-age=300','X-Content-Type-Options':'nosniff'}});
}};
