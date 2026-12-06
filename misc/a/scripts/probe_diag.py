import collections, json, os, random, sys
import numpy as np, spacy, torch
from transformers import AutoModelForMaskedLM, AutoTokenizer
P=os.path.expanduser("~/expert-language-pilot"); random.seed(1)
nlp=spacy.load("en_core_web_sm",disable=["ner"]); turns=json.load(open(P+"/out/turns_lexall.json"))
eps=sorted(turns)[:12]
WANT={"happy","afraid","love","angry","excited","proud","tired","sad","fear","hate","worried","beautiful","terrible","interesting","good","think","know","time","thing","model","table","water","big","new"}
occ=collections.defaultdict(list)
texts=[t for e in eps for n,t in turns[e] if n!="Lex Fridman" and len(t.split())>=8]
for doc in nlp.pipe(texts,batch_size=64):
    for s in doc.sents:
        for t in s:
            l=t.lemma_.lower()
            if l in WANT and len(occ[l])<40: occ[l].append((doc[s.start:t.i].text_with_ws,t.text,t.whitespace_+doc[t.i+1:s.end].text))
            elif t.pos_ in("DET","ADP") and random.random()<0.002: occ["<function>"].append((doc[s.start:t.i].text_with_ws,t.text,t.whitespace_+doc[t.i+1:s.end].text))
tok=AutoTokenizer.from_pretrained("answerdotai/ModernBERT-base"); DEV="mps"
model=AutoModelForMaskedLM.from_pretrained("answerdotai/ModernBERT-base").eval().to(DEV); M=tok.mask_token
def kl(items,probe):
    out=[]
    for s in range(0,len(items),16):
        b=items[s:s+16]; lps=[]
        for txt in ([l+w+r+probe+M+"." for l,w,r in b],[l+M+r+probe+M+"." for l,w,r in b]):
            x=tok(txt,return_tensors="pt",padding=True,truncation=True,max_length=160).to(DEV)
            with torch.no_grad():
                lg=model(**x).logits; ism=x["input_ids"]==tok.mask_token_id
                idx=(ism.float()*torch.arange(ism.shape[1],device=DEV)).argmax(1)
                lps.append(torch.log_softmax(lg[torch.arange(len(b),device=DEV),idx].float(),-1))
        out+=((lps[0].exp()*(lps[0]-lps[1])).sum(1)).cpu().tolist()
    return np.array(out)
for probe in (" In other words, they felt "," It was a state of "," The feeling was one of "):
    print("PROBE:",probe)
    res={l:kl(v,probe) for l,v in occ.items() if len(v)>=8}
    thr=np.quantile(res["<function>"],0.95)
    for l in sorted(res,key=lambda l:-np.median(res[l])): print(f"   {l:<12} n={len(res[l]):>3} median KL {np.median(res[l]):.3f}  share above function-word 95th ({thr:.2f}): {np.mean(res[l]>thr):.2f}")
# what does the probe predict?
ex=occ["afraid"][:3]+occ["happy"][:2]
for l,w,r in ex:
    for txt in (l+w+r+" In other words, they felt "+M+".", l+M+r+" In other words, they felt "+M+"."):
        x=tok(txt,return_tensors="pt").to(DEV)
        with torch.no_grad(): lg=model(**x).logits[0]
        idx=(x["input_ids"][0]==tok.mask_token_id).nonzero()[-1,0]
        print("   ",txt[-110:].replace("\n"," "),"->",[tok.decode(i).strip() for i in lg[idx].topk(6).indices])
