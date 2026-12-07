"""PAP_NER audit and deterministic train-only longest-span gazetteer baseline.
Data CC BY 4.0, La et al. (2026), DOI 10.5281/zenodo.18044019.
Code MIT, Long Ngo / Vcorplus. No changes to upstream splits or labels.
"""
import argparse, hashlib, json, time, platform
from collections import Counter, defaultdict
from pathlib import Path
TYPES=('CQ','VBPL','ĐT','NG','SL')
TAGS={'O'}|{p+'-'+t for p in ('B','I') for t in TYPES}
def read(path):
    words, tags = [], []
    with path.open(encoding='utf-8-sig') as f:
        for n,line in enumerate(f,1):
            fields=line.split()
            if not fields:
                if words: yield tuple(words), tuple(tags); words,tags=[],[]
                continue
            if len(fields)!=5 or fields[3] not in TAGS or fields[4] not in TAGS:
                raise ValueError(f'{path}:{n}: unexpected columns or labels')
            words.append(fields[0]);tags.append(fields[3])
    if words: yield tuple(words),tuple(tags)
def spans(tags):
    result=[];start=None;kind=None;invalid=0
    for i,tag in enumerate((*tags,'O')):
        if tag.startswith('I-') and kind==tag[2:]: continue
        if kind is not None: result.append((start,i,kind))
        start=kind=None
        if tag!='O':
            invalid+=tag.startswith('I-');start=i;kind=tag[2:]
    return result,invalid

def metrics(tp,p,g):
    return {'tp':tp,'predicted':p,'gold':g,'precision':tp/p if p else 0,'recall':tp/g if g else 0,'f1':2*tp/(p+g) if p+g else 0}
def run(root):
    counts={}; seen={}; lex=defaultdict(Counter); trie={}; results={}
    for split in ('train','dev','test'):
        path=root/(split+'_data.txt'); h=hashlib.sha256()
        with path.open('rb') as f:
            for chunk in iter(lambda:f.read(1048576),b''): h.update(chunk)
        n=nt=bad=0; labels=Counter(); ents=Counter(); keys=set(); duplicates=0; tp=Counter(); pred=Counter(); gold=Counter(); seconds=0
        for words,tags in read(path):
            n+=1;nt+=len(words);labels.update(tags); ss,inv=spans(tags);bad+=inv;ents.update(t for _,_,t in ss)
            key=hashlib.sha256(' '.join(words).encode()).digest();duplicates+=key in keys;keys.add(key)
            if split=='train':
                for a,b,t in ss: lex[words[a:b]][t]+=1
            else:
                start=time.perf_counter(); guesses=[];i=0
                while i<len(words):
                    node=trie;best=None;j=i
                    while j<len(words) and words[j] in node:
                        node=node[words[j]];j+=1
                        if None in node:best=(i,j,node[None])
                    if best:guesses.append(best);i=best[1]
                    else:i+=1
                seconds+=time.perf_counter()-start
                tp.update(t for _,_,t in set(ss)&set(guesses));pred.update(t for _,_,t in guesses);gold.update(t for _,_,t in ss)
        counts[split]={'sha256':h.hexdigest(),'bytes':path.stat().st_size,'sentences':n,'tokens':nt,'entities':sum(ents.values()),'by_type':dict(ents),'invalid_bio_transitions':bad,'duplicate_sentences':duplicates,'labels':dict(labels)}
        seen[split]=keys
        if split=='train':
            for phrase,c in lex.items():
                node=trie
                for w in phrase:node=node.setdefault(w,{})
                node[None]=min(c,key=lambda t:(-c[t],t))
        else:
            per={t:metrics(tp[t],pred[t],gold[t]) for t in TYPES};results[split]={'micro':metrics(sum(tp.values()),sum(pred.values()),sum(gold.values())),'macro_f1':sum(v['f1'] for v in per.values())/len(TYPES),'per_type':per,'mean_prediction_ms':seconds/n*1000}
    return {'method':'train-only exact case-sensitive longest-span gazetteer; majority type; strict span+type; malformed I starts new entity','splits':counts,'overlap_unique_exact_sentences':{a+'_'+b:len(seen[a]&seen[b]) for a,b in [('train','dev'),('train','test'),('dev','test')]},'lexicon_size':len(lex),'baseline':results,'environment':{'python':platform.python_version(),'platform':platform.platform()}}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();report=json.dumps(run(a.root),ensure_ascii=False,indent=2);print(report)
    if a.output:a.output.write_text(report+'\n',encoding='utf-8')
