(()=>{
 const swatches=document.querySelector('.swatches');if(!swatches)return;
 const section=swatches.closest('section');section.classList.add('colour-editorial');
 const frame=section.querySelector('img').parentElement;frame.classList.add('colour-photo');
 const original=frame.querySelector('img');original.classList.add('colour-original');
 const heading=section.querySelector('h2');heading.innerHTML='Een andere tint.<br><em>Dezelfde ruimte.</em>';
 const copy=heading.nextElementSibling;copy.textContent='Kies een tint en bekijk de decoratieve wand links in deze keuken.';
 const note=section.querySelector('.tone-name');
 const buttons=[...swatches.querySelectorAll('button')];
 const images=new Map();let sequence=0;
 buttons.forEach(b=>{b.type='button';b.setAttribute('aria-controls','wall-colour-photo');const img=new Image();img.className='wall-colour-layer';img.alt='AI-kleurvisualisatie: decoratieve wand in '+b.dataset.tone;img.decoding='async';images.set(b,img);frame.append(img)});
 frame.id='wall-colour-photo';
 const reset=document.createElement('button');reset.type='button';reset.className='colour-reset';reset.textContent='Bekijk originele foto';reset.setAttribute('aria-pressed','false');note.after(reset);
 async function select(b){const ticket=++sequence;const img=images.get(b);frame.setAttribute('aria-busy','true');note.textContent=b.dataset.tone+' wordt geladen…';
  try{if(!img.getAttribute('src'))img.src='/atelier/assets/colours/wall-'+b.dataset.tone.toLowerCase()+'.webp';await img.decode();if(ticket!==sequence)return;
   images.forEach(i=>i.classList.toggle('is-active',i===img));buttons.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));reset.setAttribute('aria-pressed','false');note.textContent=b.dataset.tone+' · AI-kleurvisualisatie, geen exacte productkleur.';
  }catch{if(ticket===sequence){images.forEach(i=>i.classList.remove('is-active'));note.textContent='De kleurvisualisatie kon niet laden. Je ziet de originele projectfoto.';buttons.forEach(x=>x.setAttribute('aria-pressed','false'));reset.setAttribute('aria-pressed','true')}}finally{if(ticket===sequence)frame.removeAttribute('aria-busy')}
 }
 buttons.forEach(b=>b.addEventListener('click',()=>select(b)));
 reset.addEventListener('click',()=>{++sequence;images.forEach(i=>i.classList.remove('is-active'));buttons.forEach(b=>b.setAttribute('aria-pressed','false'));reset.setAttribute('aria-pressed','true');frame.removeAttribute('aria-busy');note.textContent='Originele projectfoto · de uiteindelijke kleur kiezen we samen op staal.'});
 const load=()=>select(buttons.find(b=>b.getAttribute('aria-pressed')==='true')||buttons[0]);
 if('IntersectionObserver'in window){const observer=new IntersectionObserver(es=>{if(es.some(e=>e.isIntersecting)){load();observer.disconnect()}},{rootMargin:'200px'});observer.observe(section)}else load();
})();