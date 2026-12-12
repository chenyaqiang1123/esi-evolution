// Static finite probability tables; no live agents.
function study(){
 const p=.25;
 const patterns=Array.from({length:8},(_,i)=>[i&1,(i>>1)&1,(i>>2)&1]);
 function evalDist(w){let s=0,m=[0,0,0],pairs=[0,0,0],majority=0;for(const x of patterns){const a=w(x);if(a< -1e-12)throw Error("negative");s+=a;for(let j=0;j<3;j++)m[j]+=a*x[j];pairs[0]+=a*x[0]*x[1];pairs[1]+=a*x[0]*x[2];pairs[2]+=a*x[1]*x[2];if(x.reduce((a,b)=>a+b,0)>=2)majority+=a}if(Math.abs(s-1)>1e-12)throw Error("normalization");return {marginal:m,pairwise:pairs,majorityError:majority,correlation:(pairs[0]-m[0]*m[1])/Math.sqrt(m[0]*(1-m[0])*m[1]*(1-m[1]))}}
 const iid=x=>x.reduce((a,b)=>a*(b?p:1-p),1);
 const common=x=>x.every(v=>v===1)?p:x.every(v=>v===0)?1-p:0;
 const mixture=[0,.25,.5,.75,1].map(rho=>({rho,...evalDist(x=>(1-rho)*iid(x)+rho*common(x))}));
 const higher=[0,1/64,1/16].map(t=>{const q=[7/16-t,3/8+3*t,3/16-3*t,t];return {t,countProbabilities:q,...evalDist(x=>{const k=x.reduce((a,b)=>a+b,0);return q[k]/[1,3,3,1][k]})}});
 const xor=[];for(const a of [0,1])for(const b of [0,1])xor.push({a,b,y:a^b});
 function risk(keys){const g=new Map();for(const x of xor){const k=JSON.stringify(keys.map(y=>x[y]));const v=g.get(k)||[0,0];v[x.y]++;g.set(k,v)}return [...g.values()].reduce((a,v)=>a+Math.min(...v),0)/xor.length}
 const xorResult={aOnly:risk(["a"]),bOnly:risk(["b"]),joint:risk(["a","b"]),constantPredictions:risk([])};
 let checks=0;function check(x){if(!x)throw Error("check "+checks);checks++}
 for(const r of mixture){check(Math.abs(r.majorityError-((1-r.rho)*5/32+r.rho/4))<1e-12);check(Math.abs(r.correlation-r.rho)<1e-12)}
 for(const r of higher){check(r.marginal.every(x=>Math.abs(x-p)<1e-12));check(r.pairwise.every(x=>Math.abs(x-p*p)<1e-12));check(Math.abs(r.majorityError-(3/16-2*r.t))<1e-12)}
 check(xorResult.aOnly===.5);check(xorResult.bOnly===.5);check(xorResult.joint===0);check(xorResult.constantPredictions===.5);
 return {p,mixture,higher,xorResult,checks,illustrativeCost:{individual:1,group:3.5,independentGain:3/32,breakEvenLambda:(3/32)/2.5}};
}
console.log(JSON.stringify(study(),null,2));
