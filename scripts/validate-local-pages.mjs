import assert from 'node:assert/strict';
import {existsSync,readFileSync,mkdirSync,writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname,join} from 'node:path';
import worker,{allRoutes,localPage,sitemap} from '../src/local-worker.mjs';
import data from '../src/local-data.mjs';
const root=join(dirname(fileURLToPath(import.meta.url)),'..');
const routes=allRoutes(),known=new Set(routes);
assert.equal(data.municipalities.length,285);assert.equal(routes.length,1+285*(data.services.length+1));assert.equal(known.size,routes.length);
let count=0;
for(const path of routes){
 const body=localPage(path);assert(body,'missing route '+path);assert.equal((body.match(/<h1[ >]/g)||[]).length,1,path+' h1');assert(body.includes(`rel="canonical" href="${data.base+path}"`),path+' canonical');
 const schemas=[...body.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map(x=>JSON.parse(x[1]));assert.equal(schemas.length,1);
 for(const match of body.matchAll(/(?:href|src)="(\/[^"#?]*)/g)){
  const link=match[1];assert(known.has(link)||existsSync(join(root,'dist',link)),path+' missing '+link);
 }
 assert(!body.includes('undefined'));count++;
}
const env={ASSETS:{fetch:async()=>new Response('Not found',{status:404})}};
const example=routes.find(p=>p.endsWith('/gent/'+data.services[0].slug+'/'));
let response=await worker.fetch(new Request(data.base+example),env);assert.equal(response.status,200);assert(response.headers.get('content-type').includes('text/html'));
response=await worker.fetch(new Request(data.base+example.slice(0,-1)),env);assert.equal(response.status,308);assert.equal(response.headers.get('location'),data.base+example);
for(const path of [`/${data.house}/gemeenten/onbekend/`,`/${data.house}/gemeenten/gent/onbekend/`,`/${data.house}/gemeenten//gent/`,`/${data.house}/gemeenten/gent/${data.services[0].slug}/extra/`])assert.equal((await worker.fetch(new Request(data.base+path),env)).status,404,path);
response=await worker.fetch(new Request(data.base+example,{method:'HEAD'}),env);assert.equal(response.status,200);assert.equal(await response.text(),'');
response=await worker.fetch(new Request(data.base+example,{method:'POST'}),env);assert.equal(response.status,405);
response=await worker.fetch(new Request(data.base+`/${data.house}/regios/gent/`),env);assert.equal(response.status,301);assert.equal(response.headers.get('location'),data.base+`/${data.house}/gemeenten/gent/`);
assert.equal((sitemap().match(/<loc>/g)||[]).length,routes.length);
console.log(data.house,count+' complete routes checked, links/schema/404/redirect/HEAD/method checks passed');
// Static snapshots only for browser QA through the managed preview, never part of deployment.
if(process.argv.includes('--preview')){
 for(const path of [`/${data.house}/gemeenten/`,`/${data.house}/gemeenten/gent/`,example]){const output=join(root,'dist',path,'index.html');mkdirSync(dirname(output),{recursive:true});writeFileSync(output,localPage(path));}
}
