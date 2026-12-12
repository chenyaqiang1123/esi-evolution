// Offline finite RC identification, no live control.
function run(){
 const n=8,sigma=.1;
 function binom(n,k){let z=1;for(let j=1;j<=k;j++)z=z*(n-j+1)/j;return z}
 const cases=[["stationary",.8,.8],["small_shift",.8,.78],["large_shift",.8,.4]];
 const results=cases.map(([name,a,b])=>{
  const risk={frozen:0,pooled:0,recent:0,oracle:0}, energyRisk={frozen:0,pooled:0,recent:0,oracle:0};let prob=0;
  for(let k=0;k<=n;k++)for(let j=0;j<=n;j++){
   const w=binom(n,k)*binom(n,j)/2**(2*n);prob+=w;
   const m1=a+sigma*(2*k-n)/n,m2=b+sigma*(2*j-n)/n;
   const est={frozen:m1,pooled:(m1+m2)/2,recent:m2,oracle:b};
   for(const [key,v] of Object.entries(est)){risk[key]+=w*(v-b)**2;energyRisk[key]+=w*(.5*v*v-.5*b*b)**2}
  }
  const exact={frozen:(a-b)**2+sigma*sigma/n,pooled:(a-b)**2/4+sigma*sigma/(2*n),recent:sigma*sigma/n,oracle:0};
  for(const k of Object.keys(exact))if(Math.abs(risk[k]-exact[k])>1e-12)throw Error(name+" "+k);
  if(Math.abs(prob-1)>1e-12)throw Error("probability");
  return {name,a,b,R1:-1/Math.log(a),R2:-1/Math.log(b),energy1:.5*a*a,energy2:.5*b*b,risk,energyRisk,exact,prob};
 });
 const threshold=Math.sqrt(2*sigma*sigma/n);
 return {n,sigma,threshold,results};
}
console.log(JSON.stringify(run(),null,2));
