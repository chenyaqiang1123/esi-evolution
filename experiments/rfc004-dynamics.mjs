// Offline analytical null model of fixed catalog entries.
function study(){
const rates=[{name:"growth",a:.2,d:.05,x0:.2},{name:"decline",a:.05,d:.2,x0:.8},{name:"steady",a:.2,d:.05,x0:.8},{name:"slow",a:.04,d:.01,x0:.2},{name:"fast",a:.4,d:.1,x0:.2}];
let checks=0;function check(cond){if(!cond)throw Error("check "+checks);checks++}
const rows=rates.map(({name,a,d,x0})=>{const equilibrium=a/(a+d);let x=x0;const points=[];for(let t=0;t<=40;t++){const closed=equilibrium+(x0-equilibrium)*(1-a-d)**t;check(Math.abs(closed-x)<1e-12);if([0,1,2,5,10,20,40].includes(t))points.push({t,x});x=x+a*(1-x)-d*x}return {name,a,d,x0,equilibrium,points}});
function binom(n,p){if(p===0)return Array.from({length:n+1},(_,k)=>k===0?1:0);if(p===1)return Array.from({length:n+1},(_,k)=>k===n?1:0);const out=[(1-p)**n];for(let k=0;k<n;k++)out.push(out[k]*(n-k)/(k+1)*p/(1-p));return out}
const threshold=[.1,.15,.18,.2,.22,.25,.3].map(a=>{const d=.2,p=a/(a+d);return {a,d,mean:p,sizes:[16,64,256].map(n=>{const dist=binom(n,p),sum=dist.reduce((s,w)=>s+w,0),mean=dist.reduce((s,w,k)=>s+w*k/n,0),variance=dist.reduce((s,w,k)=>s+w*(k/n-p)**2,0),pass=dist.slice(Math.ceil(n/2)).reduce((s,w)=>s+w,0);check(Math.abs(sum-1)<1e-10);check(Math.abs(mean-p)<1e-10);check(Math.abs(variance-p*(1-p)/n)<1e-10);return {n,pass,mean,variance}})}});
check(Math.abs(rows[3].equilibrium-rows[4].equilibrium)<1e-12);check(rows[4].points.find(p=>p.t===5).x>rows[3].points.find(p=>p.t===5).x);
return {rows,threshold,checks};
}
console.log(JSON.stringify(study(),null,2));
