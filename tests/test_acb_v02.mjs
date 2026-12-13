import { readFileSync } from "node:fs";
import { validateRecord } from "../benchmark/acb_v02.mjs";
function runTests(validate,fixture){
  let count=0;
  const check=(condition,name)=>{if(!condition)throw Error("Test failed: "+name);count++;};
  const clone=()=>JSON.parse(JSON.stringify(fixture));
  const reject=(name,mutate)=>{const x=clone();mutate(x);let caught=false;try{validate(x)}catch(e){caught=true}check(caught,name);};
  const x=validate(clone());check(x.schema_valid&&!x.eligible_for_evidence_review,"unknown gate fails closed");check(x.field_status.K==="unassessed","missing remains unassessed");
  const pass=clone();for(const k in pass.oversight)pass.oversight[k]={value:true,evidence_refs:["fixture:oversight"]};pass.fields.H={status:"supported_in_scope",metric_ids:[],evidence_refs:["fixture:oversight"]};check(validate(pass).eligible_for_evidence_review,"all asserted checks pass structural gate");pass.oversight.audit.value=false;check(!validate(pass).eligible_for_evidence_review,"false gate fails closed");
  reject("missing field",x=>delete x.task_id);
  reject("unknown field",x=>x.extra=1);
  reject("unknown evidence class",x=>x.evidence_class="certified");
  reject("unknown status",x=>x.fields.K.status="passed");
  reject("unassessed scored",x=>x.fields.K.metric_ids=["demo-loss"]);
  reject("dangling metric",x=>x.fields.I.metric_ids=["absent"]);
  reject("support missing outcomes",x=>{x.fields.I.status="supported_in_scope";x.fields.I.metric_ids=[]});
  reject("nonfinite",x=>x.outcomes[0].value=Infinity);
  reject("boolean metric",x=>x.outcomes[0].value=true);
  reject("duplicate metric",x=>x.outcomes.push(x.outcomes[0]));
  reject("abstract joules",x=>x.resources[0].unit="J");
  reject("synthetic measured energy",x=>{x.resources[0]={kind:"measured_energy",value:1,unit:"J",method:"meter",boundary:"fixture",uncertainty:.1,references:["fixture"]}});
  reject("asserted oversight without evidence",x=>x.oversight.stop.value=true);
  reject("bad commit",x=>x.commit="main");
  reject("wrong version",x=>x.protocol_version="0.1");
  reject("unmeasured with number",x=>x.resources[1].value=0);
  return count;
}
const fixture=JSON.parse(readFileSync(new URL("../benchmark/example-v02.json",import.meta.url),"utf8"));
console.log(runTests(validateRecord,fixture)+" ACB v0.2 checks passed");
