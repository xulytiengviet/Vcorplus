import {validate,assertValid,parsePAP,parseUD,exportSource} from '../core/vlir.mjs';
function ensure(ok,msg){if(!ok)throw new Error(msg)}
function cp(s){return Array.from(s)}
function runTests(){
  const results=[];function test(name,fn){try{fn();results.push({name,pass:true})}catch(e){results.push({name,pass:false,error:String(e)})}}function rejects(fn){let failed=false;try{fn()}catch(e){failed=true}ensure(failed,"expected rejection")}
  const meta={record_id:"r1",document_id:"d1",split:"train",provenance:{source_id:"fixture",source_revision:"1",license:"MIT",source_locator:"fixture.txt",sha256:"0".repeat(64)}};
  const pap="Ủy_ban N B-NP B-CQ O\r\nnhân_dân N I-NP I-CQ B-CQ\r\n. CH O O O\r\n";
  const ud="# sent_id = fixture\n1\tTôi\t_\tPRON\t_\t_\t2\tnsubj\t_\t_\n2\tđọc\t_\tVERB\t_\t_\t0\troot\t_\t_\n";
  test("PAP source round-trip including CRLF and opaque fifth column",()=>ensure(exportSource(parsePAP(pap,meta))===pap,"roundtrip"));
  test("PAP entity surface",()=>{const d=parsePAP(pap,meta),x=d.annotations.entities[0];ensure(cp(d.text).slice(x.start,x.end).join("")==="Ủy ban nhân dân","entity")});
  test("PAP orphan I strict reject",()=>rejects(()=>parsePAP("a N O I-CQ O",meta)));
  test("PAP orphan I repair recorded",()=>ensure(parsePAP("a N O I-CQ O",meta,{repair:true}).adapter.warnings.length===1,"repair"));
  test("PAP malformed row rejected",()=>rejects(()=>parsePAP("a N O O",meta)));
  test("PAP blank rejected",()=>rejects(()=>parsePAP("",meta)));
  test("PAP unknown primary tag rejected",()=>rejects(()=>parsePAP("a N O B-UNKNOWN O",meta)));
  test("UD basic source round-trip",()=>ensure(exportSource(parseUD(ud,meta))===ud,"UD roundtrip"));
  test("UD tree root",()=>ensure(parseUD(ud,meta).annotations.dependencies.filter(x=>x.head_id===null).length===1,"root"));
  test("UD unsupported multiword rejected",()=>rejects(()=>parseUD("1-2\ta\t_\t_\t_\t_\t_\t_\t_\t_",meta)));
  test("UD cycle rejected",()=>rejects(()=>parseUD("1\ta\t_\tNOUN\t_\t_\t2\tdep\t_\t_\n2\tb\t_\tNOUN\t_\t_\t1\tdep\t_\t_\n3\tc\t_\tNOUN\t_\t_\t0\troot\t_\t_",meta)));
  test("UD missing head rejected",()=>rejects(()=>parseUD(ud.replace("\t2\tnsubj","\t8\tnsubj"),meta)));
  test("NFC decomposed form",()=>{const d=parsePAP("a\u0301 N O O O",meta);ensure(d.text==="á"&&d.annotations.tokens[0].end===1,"NFC")});
  test("Non-BMP codepoint offset",()=>ensure(parsePAP("𠀀 N O O O",meta).annotations.tokens[0].end===1,"codepoint"));
  test("Unpaired surrogate rejected",()=>rejects(()=>parsePAP("\ud800 N O O O",meta)));
  test("Bad provenance hash rejected",()=>rejects(()=>parsePAP(pap,{...meta,provenance:{...meta.provenance,sha256:"bad"}})));
  test("Token surface mismatch rejected",()=>{const d=parsePAP(pap,meta);d.annotations.tokens[0].form="wrong";rejects(()=>assertValid(d))});
  test("Duplicate token ID rejected",()=>{const d=parsePAP(pap,meta);d.annotations.tokens[1].id=d.annotations.tokens[0].id;rejects(()=>assertValid(d))});
  test("Unsupported semantic annotation rejected",()=>{const d=parsePAP(pap,meta);d.annotations.semantics=[{}];rejects(()=>assertValid(d))});
  test("Bad split rejected",()=>rejects(()=>parsePAP(pap,{...meta,split:"all"})));
  return results;
}
const results=runTests(); console.log(JSON.stringify({passed:results.filter(x=>x.pass).length,total:results.length,results},null,2)); if(results.some(x=>!x.pass))process.exitCode=1;
