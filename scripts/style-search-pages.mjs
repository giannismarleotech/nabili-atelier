import {enhance} from '../src/search-visuals.mjs';
import {readdir,readFile,writeFile} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../dist/',import.meta.url));let count=0;
async function walk(dir){for(const e of await readdir(dir,{withFileTypes:true})){const p=dir+'/'+e.name;if(e.isDirectory())await walk(p);else if(e.name.endsWith('.html')){const old=await readFile(p,'utf8');const next=enhance(old);if(next!==old){await writeFile(p,next);count++;}}}}
await walk(root);console.log('Styled static search pages:',count);
