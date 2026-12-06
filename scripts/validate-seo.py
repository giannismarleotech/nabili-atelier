import json,re,hashlib,subprocess
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import xml.etree.ElementTree as ET
class P(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.images=[];self.canon=[];self.desc=[];self.ids=[];self.h1=0;self.schemas=[];self.schema=False
 def handle_starttag(self,t,a):
  a=dict(a)
  if a.get('id'):self.ids.append(a['id'])
  if t=='a' and a.get('href'):self.links.append(a['href'])
  if t=='img' and a.get('src'):self.images.append(a['src'])
  if t=='link' and a.get('rel')=='canonical':self.canon.append(a['href'])
  if t=='meta' and a.get('name')=='description':self.desc.append(a['content'])
  if t=='h1':self.h1+=1
  if t=='script' and a.get('type')=='application/ld+json':self.schema=True
 def handle_endtag(self,t):
  if t=='script':self.schema=False
 def handle_data(self,d):
  if self.schema:self.schemas.append(json.loads(d))
for h in ['atelier']:
 root=Path(__file__).resolve().parents[1];dist=root/'dist';pages={}
 local_routes=set()
 local_file=root/'src/local-data.mjs'
 if local_file.exists():
  local=json.loads(local_file.read_text().removeprefix('export default ').rstrip(';\n'))
  for m in local['municipalities']:
   local_routes.add('/'+h+'/gemeenten/'+m['slug']+'/')
   for service in local['services']:local_routes.add('/'+h+'/gemeenten/'+m['slug']+'/'+service['slug']+'/')
  local_routes.add('/'+h+'/gemeenten/')
 for f in dist.rglob('*.html'):
  p=P();p.feed(f.read_text());pages[f]=p
 errors=[];ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'};urls=[x.text for x in ET.parse(dist/'sitemap.xml').findall('.//s:loc',ns)]
 titles=[];descs=[]
 for u in urls:
  route=urlsplit(u).path;f=dist/route.strip('/')/'index.html' if route!='/' else dist/'index.html';p=pages[f];t=f.read_text()
  if p.canon!=[u]:errors.append(('canonical',str(f),p.canon))
  if p.h1!=1:errors.append(('h1',str(f),p.h1))
  if len(p.desc)!=1:errors.append(('description',str(f)))
  titles.append(re.search('<title>(.*?)</title>',t).group(1));descs+=p.desc
  if len(p.ids)!=len(set(p.ids)):errors.append(('duplicate ids',str(f)))
  for link in p.links+p.images:
   v=urlsplit(link)
   if v.scheme or v.netloc:continue
   target=(dist/v.path.lstrip('/')) if v.path else f
   if target.is_dir():target=target/'index.html'
   if not target.exists() and v.path not in local_routes:errors.append(('missing',str(f),link))
   elif v.fragment and target in pages and unquote(v.fragment) not in pages[target].ids:errors.append(('anchor',str(f),link))
  for obj in p.schemas:
   for node in obj.get('@graph',[]):
    if node.get('@type')=='WebPage' and node.get('description')!=p.desc[0]:errors.append(('schema mismatch',str(f)))
  if t.count('href="/search-pages.css"')!=1:errors.append(('duplicate stylesheet',str(f)))
 assert len(titles)==len(set(titles)),h+' duplicate titles'
 assert len(descs)==len(set(descs)),h+' duplicate descriptions'
 # Reachability from the canonical homepage through real HTML anchors.
 seen=set();todo=[dist/'index.html']
 while todo:
  f=todo.pop()
  if f in seen:continue
  seen.add(f)
  for link in pages[f].links:
   v=urlsplit(link)
   if v.netloc and v.netloc!='nabili-'+h+'.be':continue
   if v.scheme and v.scheme not in ['https','http']:continue
   path=v.path
   target=(dist/path.lstrip('/')) if path else f
   if target.is_dir():target=target/'index.html'
   if target in pages and target not in seen:todo.append(target)
 for u in urls:
  path=urlsplit(u).path;target=dist/path.strip('/')/'index.html' if path!='/' else dist/'index.html'
  if target not in seen:errors.append(('orphan',u))
 print(h,'indexed pages',len(urls),'linked HTML pages',len(seen),'errors',errors)
 assert not errors
 before={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file() and '.git' not in p.parts}
 for script in ['build-search-pages.py','build-municipalities.py','finalize-seo.py','prepare-local-pages.py']:subprocess.run(['python',str(root/'scripts'/script)],check=True,stdout=subprocess.DEVNULL)
 after={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file() and '.git' not in p.parts}
 changed=[p for p in before if before[p]!=after.get(p)];print(h,'rebuild stability',changed);assert not changed, 'Rebuild changed output. Build first, then validate.'
