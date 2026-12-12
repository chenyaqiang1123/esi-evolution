// Fixed finite probability tables. No live agents.
function study(){
const p=.25,configs=[["reset",0,0],["perfect",1,0],["erasure",.7,0],["distortion",1,.1],["both",.7,.1],["randomized",1,.5]];
let checks=0;
function evalOne(g,q,r){
let risk=0,majority=0,ref=0,norm=0;
const probs=Array.from({length:g},(_,a)=>{const s=q**a,c=.5+(.5-p)*(1-2*r)**a;return [1-s,s*c,s*(1-c)]});
function visit(a,w1,w0,score){if(a===g){const err=w1<w0-1e-15?1:w1>w0+1e-15?0:.5;risk+=w1*err;majority+=w1*(score<0?1:score>0?0:.5);ref+=.5*Math.min(w1,w0);norm+=w1;return}
const [z,c,e]=probs[a];if(z>0)visit(a+1,w1*z,w0*z,score);if(c>0||e>0){visit(a+1,w1*c,w0*e,score+1);visit(a+1,w1*e,w0*c,score-1)}}
visit(0,1,1,0);
if(Math.abs(norm-1)>1e-10||Math.abs(risk-ref)>1e-10||risk>p+1e-10||risk>majority+1e-10)throw Error("risk or normalization");
checks+=4;
return {g,expectedRecords:probs.reduce((s,x)=>s+x[1]+x[2],0),bayesRisk:risk,majorityRisk:majority,continuityGain:p-risk,normalization:norm};
}
const rows=configs.map(([name,q,r])=>({name,q,r,rows:[1,3,5,7,9].map(g=>evalOne(g,q,r))}));
for(const x of rows){for(const a of x.rows){if(x.name==="reset"||x.name==="randomized"){if(Math.abs(a.bayesRisk-p)>1e-10)throw Error("null");checks++}if(x.name==="perfect"){let ref=0;for(let k=(a.g+1)/2;k<=a.g;k++){let choose=1;for(let j=1;j<=k;j++)choose=choose*(a.g-j+1)/j;ref+=choose*p**k*(1-p)**(a.g-k)}if(Math.abs(ref-a.bayesRisk)>1e-10)throw Error("binomial");checks++}}}
return {p,checks,rows};
}
console.log(JSON.stringify(study(),null,2));
