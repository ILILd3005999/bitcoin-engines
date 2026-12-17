/* Modèles mathématiques hors réseau. Sources : Grunspan & Pérez-Marco, Zenodo v2,
   §§2–4 (DOI 10.5281/zenodo.24507474) ; Sapirshtein et al., arXiv:1507.06183v2.
   Réimplémentation JavaScript ; programmes des auteurs utilisés pour comparaison. */
export const VERSION='1.0.0';
const now=()=>performance.now();
function check(ok,msg){if(!ok)throw new Error(msg)}
export function terminal(a,h,z){return a>h&&h>=z?{P:1,L:0,action:'Crush'}:{P:0,L:a,action:'Abandon'}}
// Une diagonale a+h à la fois : V, P et L ; O(n) mémoire, O(n²) temps.
export function backward(q,z,n,theta){
 const p=1-q;let V=new Float64Array(n+2),P=new Float64Array(n+2),L=new Float64Array(n+2),W=new Float64Array(n+2),R=new Float64Array(n+2),S=new Float64Array(n+2);
 for(let a=0;a<=n;a++){const t=terminal(a,n-a,z);P[a]=t.P;L[a]=t.L;V[a]=t.P-theta*t.L;}
 for(let d=n-1;d>=1;d--){
  for(let a=0;a<=d;a++){
   const h=d-a;
   if(a>h&&h>=z){W[a]=1;R[a]=1;S[a]=0;continue;}
   const toss=q*V[a+1]+p*V[a],abandon=-theta*a;
   // Lemme 3.1 : Toss en cas d'égalité avec Abandon.
   if(toss>=abandon){W[a]=toss;R[a]=q*P[a+1]+p*P[a];S[a]=q*L[a+1]+p*L[a];}
   else{W[a]=abandon;R[a]=0;S[a]=a;}
  }
  [V,W]=[W,V];[P,R]=[R,P];[L,S]=[S,L];
 }
 // Premier Toss imposé : ne pas maximiser avec Abandon à l'origine.
 return {F:q*V[1]+p*V[0],P:q*P[1]+p*P[0],L:q*L[1]+p*L[0]};
}
export function truncationBound(q,n,theta){const p=1-q;return (n+1/theta)*Math.sqrt(q/p)*Math.pow(4*p*q,n/2)/(q*(p-q));}
export function doubleSpend({q,z,delta=1e-6,B=null,maxHorizon=2048,innerTol=1e-15}){
 check(Number.isFinite(q)&&q>0&&q<.5,'q doit appartenir à ]0 ; 0,5[.');
 check(Number.isInteger(z)&&z>=1&&z<=30,'z entier de 1 à 30 (limite locale).');
 check(Number.isFinite(delta)&&delta>0&&delta<1,'delta dans ]0 ; 1[.');
 check(B===null||(Number.isFinite(B)&&B>0),'B doit être positif.');
 check(Number.isInteger(maxHorizon)&&maxHorizon>=4*z+20&&maxHorizon<=4096,'Horizon maximal invalide.');
 check(Number.isFinite(innerTol)&&innerTol>0&&innerTol<=1e-8,'Tolérance interne invalide.');
 const start=now();let theta=0,inductions=0,previous=null,history=[],last=null;
 for(let n=4*z+20;n<=maxHorizon;n*=2){
  let innerConverged=false,used=null,oldTheta=theta;
  for(let i=0;i<100;i++){
   const r=backward(q,z,n,theta);inductions++;
   if(!(r.L>0))break;
   const next=r.P/r.L;if(!Number.isFinite(next)||next<=0)break;
   used=r;oldTheta=theta;theta=next;
   if(next-oldTheta<=innerTol*next && Math.abs(next-oldTheta)<=16*innerTol*next){innerConverged=true;break;}
  }
  const v=theta>0&&Number.isFinite(1/theta)?1/theta:null;
  const beta=v===null?null:truncationBound(q,n,theta);
  const change=previous===null||v===null?null:Math.abs(v-previous)/v;
  last={n,v_n:v,theta,P:used?.P??null,L:used?.L??null,residual:used?.F??null,relativeChange:change,innerConverged,beta:Number.isFinite(beta)?beta:null,lowerBound:v!==null&&Number.isFinite(beta)?v/(1+beta):null};history.push(last);
  if(innerConverged&&last.beta!==null&&last.beta<=delta)break;
  if(!innerConverged)break;previous=v;
 }
 const complete=last.innerConverged&&last.beta!==null&&last.beta<=delta;
 return {version:VERSION,method:'Algorithme 1 : Dinkelbach et induction rétrograde',q,z,delta,B,maxHorizon,innerTol,...last,btc:B===null||last.v_n===null?null:B*last.v_n,inductions,seconds:(now()-start)/1000,complete,empiricalStable:last.innerConverged&&last.relativeChange!==null&&last.relativeChange<=delta,warning:complete?'Borne de troncature atteinte ; arrondis non certifiés.':'Calcul incomplet : limite ou convergence non atteinte.',history};
}
// MDP tronqué selon la table 1 et les constructions de la section 4.2.
export const ACTIONS=['adopt','override','match','wait'];
export const FORKS=['irrelevant','relevant','active'];
export function buildMDP(alpha,gamma,lmax,overpay=false){
 check(Number.isFinite(alpha)&&alpha>0&&alpha<.5,'alpha dans ]0 ; 0,5[.');check(Number.isFinite(gamma)&&gamma>=0&&gamma<=1,'gamma dans [0 ; 1].');
 check(Number.isInteger(lmax)&&lmax>=2&&lmax<=100,'Lmax entier de 2 à 100.');
 const states=[],index=new Map(),edges=[],A=alpha,H=1-A;
 function id(a,h,f){const key=(a*(lmax+1)+h)*3+f;if(!index.has(key)){index.set(key,states.length);states.push([a,h,f]);}return index.get(key)}
 id(0,0,0);
 for(let i=0;i<states.length;i++){
  const [a,h,f]=states[i],boundary=Math.max(a,h)>=lmax;let acts=[];
  function add(k,raw){const out=raw.filter(t=>t[0]>0).map(([p,aa,hh,ff,ra,rh])=>[p,id(aa,hh,ff),ra,rh]);acts.push({k,out,ra:out.reduce((s,t)=>s+t[0]*t[2],0),rh:out.reduce((s,t)=>s+t[0]*t[3],0)});}
  let ra=0,rh=h;
  if(boundary&&overpay){const base=A*H/(1-2*A)**2;if(a>=h){ra=base+.5*((a-h)/(1-2*A)+a+h);rh=0;}else{const p=(A/H)**(h-a);ra=p*(base+(h-a)/(1-2*A));rh=(1-p)*h;}}
  // Table 1: adopt ramène aux états (1,0,irrelevant) ou (0,1,irrelevant).
  add(0,[[A,1,0,0,ra,rh],[H,0,1,0,ra,rh]]);
  if(!boundary){
   if(a>h)add(1,[[A,a-h,0,0,h+1,0],[H,a-h-1,1,1,h+1,0]]);
   const race=[[A,a+1,h,2,0,0],[gamma*H,a-h,1,1,h,0],[(1-gamma)*H,a,h+1,1,0,0]];
   if(f===1&&a>=h)add(2,race);
   add(3,f===2?race:[[A,a+1,h,0,0,0],[H,a,h+1,1,0,0]]);
  }
  edges.push(acts);
 }
 // Format compact pour l'opérateur de Bellman (3 transitions max par action).
 const N=states.length,M=edges.reduce((s,e)=>s+e.length,0),offset=new Int32Array(N+1),act=new Int8Array(M),next=new Int32Array(3*M),p=new Float64Array(3*M),ra=new Float64Array(M),rh=new Float64Array(M);let k=0;
 for(let i=0;i<N;i++){offset[i]=k;for(const e of edges[i]){act[k]=e.k;ra[k]=e.ra;rh[k]=e.rh;for(let j=0;j<e.out.length;j++){next[3*k+j]=e.out[j][1];p[3*k+j]=e.out[j][0];}k++;}}offset[N]=k;
 return {states,edges,N,M,offset,act,next,p,ra,rh};
}
export function gainBounds(m,rho,tol,maxIter=30000,v0=null){
 let v=v0?Float64Array.from(v0):new Float64Array(m.N),w=new Float64Array(m.N),policy=new Int32Array(m.N),reward=Float64Array.from(m.ra,(r,k)=>(1-rho)*r-rho*m.rh[k]);
 let lo=0,hi=0,it=0;const {N,offset,next,p}=m;
 for(it=1;it<=maxIter;it++){
  lo=Infinity;hi=-Infinity;
  for(let i=0;i<N;i++){
   let best=-Infinity,choice=offset[i];
   for(let k=offset[i];k<offset[i+1];k++){let j=3*k;const val=reward[k]+p[j]*v[next[j]]+p[j+1]*v[next[j+1]]+p[j+2]*v[next[j+2]];if(val>best){best=val;choice=k;}}
   policy[i]=choice;const d=best-v[i];if(d<lo)lo=d;if(d>hi)hi=d;w[i]=v[i]+.5*d;
  }
  if(hi-lo<=tol)return {lo,hi,policy,v,it,converged:true};
  const anchor=w[0];for(let i=0;i<N;i++)w[i]-=anchor;[v,w]=[w,v];
 }
 return {lo,hi,policy,v,it:maxIter,converged:false};
}
export function evaluate(m,policy,tol=1e-12,maxIter=30000){
 // Distribution stationnaire atteignable depuis l'origine, chaîne rendue paresseuse.
 let x=new Float64Array(m.N),y=new Float64Array(m.N);x[0]=1;let error=Infinity,it;
 for(it=1;it<=maxIter;it++){
  y.fill(0);for(let i=0;i<m.N;i++){if(x[i]===0)continue;const mass=.5*x[i],k=policy[i],j=3*k;y[i]+=mass;for(let t=0;t<3;t++)y[m.next[j+t]]+=mass*m.p[j+t];}
  error=0;for(let i=0;i<m.N;i++)error+=Math.abs(y[i]-x[i]);[x,y]=[y,x];if(error<tol)break;
 }
 let a=0,h=0;for(let i=0;i<m.N;i++){a+=x[i]*m.ra[policy[i]];h+=x[i]*m.rh[policy[i]];}
 return {rho:a/(a+h),rewardA:a,rewardH:h,stationaryResidual:error,converged:error<tol,iterations:Math.min(it,maxIter)};
}
export function honestPolicy(m){return Int32Array.from(m.states,([a,h,f],i)=>{let want=a>h?1:h>a?0:3;for(let k=m.offset[i];k<m.offset[i+1];k++)if(m.act[k]===want)return k;return m.offset[i];});}
export function selfishMining({alpha,gamma,lmax=30,eps=1e-6,tol=1e-9,maxIter=30000}){
 check(eps>0&&eps<1&&tol>0&&tol<1,'Tolérances strictement positives et inférieures à 1.');check(Number.isInteger(maxIter)&&maxIter>=1&&maxIter<=100000,'Limite itérations invalide.');
 const start=now(),m=buildMDP(alpha,gamma,lmax);let low=alpha,high=1,v=null,it=0,bisections=0,complete=true,pol=honestPolicy(m),bound;
 while(high-low>eps){const mid=(low+high)/2;bound=gainBounds(m,mid,tol,maxIter,v);v=bound.v;it+=bound.it;bisections++;complete&&=bound.converged;
  // Marge flottante conservatrice ; si le signe est ambigu, ne pas inventer de décision.
  if(bound.lo>1e-13){low=mid;pol=bound.policy;}else if(bound.hi< -1e-13){high=mid;}else {
   // Lemme 11 : croissance minimale de la chaîne acceptée de 1/2.
   // Le gain moyen ambigu borne donc l’écart de revenu par deux fois le résidu.
   low=Math.max(low,mid+2*Math.min(bound.lo,0)-1e-12);
   high=Math.min(high,mid+2*Math.max(bound.hi,0)+1e-12);
   break;
  }
  if(!bound.converged||bisections>=64)break;
 }
 const final=gainBounds(m,(low+high)/2,tol,maxIter,v);it+=final.it;complete&&=final.converged;let ev=evaluate(m,final.policy),fallback=evaluate(m,pol);
 if(fallback.rho>ev.rho){ev=fallback;}else pol=final.policy;
 const honesty=evaluate(m,honestPolicy(m));if(honesty.rho>ev.rho){ev=honesty;pol=honestPolicy(m);}
 const over=buildMDP(alpha,gamma,lmax,true),upper=gainBounds(over,low,tol,maxIter);it+=upper.it;
 complete&&=upper.converged&&ev.converged&&high-low<=eps;
 return {version:VERSION,method:'Sapirshtein et al. (option A)',alpha,gamma,lmax,eps,tol,maxIter,rho_hat:ev.rho,honest:alpha,honestCalculated:honesty.rho,gain:ev.rho-alpha,rho_lo:low,rho_hi:high,rho_ub:Math.min(1,low+2*Math.max(0,upper.hi)+1e-12),stationaryResidual:ev.stationaryResidual,upperGainResidual:upper.hi-upper.lo,n_states:m.N,bisections,iterations:it,seconds:(now()-start)/1000,complete,policy:m.states.map(([a,h,f],i)=>({a,h,fork:FORKS[f],action:ACTIONS[m.act[pol[i]]]}))};
}
