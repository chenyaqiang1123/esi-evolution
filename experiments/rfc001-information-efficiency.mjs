// Passive Gaussian reference calculation; budget units are not joules.
function study(){
 const ns=[1,2,4,8,16,32,64], rhos=[0,.25,.75,1], prior=1, noise=1;
 function solve(A,b){A=A.map((r,i)=>[...r,b[i]]);let n=A.length;for(let k=0;k<n;k++){let p=k;for(let i=k+1;i<n;i++)if(Math.abs(A[i][k])>Math.abs(A[p][k]))p=i;[A[k],A[p]]=[A[p],A[k]];let d=A[k][k];if(Math.abs(d)<1e-12)throw Error("singular");for(let j=k;j<=n;j++)A[k][j]/=d;for(let i=0;i<n;i++)if(i!==k){let f=A[i][k];for(let j=k;j<=n;j++)A[i][j]-=f*A[k][j]}}return A.map(r=>r[n]);}
 let checks=0;
 const rows=rhos.flatMap(rho=>ns.map(n=>{const neff=n/(1+(n-1)*rho),risk=1/(1+neff),bits=.5*Math.log2(1+neff),cost=n;let ref=1/(1+1);if(rho<1){const A=Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>i===j?noise:noise*rho));ref=1/(1/prior+solve(A,Array(n).fill(1)).reduce((a,b)=>a+b,0))}if(Math.abs(risk-ref)>1e-10)throw Error("risk mismatch");checks++;return {rho,n,neff,risk,bits,cost,gain:1-risk,gainPerUnit:(1-risk)/cost,bitsPerUnit:bits/cost}}));
 const feasibility=rhos.map(rho=>({rho,limitRisk:rho===0?0:rho/(1+rho),minimumNForRiskPoint1:rho===0?9:null}));return {prior,noise,checks,rows,feasibility};
}
console.log(JSON.stringify(study(),null,2));
