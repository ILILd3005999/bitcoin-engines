// Crée un fichier HTML autonome à partir des sources, sans serveur ni CDN.
import fs from 'node:fs';
const base=new URL('../docs/',import.meta.url),read=n=>fs.readFileSync(new URL(n,base),'utf8');
const engine=read('engines.mjs').replace(/^export /gm,'');
const worker=read('worker.mjs').replace(/^import .*\n/,'');
const blob=JSON.stringify(engine+'\n'+worker).replace(/<\/script/gi,'<\\/script');
const app=read('app.mjs').replace("new Worker('./worker.mjs',{type:'module'})",`new Worker(URL.createObjectURL(new Blob([${blob}],{type:'text/javascript'})))`);
const html=read('index.html').replace('<link rel="stylesheet" href="style.css">',`<style>${read('style.css')}</style>`).replace('<script type="module" src="app.mjs"></script>',()=>`<script>${app}</script>`);
fs.writeFileSync(new URL('../Bitcoin_Lab_Apercu.html',import.meta.url),html);
