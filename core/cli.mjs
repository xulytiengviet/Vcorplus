import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {parsePAP,parseUD} from './vlir.mjs';
const [format,path,metadataPath]=process.argv.slice(2);
if(!['pap','ud'].includes(format)||!path||!metadataPath)throw Error('Usage: node core/cli.mjs pap|ud sentence.txt metadata.json');
const raw=readFileSync(path);const meta=JSON.parse(readFileSync(metadataPath,'utf8'));const hash=createHash('sha256').update(raw).digest('hex');if(meta.provenance?.sha256!==hash)throw Error('Source SHA-256 mismatch');
const payload=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(raw);if(payload.startsWith('\uFEFF'))throw Error('BOM unsupported by this CLI profile');
console.log(JSON.stringify((format==='pap'?parsePAP:parseUD)(payload,meta),null,2));
