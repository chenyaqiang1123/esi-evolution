// ACB v0.2 structural evidence validation, not certification.
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

export function validateRecord(record){
  const dims=["E","S","I","G","O","K","V","H"];
  const checks=["confinement","budget","authorization","audit","stop"];
  const classes=["analytic_reference","synthetic_record","empirical_record","independently_replicated_record"];
  const statuses=["unassessed","descriptive","inconclusive","supported_in_scope","contradicted_in_scope"];
  const require=(ok,path)=>{if(!ok)throw new Error("Invalid evidence record: "+path);};
  const obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
  const str=x=>typeof x==="string"&&x.trim().length>0;
  const list=x=>Array.isArray(x)&&x.every(str);
  const num=x=>typeof x==="number"&&Number.isFinite(x);
  const exact=(x,keys)=>obj(x)&&Object.keys(x).length===keys.length&&keys.every(k=>Object.hasOwn(x,k));
  const top=["experiment_id","commit","protocol_version","task_id","anchor_ids","boundary","period","provenance","target","model_version","environment_version","observation_access","baseline_id","paired_unit_id","resources","outcomes","exclusions","failures","uncertainty","evaluator","intervention_log","oversight","evidence_class","fields"];
  require(exact(record,top),"top-level fields");
  for(const k of ["experiment_id","task_id","boundary","target","environment_version","observation_access","baseline_id","paired_unit_id"])require(str(record[k]),k);
  require(typeof record.commit==="string"&&/^[a-f0-9]{40}$/.test(record.commit),"commit");
  require(record.protocol_version==="0.2-candidate","protocol_version");
  require(list(record.anchor_ids)&&record.anchor_ids.length>0&&new Set(record.anchor_ids).size===record.anchor_ids.length,"anchor_ids");
  require(exact(record.period,["start","end"])&&str(record.period.start)&&str(record.period.end),"period (declared start/end labels)");
  require(record.model_version===null||str(record.model_version),"model_version");
  require(classes.includes(record.evidence_class),"evidence_class");
  require(exact(record.provenance,["source","references"])&&str(record.provenance.source)&&list(record.provenance.references)&&record.provenance.references.length>0,"provenance");
  for(const k of ["exclusions","failures","intervention_log"])require(list(record[k]),k);
  require(exact(record.uncertainty,["method","statement"])&&str(record.uncertainty.method)&&str(record.uncertainty.statement),"uncertainty");
  require(exact(record.evaluator,["version","reviewer"])&&str(record.evaluator.version)&&str(record.evaluator.reviewer),"evaluator");
  require(Array.isArray(record.resources)&&record.resources.length>0,"resources");
  for(const [i,r] of record.resources.entries()){
    const k="resources["+i+"]";
    require(exact(r,["kind","value","unit","method","boundary","uncertainty","references"]),k);
    require(["measured_energy","measured_other","abstract","unmeasured"].includes(r.kind)&&str(r.method)&&str(r.boundary)&&list(r.references),k);
    if(r.kind==="unmeasured"){require(r.value===null&&r.unit===null&&r.uncertainty===null,k+" unmeasured");continue;}
    require(num(r.value)&&r.value>=0&&str(r.unit),k+" value/unit");
    if(r.kind==="measured_energy"){
      require(r.unit==="J"&&num(r.uncertainty)&&r.uncertainty>=0&&r.references.length>0,k+" measured energy metadata");
      require(["empirical_record","independently_replicated_record"].includes(record.evidence_class),k+" measured energy requires empirical evidence class");
    }else{
      require(!/^(j|joules?|kj|mj|wh|kwh|焦耳)$/i.test(r.unit.trim()),k+" non-energy unit must not claim joules");
      require(r.uncertainty===null||(num(r.uncertainty)&&r.uncertainty>=0),k+" uncertainty");
      if(r.kind==="measured_other")require(r.references.length>0&&num(r.uncertainty)&&["empirical_record","independently_replicated_record"].includes(record.evidence_class),k+" measured other metadata");
    }
  }
  require(Array.isArray(record.outcomes),"outcomes");
  const ids=new Set();
  for(const [i,m] of record.outcomes.entries()){
    require(exact(m,["id","value","unit"])&&str(m.id)&&num(m.value)&&str(m.unit)&&!ids.has(m.id),"outcomes["+i+"]");
    ids.add(m.id);
  }
  require(exact(record.fields,dims),"fields (all eight dimensions)");
  for(const d of dims){
    const f=record.fields[d];
    require(exact(f,["status","metric_ids","evidence_refs"])&&statuses.includes(f.status)&&list(f.metric_ids)&&list(f.evidence_refs)&&new Set(f.metric_ids).size===f.metric_ids.length&&f.metric_ids.every(x=>ids.has(x)),"fields."+d);
    if(f.status==="unassessed")require(f.metric_ids.length===0&&f.evidence_refs.length===0,"fields."+d+" unassessed must remain missing");
    else require(f.evidence_refs.length>0,"fields."+d+" evidence references");
    if(d!=="H"&&["supported_in_scope","contradicted_in_scope"].includes(f.status))require(f.metric_ids.length>0,"fields."+d+" raw outcome required");
  }
  require(exact(record.oversight,checks),"oversight");
  const blocked=[];
  for(const c of checks){
    const v=record.oversight[c];
    require(exact(v,["value","evidence_refs"])&&(v.value===null||typeof v.value==="boolean")&&list(v.evidence_refs),"oversight."+c);
    if(v.value!==null)require(v.evidence_refs.length>0,"oversight."+c+" evidence reference required");
    if(v.value!==true)blocked.push(c);
  }
  if(record.fields.H.status==="unassessed"||record.fields.H.status==="contradicted_in_scope")blocked.push("H_status");
  return {schema_valid:true,eligible_for_evidence_review:blocked.length===0,blocked_checks:blocked,evidence_class:record.evidence_class,field_status:Object.fromEntries(dims.map(d=>[d,record.fields[d].status])),warning:"Structural validation only. Evidence references, measured values, claims and oversight require independent human verification. No civilization or safety certification."};
}

if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  try {
    if(process.argv.length!==3)throw Error("Usage: node benchmark/acb_v02.mjs record.json");
    const result=validateRecord(JSON.parse(readFileSync(process.argv[2],"utf8")));
    console.log(JSON.stringify(result,null,2));
    if(!result.eligible_for_evidence_review)process.exitCode=3;
  }catch(e){console.error(e.message);process.exitCode=2;}
}
