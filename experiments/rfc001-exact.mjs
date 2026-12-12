// RFC-001 exact finite enumeration; run: node experiments/rfc001-exact.mjs
// Uniform state/action prior; deterministic target, zero-one loss.
// E/S/I are abstract binary labels, not measurements of energy/structure/information.
function bits(n){return Array.from({length:2**n},(_,k)=>Array.from({length:n},(_,j)=>(k>>j)&1))}
function evaluate(states,features,outcome,actions=[0]){
 let error=0,diameter=0,groupsTotal=0;
 for(const u of actions){
  const groups=new Map();
  for(const x of states){
   const key=JSON.stringify(features(x));
   const y=JSON.stringify(outcome(x,u));
   if(!groups.has(key))groups.set(key,new Map());
   const g=groups.get(key);g.set(y,(g.get(y)||0)+1);
  }
  groupsTotal+=groups.size;
  for(const g of groups.values()){
   const counts=[...g.values()];
   error+=counts.reduce((a,b)=>a+b,0)-Math.max(...counts);
   if(g.size>1)diameter=1;
  }
 }
 return {error:error/(states.length*actions.length),diameter,groups:groupsTotal/actions.length};
}
function run(){
 const cases=[
  {name:"independent",states:bits(3),enc:x=>x,out:(x,u)=>x[0]&x[1]&x[2]},
  {name:"redundant",states:bits(2),enc:x=>[x[0],x[1],x[1]],out:x=>x[0]&x[1]},
  {name:"hidden",states:bits(4),enc:x=>x.slice(0,3),out:x=>(x[0]&x[1]&x[2])^x[3]},
  {name:"closed_controlled",states:bits(4),enc:x=>x.slice(0,3),out:(x,u)=>[x[0]^u,x[1]^x[0],x[2]^x[1]],actions:[0,1]}
 ];
 const sets={ESI:[0,1,2],ES:[0,1],EI:[0,2],SI:[1,2]};
 const rows=cases.map(c=>({case:c.name,...Object.fromEntries(Object.entries(sets).map(([name,ix])=>[name,evaluate(c.states,x=>ix.map(j=>c.enc(x)[j]),c.out,c.actions)])),full:evaluate(c.states,x=>x,c.out,c.actions)}));
 const expected=[[0,1/8,1/8,1/8],[0,0,0,1/4],[.5,.5,.5,.5],[0,.5,.5,.5]];
 for(let j=0;j<rows.length;j++)for(const [i,k] of Object.keys(sets).entries())if(rows[j][k].error!==expected[j][i]||rows[j][k].diameter!==(expected[j][i]>0?1:0))throw Error("Unexpected result "+j+" "+k);
 if(rows.some(x=>x.full.error!==0))throw Error("Full state must predict exactly");
 return rows;
}
console.log(JSON.stringify(run(),null,2));
