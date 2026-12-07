// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Dai-Long Ngo-Hoàng (Long Ngo)
const TYPES=["CQ","VBPL","ĐT","NG","SL"];
const UPOS=["ADJ","ADP","ADV","AUX","CCONJ","DET","INTJ","NOUN","NUM","PART","PRON","PROPN","PUNCT","SCONJ","SYM","VERB","X"];
function ensure(ok,msg){if(!ok)throw new Error(msg)}

function scalar(s){return typeof s==="string"&&!/[\uD800-\uDFFF]/u.test(s)}

function cp(s){return Array.from(s)}

function nonempty(s){return scalar(s)&&s.trim().length>0}

function validate(d){
  const errors=[];const check=(ok,msg)=>{if(!ok)errors.push(msg)};
  if(!d||typeof d!=="object"||Array.isArray(d))return ["VLIR object required"];
  check(d.schema_version==="2.0.0","VLR-001 schema_version");
  check(nonempty(d.record_id),"VLR-002 record_id");check(nonempty(d.document_id),"VLR-002 document_id");
  check(d.language==="vi"||d.language==="und"||d.language==="mul","L2-001 language");
  check(["Latn","Hani","Zyyy","Zzzz"].includes(d.script),"L2-001 script");
  check(d.normalization==="NFC"&&d.offset_unit==="unicode_codepoint","L1-001 representation");
  check(scalar(d.text)&&d.text===d.text.normalize("NFC"),"L1-002 NFC scalar");
  check(typeof d.source_payload==="string"&&scalar(d.source_payload),"VLR-003 source_payload");
  const p=d.provenance||{};for(const k of ["source_id","source_revision","license","source_locator"])check(nonempty(p[k]),"VLR-003 provenance."+k);
  check(/^[a-f0-9]{64}$/.test(p.sha256||""),"VLR-003 SHA-256 syntax");
  check(["train","dev","validation","test","unspecified"].includes(d.split),"L9-001 split");
  const a=d.annotations||{}, n=scalar(d.text)?cp(d.text).length:0, ts=Array.isArray(a.tokens)?a.tokens:[],ids=new Set();
  for(const key of ["tokens","pos","dependencies","entities","semantics","alignments"])check(Array.isArray(a[key]),"VLR-004 "+key);
  let end=0;const span=(s,e)=>Number.isInteger(s)&&Number.isInteger(e)&&s>=0&&s<e&&e<=n;
  for(const t of ts){if(!t||typeof t!=="object"){check(false,"L3-001 token object");continue}check(nonempty(t.id)&&!ids.has(t.id),"L3-001 unique token ID");ids.add(t.id);check(span(t.start,t.end)&&t.start>=end,"L3-002 token span/order");check(scalar(t.form)&&scalar(d.text)&&cp(d.text).slice(t.start,t.end).join("")===t.form,"L3-003 surface");end=t.end}
  const pos=new Set();for(const x of Array.isArray(a.pos)?a.pos:[]){check(!!x&&ids.has(x.token_id)&&!pos.has(x.token_id)&&nonempty(x.namespace)&&nonempty(x.tag),"L4-001 POS");if(x){pos.add(x.token_id);if(x.namespace==="UD:UPOS")check(UPOS.includes(x.tag),"L4-002 UPOS")}}
  const deps=Array.isArray(a.dependencies)?a.dependencies:[], heads=new Map();let roots=0;
  for(const x of deps){if(!x){check(false,"L5-001 dependency");continue}check(ids.has(x.token_id)&&!heads.has(x.token_id)&&(x.head_id===null||ids.has(x.head_id))&&x.head_id!==x.token_id&&nonempty(x.relation),"L5-001 dependency");heads.set(x.token_id,x.head_id);if(x.head_id===null)roots++}
  if(deps.length){check(deps.length===ts.length&&roots===1,"L5-002 complete tree/root");for(const id of heads.keys()){let cur=id;const visited=new Set();while(cur!==null&&heads.has(cur)&&!visited.has(cur)){visited.add(cur);cur=heads.get(cur)}check(cur===null,"L5-003 cycle/disconnected")}}
  for(const x of Array.isArray(a.entities)?a.entities:[]){check(!!x&&span(x.start,x.end)&&nonempty(x.namespace)&&nonempty(x.type),"L6-001 entity");if(x&&x.namespace==="PAP_NER")check(TYPES.includes(x.type),"L6-002 PAP type")}
  for(const key of ["semantics","alignments"])if(Array.isArray(a[key]))check(a[key].length===0,"L7/L8 unsupported nonempty annotation in core profile");
  return errors;
}

