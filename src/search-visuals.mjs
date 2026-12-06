const HOUSE='atelier';
const escape=s=>s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const photos=HOUSE==='air'?[['4131','Afgewerkte leefruimte met balkenplafond'],['4858','Lichte wanden en plafond in een open leefruimte'],['8641','Lichte keuken met aansluitende leefruimte'],['5617','Verzorgde buitengevel onder de overkapping']]:[['1007','Minerale wand met zachte nuances in de keuken'],['2692','Naadloze vloer in een lichte keuken'],['4172','Warme wandafwerking in de badkamer'],['1370','Een rustig geheel van wand en interieur']];
const image=(p,lazy=true)=>`<img src="/assets/recent/nabili-${p[0]}.webp" alt="${escape(p[1])}" width="1600" height="1200" loading="${lazy?'lazy':'eager'}" decoding="async" ${lazy?'':'fetchpriority="high"'}/>`;
export function enhance(html){
 if(!html.includes('class="search-page"')||html.includes('data-visual-edition="1"'))return html;
 if(!html.includes('href="/search-visuals.css'))html=html.replace('</head>','<link rel="stylesheet" href="/search-visuals.css?v=20261206"/></head>');
 return html.replace(/<main id="main" class="search-page">([\s\S]*?)<\/main>/,(all,body)=>{
  const crumbs=(body.match(/<nav class="search-crumbs"[\s\S]*?<\/nav>/)||[''])[0];body=body.replace(crumbs,'');
  const heading=(body.match(/<h1>[\s\S]*?<\/h1>/)||[''])[0];body=body.replace(heading,'');
  const lead=(body.match(/<p class="search-lead">[\s\S]*?<\/p>/)||[''])[0];body=body.replace(lead,'');
  body=body.replace(/<p class="search-label">[\s\S]*?<\/p>/g,'');
  const first=(body.match(/<figure>[\s\S]*?<\/figure>/)||[''])[0];
  let hero=image(photos[0],false);if(first){hero=(first.match(/<img[^>]*>/)||[hero])[0];body=body.replace(first,'');}
  const heroSrc=(hero.match(/src="([^"]*)"/)||[])[1];
  const gallery=photos.filter(p=>!heroSrc?.includes('nabili-'+p[0]+'.webp')).slice(0,3);
  const portfolio=`<section class="visual-portfolio"><div class="visual-section-heading"><span class="eyebrow">Het werk van Nabili</span><h2>${HOUSE==='air'?'Precisie in elke afwerking.':'Materialen die rust brengen.'}</h2><p>Een selectie uit ons portfolio. Ontdek de kleuren, texturen en afwerkingen die onze stijl bepalen.</p></div><div class="visual-photo-grid">${gallery.map(p=>`<figure>${image(p)}<figcaption>${escape(p[1])}</figcaption></figure>`).join('')}</div><a class="search-cta" href="/${HOUSE}/inspiratie/">Bekijk meer realisaties</a></section>`;
  return `<main id="main" class="search-page" data-visual-edition="1"><div class="visual-intro">${crumbs}<div class="visual-heading"><span class="eyebrow">${HOUSE==='air'?'Nabili Air · Precision. Performance. Perfection.':'Nabili Atelier · Seamless surfaces. Timeless interiors.'}</span>${heading}${lead}<a class="search-cta visual-primary" href="/${HOUSE}/contact/">Bespreek jouw project</a></div><figure class="visual-hero">${hero}<figcaption>Uit het portfolio van Nabili ${HOUSE==='air'?'Air':'Atelier'}</figcaption></figure></div><div class="visual-content">${body}</div>${portfolio}</main>`;
 });
}
