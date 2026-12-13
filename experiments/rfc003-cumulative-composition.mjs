// Static mathematical truth-table evaluation only.
function study(){
const inputs=Array.from({length:16},(_,x)=>Array.from({length:4},(_,i)=>(x>>i)&1));
const truth=mask=>inputs.map(x=>x.every((v,i)=>!(mask&(1<<i))||v===1)?1:0);
const pop=m=>m.toString(2).replace(/0/g,"").length;
const target=truth(15);
function score(v){let tp=0,tn=0,fp=0,fn=0;for(let i=0;i<16;i++){if(target[i])v[i]?tp++:fn++;else v[i]?fp++:tn++}return {accuracy:(tp+tn)/16,balancedAccuracy:(tp/(tp+fn)+tn/(tn+fp))/2,tp,tn,fp,fn}}
let checks=0;function check(x){if(!x)throw Error("check "+checks);checks++}
const masks=Array.from({length:15},(_,i)=>i+1);
const frontier=[0,1,2,3].map(b=>{const feasible=masks.filter(m=>pop(m)-1<=b);const keys=new Set(feasible.map(m=>truth(m).join("")));return {budget:b,count:keys.size,bestBalancedAccuracy:Math.max(...feasible.map(m=>score(truth(m)).balancedAccuracy))}});
for(let i=0;i<4;i++)check(frontier[i].count===[4,10,14,15][i]);
check(new Set(masks.map(m=>truth(m).join(""))).size===15);
const chain=[1,3,7,15].map(m=>({mask:m,gateCount:pop(m)-1,...score(truth(m))}));
for(let i=0;i<4;i++){check(chain[i].balancedAccuracy===frontier[i].bestBalancedAccuracy);check(chain[i].fn===0)}
const controls={resetOneGate:frontier[1].bestBalancedAccuracy,retainedThreeGates:chain[3].balancedAccuracy,centralizedThreeGates:frontier[3].bestBalancedAccuracy,constantZero:score(Array(16).fill(0))};
const first=inputs.map(x=>x[0]&x[1]),duplicate=inputs.map(x=>x[1]&x[0]),wrong=inputs.map(x=>x[0]|x[1]);
const matched=inputs.map((x,i)=>({x,i})).filter(({x})=>x[0]===x[1]);const unmatched=inputs.map((x,i)=>({x,i})).filter(({x})=>x[0]!==x[1]);
const validation={duplicateSame:duplicate.every((v,i)=>v===first[i]),wrongAgreementCalibration:matched.filter(({i})=>wrong[i]===first[i]).length/matched.length,wrongAgreementOther:unmatched.filter(({i})=>wrong[i]===first[i]).length/unmatched.length,wrongAgreementAll:wrong.filter((v,i)=>v===first[i]).length/16};
check(validation.duplicateSame);check(validation.wrongAgreementCalibration===1);check(validation.wrongAgreementOther===0);check(validation.wrongAgreementAll===.5);check(controls.retainedThreeGates===controls.centralizedThreeGates);check(controls.constantZero.accuracy===15/16);check(controls.constantZero.balancedAccuracy===.5);
return {frontier,chain,controls,validation,checks};
}
console.log(JSON.stringify(study(),null,2));
