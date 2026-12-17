// Test d'intégration : DOM et Worker simulés, moteurs et exports réels.
import assert from 'node:assert/strict';
import {doubleSpend,selfishMining} from '../docs/engines.mjs';
const elements=new Map(),downloads=[],blobs=new Map();
const el=s=>{if(!elements.has(s))elements.set(s,{classList:{toggle(){}},querySelector:()=>el(s+' button')});return elements.get(s)};
globalThis.document={querySelector:el,createElement:()=>({click(){downloads.push({name:this.download,blob:blobs.get(this.href)})}})};
globalThis.FormData=class{constructor(f){this.f=f}*[Symbol.iterator](){yield* Object.entries(this.f.fields)}};
URL.createObjectURL=b=>{const u='blob:'+blobs.size;blobs.set(u,b);return u};URL.revokeObjectURL=()=>{};
globalThis.Worker=class{terminate(){}postMessage({engine,params}){try{this.onmessage({data:{result:engine===1?doubleSpend(params):selfishMining(params)}})}catch(e){this.onmessage({data:{error:e.message}})}}};
await import('../docs/app.mjs');
const cases=[['double',{q:'0.3',z:'3',delta:'0.000001',B:'3.125',maxHorizon:'2048'},doubleSpend,'v_n'],['mining',{alpha:'0.35',gamma:'0.5',lmax:'30',eps:'0.000001',tol:'0.000000001'},selfishMining,'rho_hat']];
let mining;
for(const [i,[name,fields,engine,key]] of cases.entries()){
 const n=i+1,f=el('#'+name);f.fields=fields;f.onsubmit({preventDefault(){},currentTarget:f});assert.equal(el('#export'+n).disabled,false);el('#export'+n).onclick();const d=downloads.at(-1);assert.equal(d.name,`bitcoin-moteur-${n}.json`);const actual=JSON.parse(await d.blob.text()),params=Object.fromEntries(Object.entries(fields).map(([k,v])=>[k,Number(v)]));const expected=engine(params);assert.ok(Math.abs(actual[key]-expected[key])<1e-12);for(const [k,v] of Object.entries(params))assert.equal(actual[k],v);if(n===1){assert.ok(actual.beta<=actual.delta);assert.equal(actual.complete,true)}else{assert.deepEqual(actual.policy,expected.policy);mining=actual}console.log(`${name}: JSON OK (${actual[key]})`);
}
el('#csv2').onclick();const d=downloads.at(-1);assert.equal(d.name,'politique.csv');const [header,...lines]=(await d.blob.text()).split('\n');assert.equal(header,'version,alpha,gamma,lmax,eps,tol,maxIter,seconds,complete,a,h,fork,action');assert.equal(lines.length,mining.policy.length);for(const [i,x] of mining.policy.entries())assert.equal(lines[i],[mining.version,mining.alpha,mining.gamma,mining.lmax,mining.eps,mining.tol,mining.maxIter,mining.seconds,mining.complete,x.a,x.h,x.fork,x.action].join(','));console.log(`CSV OK (${lines.length} états)`);