function assertValid(d){const e=validate(d);ensure(e.length===0,e.join("; "));return d}

function base(meta,payload,text,tokens){return {schema_version:"2.0.0",record_id:meta.record_id,document_id:meta.document_id,language:meta.language||"vi",script:meta.script||"Latn",normalization:"NFC",offset_unit:"unicode_codepoint",text,source_payload:payload,split:meta.split||"unspecified",provenance:meta.provenance,annotations:{tokens,pos:[],dependencies:[],entities:[],semantics:[],alignments:[]}}}

function makeTokens(forms){let offset=0;return forms.map((f,i)=>{const form=f.normalize("NFC"),start=offset;offset+=cp(form).length+1;return{id:String(i+1),form,start,end:offset-1}})}

function parsePAP(payload,meta,{repair=false}={}){
  ensure(scalar(payload)&&payload.trim().length>0,"PAP empty or invalid scalar");
  const lines=payload.trim().split(/\r?\n/);ensure(lines.every(x=>x.trim()),"PAP adapter expects one sentence block");
  const rows=lines.map((line,i)=>{const c=line.trim().split(/\s+/u);ensure(c.length===5,`PAP row ${i+1}: five columns`);ensure(c[3]==="O"||/^[BI]-(CQ|VBPL|ĐT|NG|SL)$/.test(c[3]),`PAP row ${i+1}: NER tag`);return c});
  const tokens=makeTokens(rows.map(c=>c[0].replaceAll("_"," "))),d=base(meta,payload,tokens.map(t=>t.form).join(" "),tokens);
  d.annotations.pos=rows.map((c,i)=>({token_id:tokens[i].id,namespace:"PAP_NER:POS",tag:c[1]}));let current=null;const warnings=[];
  for(let i=0;i<=rows.length;i++){const label=i===rows.length?"O":rows[i][3],type=label.slice(2);if(label.startsWith("I-")&&current&&current.type===type){current.end=tokens[i].end;continue}if(current)d.annotations.entities.push(current);current=null;if(label==="O")continue;if(label.startsWith("I-")){ensure(repair,`PAP orphan I at token ${i+1}`);warnings.push({token:i+1,label,action:"start_new_span"})}current={start:tokens[i].start,end:tokens[i].end,namespace:"PAP_NER",type}}
  d.adapter={name:"PAP_NER",version:"2.0.0",text_origin:"reconstructed_from_token_forms",warnings};
  return assertValid(d);
}

function parseUD(payload,meta){
  ensure(scalar(payload)&&payload.trim().length>0,"UD empty or invalid scalar");
  const lines=payload.trim().split(/\r?\n/);ensure(lines.every(x=>x.trim()),"UD adapter expects one sentence block");
  const rows=lines.filter(x=>!x.startsWith("#")).map((x,i)=>{const c=x.split("\t");ensure(c.length===10&&c[0]===String(i+1),"UD basic integer ID subset only; multiword/empty nodes unsupported");ensure(UPOS.includes(c[3]),"UD UPOS required");ensure(/^(0|[1-9][0-9]*)$/.test(c[6]),"UD basic HEAD required");return c});
  ensure(rows.length>0,"UD no token rows");
  const tokens=makeTokens(rows.map(c=>c[1])),d=base(meta,payload,tokens.map(t=>t.form).join(" "),tokens);
  d.annotations.pos=rows.map(c=>({token_id:c[0],namespace:"UD:UPOS",tag:c[3]}));
  d.annotations.dependencies=rows.map(c=>({token_id:c[0],head_id:c[6]==="0"?null:c[6],relation:c[7]}));
  d.adapter={name:"UD-basic",version:"2.0.0",text_origin:"reconstructed_from_token_forms",warnings:[]};return assertValid(d);
}

function exportSource(d){return assertValid(d).source_payload}
export {validate,assertValid,parsePAP,parseUD,exportSource};
