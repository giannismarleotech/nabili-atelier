(()=>{
const reduced=matchMedia('(prefers-reduced-motion:reduce)').matches;
const opening=document.querySelector('.n-opening');
const internal=document.documentElement.dataset.arriving==='true';
const removeOpening=()=>opening?.remove();
if(reduced||internal)removeOpening();else setTimeout(removeOpening,850);
const clearArrival=()=>{delete document.documentElement.dataset.arriving;document.querySelector('.house-transition')?.remove()};
setTimeout(clearArrival,300);
addEventListener('pageshow',e=>{if(e.persisted){removeOpening();clearArrival()}});
function destination(e){const a=e.target.closest?.('a[href]');if(!a||a.target||a.hasAttribute('download'))return;const u=new URL(a.href,location.href);if(u.origin!==location.origin||!['http:','https:'].includes(u.protocol)||u.pathname===location.pathname||u.search)return;return u}
document.addEventListener('click',e=>{if(e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;const u=destination(e);if(!u)return;try{sessionStorage.setItem('nabili-route',JSON.stringify({path:u.pathname,time:Date.now()}))}catch{}},{capture:true});
// Warm same-origin pages on deliberate navigation intent, never postpone a click.
const warmed=new Set();let timer;
function prefetch(u){if(!u||warmed.size>=6||warmed.has(u.href)||navigator.connection?.saveData)return;warmed.add(u.href);const link=document.createElement('link');link.rel='prefetch';link.as='document';link.href=u.href;document.head.append(link)}
document.addEventListener('pointerover',e=>{if(e.pointerType==='touch')return;clearTimeout(timer);const u=destination(e);if(u)timer=setTimeout(()=>prefetch(u),70)},{passive:true});
document.addEventListener('focusin',e=>prefetch(destination(e)));
})();