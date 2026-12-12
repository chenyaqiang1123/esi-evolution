// Ideal series RLC. Analytic solution, finite-grid exact risk; no laboratory measurements.
function runRLC(){
 const L=1, states=[];
 for(const E of [.5,2])for(const R of [0,.5,1])for(const C of [1,2])for(const v of [-.25,.25])for(const d of [-1,1])states.push({E,R,C,v,d,i:d*Math.sqrt((2*E-C*v*v)/L)});
 function transition(x,t){
  const a=x.R/(2*L), b=Math.sqrt(1/(L*x.C)-a*a), f=Math.exp(-a*t), s=Math.sin(b*t), c=Math.cos(b*t);
  return {v:f*(x.v*c+(x.i/x.C+a*x.v)*s/b),i:f*(x.i*c-(x.v/L+a*x.i)*s/b)};
 }
 function stored(x,t){const y=transition(x,t);return (x.C*y.v*y.v+L*y.i*y.i)/2}
 const configs={A:["E","R","C","v"],B:["E","R","C","v","d"],B_noE:["R","C","v","d"],B_noS:["E","v","d"],B_noI:["E","R","C"],C:["E","R","C","v","i"],C_noE:["R","C","v","i"]};
 const rows=[.25,.5,1,2].map(t=>({t,...Object.fromEntries(Object.entries(configs).map(([name,keys])=>{
  const g=new Map();for(const x of states){const z=JSON.stringify(keys.map(k=>x[k]));if(!g.has(z))g.set(z,[]);g.get(z).push(transition(x,t).v)}
  let error=0,spread=0;for(const y of g.values()){const avg=y.reduce((a,b)=>a+b,0)/y.length;error+=y.reduce((a,b)=>a+(b-avg)**2,0);spread=Math.max(spread,Math.max(...y)-Math.min(...y))}
  return [name,{mse:error/states.length,maxSpread:spread,groups:g.size}]
 }))}));
 const selected={R:1,C:1,v:0,i:1};
 const energy=[0,.25,.5,1,2,4,8].map(t=>({t,stored:stored(selected,t),determinant:Math.exp(-selected.R*t/L)}));
 const noise=[.05,.1,.25,.5,1,2].map(dt=>{const a=transition({...selected,v:1,i:0},dt).v,b=transition(selected,dt).v;return {dt,a,b,noiseAmplification:Math.sqrt(1+a*a)/Math.abs(b),currentRMSE:0.01*Math.sqrt(1+a*a)/Math.abs(b)}});
 const pair=[{R:1,C:1,v:1,i:0},{R:1,C:1,v:0,i:1}].map(x=>({initial:x,energyAt1:stored(x,1)}));
 let maxInitialResidual=0,maxBalanceResidual=0;
 for(const x of states){maxInitialResidual=Math.max(maxInitialResidual,Math.abs(stored(x,0)-x.E));for(const t of [0,.25,.5,1,2]){const y=transition(x,t);const dv=y.i/x.C,di=(-y.v-x.R*y.i)/L;maxBalanceResidual=Math.max(maxBalanceResidual,Math.abs(x.C*y.v*dv+L*y.i*di+x.R*y.i*y.i))}}
 for(const row of rows){if(row.B.mse!==0||row.C.mse!==0||row.C_noE.mse!==0||row.A.mse<=0||row.B_noE.mse<=0||row.B_noS.mse<=0||row.B_noI.mse<=0)throw Error("ablation failed")}
 if(maxInitialResidual>1e-12||maxBalanceResidual>1e-12||energy.some((x,i)=>i&&x.stored>energy[i-1].stored+1e-12))throw Error("balance failed");
 return {states:states.length,rows,energy,noise,pair,maxInitialResidual,maxBalanceResidual};
}
console.log(JSON.stringify(runRLC(),null,2));
