import fs from 'node:fs';import assert from 'node:assert/strict';import {doubleSpend,selfishMining,VERSION} from '../docs/engines.mjs';
const path=new URL('../validation/results/',import.meta.url);fs.mkdirSync(path,{recursive:true});
const save=(name,rows)=>{fs.writeFileSync(new URL(name+'.json',path),JSON.stringify(rows,null,2));const fields=Object.keys(rows[0]).filter(k=>!['policy','history','warning'].includes(k));fs.writeFileSync(new URL(name+'.csv',path),fields.join(',')+'\n'+rows.map(r=>fields.map(k=>r[k]??'').join(',')).join('\n'));};
const slim=r=>{const {policy,...rest}=r;return rest};let d=[],m=[],ds=[],ms=[],ref=[];
for(const q of [.1,.2,.3,.4])for(const z of [1,3,6])d.push(doubleSpend({q,z,delta:1e-6}));save('double_12',d);
const dr=[[.1,1,4.263158],[.3,3,4.980391],[.4,6,5.693999]].map(([q,z,expected])=>{const r=doubleSpend({q,z,delta:1e-10,maxHorizon:4096});return {...r,expected,absoluteError:Math.abs(r.v_n-expected)}});for(const r of dr){assert.ok(r.complete&&r.beta<=r.delta);assert.ok(r.absoluteError<5.1e-7);}save('double_references',dr);
for(const [q,z] of [[.3,3],[.4,6]])for(const delta of [1e-4,1e-6,1e-9])ds.push(doubleSpend({q,z,delta,maxHorizon:4096,innerTol:delta===1e-4?1e-11:delta===1e-6?1e-13:1e-15}));save('double_stability',ds);
for(const alpha of [.1,.2,.3,.4])for(const gamma of [0,.5,1]){const r=selfishMining({alpha,gamma,lmax:30});m.push(slim(r));if(alpha===.4&&gamma===.5)fs.writeFileSync(new URL('policy_example.json',path),JSON.stringify(r,null,2));}save('mining_12',m);
for(const [alpha,gamma] of [[.3,0],[.4,.5]])for(const lmax of [10,20,40])ms.push(slim(selfishMining({alpha,gamma,lmax})));save('mining_stability',ms);
// T=95 et epsilon=10^-5 : mêmes paramètres que la table 2 de la prépublication.
if(process.argv.includes('--references')){for(const [alpha,expected] of [[1/3,.33705],[.35,.37077],[.375,.42600]]){const r=slim(selfishMining({alpha,gamma:0,lmax:95,eps:1e-5}));assert.ok(r.complete&&Math.abs(r.rho_hat-expected)<5.1e-6);ref.push({...r,expected,absoluteError:Math.abs(r.rho_hat-expected)});save('mining_references',ref);}}
console.log('Exports terminés',VERSION);
