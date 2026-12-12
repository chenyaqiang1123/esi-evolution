// Ideal classical harmonic oscillator, m=1 kg; fixed finite grid, analytic solution, no physical measurement.
function compute(){
const states=[];for(const E of [.5,2])for(const k of [1,4])for(const q of [-.25,.25])for(const d of [-1,1])states.push({E,k,q,d,p:d*Math.sqrt(2*E-k*q*q)});
const hs=[.25,.5,1];const configs={A:["E","k","q"],A_noE:["k","q"],A_noS:["E","q"],A_noI:["E","k"],B:["E","k","q","d"],B_noE:["k","q","d"],B_noS:["E","q","d"],B_noI:["E","k"],C:["E","k","q","p"],C_noE:["k","q","p"]};
function predict(x,t){const w=Math.sqrt(x.k);return x.q*Math.cos(w*t)+x.p/w*Math.sin(w*t)}
function evalConfig(keys,t){const groups=new Map();for(const x of states){const key=JSON.stringify(keys.map(k=>x[k]));if(!groups.has(key))groups.set(key,[]);groups.get(key).push(predict(x,t))}
let sq=0,max=0;for(const ys of groups.values()){const mu=ys.reduce((a,b)=>a+b,0)/ys.length;sq+=ys.reduce((a,y)=>a+(y-mu)**2,0);max=Math.max(max,Math.max(...ys)-Math.min(...ys))}return {mse:sq/states.length,maxSpread:max,groups:groups.size}}
return {states:states.length,rows:hs.map(t=>({t,...Object.fromEntries(Object.entries(configs).map(([k,v])=>[k,evalConfig(v,t)]))})),maxEnergyResidual:Math.max(...states.map(x=>Math.abs(.5*x.p*x.p+.5*x.k*x.q*x.q-x.E)))}
}
const result=compute();
for(const row of result.rows){if(row.B.mse!==0||row.C.mse!==0||row.C_noE.mse!==0||row.A.mse<=0||row.B_noE.mse<=0||row.B_noS.mse<=0||row.B_noI.mse<=0)throw Error("unexpected");}
if(result.maxEnergyResidual>1e-12)throw Error("energy residual");
console.log(JSON.stringify(result,null,2));
