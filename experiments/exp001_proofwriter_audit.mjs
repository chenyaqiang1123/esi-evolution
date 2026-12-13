// Offline audit of fixed, externally labeled records. No solver or agent.
import {readFileSync} from 'node:fs';
function audit(splits){
  const hist=xs=>{const h={};for(const x of xs)h[x]=(h[x]||0)+1;return h};
  const prefix="Based on the above information, is the following statement true, false, or unknown? ";
  const label={A:"T",B:"F",C:"U"},opp={T:"F",F:"T",U:"U"};
  const verbs={chases:"chase",eats:"eat",likes:"like",needs:"need",sees:"see",visits:"visit"};
  function parse(s){s=s.trim().replace(/\.$/,"");let m=s.match(/^(.+?) is (not )?([a-z]+)$/);if(m)return [JSON.stringify([m[1],"is",m[3]]),m[2]?"-":"+"];m=s.match(/^(.+?) does not (chase|eat|like|need|see|visit) (.+)$/);if(m)return [JSON.stringify([m[1],m[2],m[3]]),"-"];m=s.match(/^(.+?) (chases|eats|likes|needs|sees|visits) (.+)$/);if(m)return [JSON.stringify([m[1],verbs[m[2]],m[3]]),"+"];return null}
  function one(rows){
    const groups=new Map, skipped=[], pairs=[]; let signs=[], literalMatches=0, literalWrong=0, explicitNegMatches=0, explicitNegWrong=0;
    for(const r of rows){
      if(!r.question.startsWith(prefix)||!label[r.answer]||JSON.stringify(r.options)!==JSON.stringify(["A) True","B) False","C) Unknown"]))throw Error("unexpected "+r.id);
      const statement=r.question.slice(prefix.length), l=parse(statement);
      if(!l){skipped.push(r.id);continue}
      const [atom,sign]=l;signs.push(sign);const key=JSON.stringify([r.context,atom]);if(!groups.has(key))groups.set(key,[]);groups.get(key).push({id:r.id,sign,label:label[r.answer]});
      // Compare literal premises only, not conclusions of any rule.
      const facts=r.context.split(". ").filter(s=>!/^If |^All /.test(s)).map(parse).filter(Boolean);
      if(facts.some(f=>f[0]===atom&&f[1]===sign)){literalMatches++;if(r.answer!=="A")literalWrong++}
      if(facts.some(f=>f[0]===atom&&f[1]!==sign)){explicitNegMatches++;if(r.answer!=="B")explicitNegWrong++}
    }
    let minerrors=0,signedErrors=0,mixed=0;
    for(const group of groups.values()){
      const h=hist(group.map(x=>x.label));minerrors+=group.length-Math.max(...Object.values(h));if(Object.keys(h).length>1)mixed++;
      for(const sign of ["+","-"]){const g=group.filter(x=>x.sign===sign);if(g.length)signedErrors+=g.length-Math.max(...Object.values(hist(g.map(x=>x.label))))}
      for(const a of group.filter(x=>x.sign==="+"))for(const b of group.filter(x=>x.sign==="-"))pairs.push({positive:a.id,negative:b.id,labels:[a.label,b.label],consistent:opp[a.label]===b.label});
    }
    return {n:rows.length,labels:hist(rows.map(r=>label[r.answer])),contexts:new Set(rows.map(r=>r.context)).size,parsed:signs.length,unparsed:skipped,polarity:hist(signs),unsigned_groups:groups.size,mixed_label_groups:mixed,negation_pairs:pairs.length,pair_labels:hist(pairs.map(p=>p.labels.join("/"))),consistent_pairs:pairs.filter(p=>p.consistent).length,unsigned_min_errors:minerrors,signed_min_errors:signedErrors,unknown_as_false_errors:rows.filter(r=>r.answer==="C").length,literalMatches,literalWrong,explicitNegMatches,explicitNegWrong,pairs};
  }
  let output={split_results:{},context_overlap:{}};
  for(const [name,rows] of Object.entries(splits))output.split_results[name]=one(rows);
  for(const a of Object.keys(splits))for(const b of Object.keys(splits))if(a<b){const ca=new Set(splits[a].map(r=>r.context));const cb=new Set(splits[b].map(r=>r.context));output.context_overlap[a+"/"+b]=[...ca].filter(c=>cb.has(c)).length}
  output.pooled=one(Object.values(splits).flat());return output;
}
const splits=Object.fromEntries(['train','dev','test'].map(n=>[n,JSON.parse(readFileSync(process.argv[2]+'/'+n+'.json','utf8'))]));
console.log(JSON.stringify(audit(splits),null,2));
