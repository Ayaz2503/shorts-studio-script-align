"""Conservative phrase alignment for a script-first Reels. No model or image calls."""

from difflib import SequenceMatcher

from collections import Counter

import math,re

TOKEN=re.compile(r"[а-яёa-z0-9]+",re.I)

FILLERS={"эм","эмм","э","ээ","эээ","короче"}

ALIASES={
    "лисы":"рилс","рилсы":"рилс","рилсов":"рилс","рилс":"рилс",
    "листает":"листать","перелистывает":"листать","пролистать":"листать",
    "вторая":"второй","второе":"второй",
    "движение":"движение","движения":"движение",
    "субтитры":"субтитры","субтитров":"субтитры",
}

def norm(s):
    return [ALIASES.get(w,w) for w in TOKEN.findall(s.lower().replace("ё","е"))]

def phrases(script):
    script=re.sub(r"(?m)^\s*(?:\d+[.)]\s+|[-•]\s+)","",script)
    chunks=re.split(r"(?<=[.!?…])(?:[»”\"])?\s+|\n+",script)
    return [c.strip(" «»“”\"") for c in chunks if norm(c)]

def units_for(analysis, script):
    wanted=phrases(script)
    if not wanted or len(wanted)>40:raise ValueError("Введите от 1 до 40 реплик сценария")
    banks=[]
    for src in analysis["sources"]:
        dur=float(src["info"]["duration"])
        words=[]
        for w in src.get("words",[]):
            ts,te=float(w["start"]),float(w["end"])
            ns=norm(w["word"])
            if ns and math.isfinite(ts) and math.isfinite(te) and 0<=ts<=te<=dur+.05:
                words.append((ts,min(te,dur),w["word"],ns))
        banks.append((src["source"],dur,words))
    chosen=[]; used=set()
    for pos,line in enumerate(wanted,1):
        need=norm(line); n=len(need); allowed=Counter(need); best=None
        for source,dur,words in banks:
            for i,first in enumerate(words):
                if not set(first[3]).intersection(need):continue
                for j in range(i,min(len(words),i+n+5)):
                    last=words[j]
                    if last[1]-first[0]>max(9,n*1.35+4):break
                    if need[-1] not in last[3] and (len(need[-1])<5 or max(SequenceMatcher(None,need[-1],q).ratio() for q in last[3])<.80):continue
                    span=words[i:j+1]
                    if any((source,k) in used for k in range(i,j+1)):continue
                    heard=[t for w in span for t in w[3]]
                    matcher=SequenceMatcher(None,need,heard,autojunk=False)
                    matched=sum(x.size for x in matcher.get_matching_blocks())
                    exact_single=n==1 and heard==need
                    if n==1 and not exact_single:continue
                    if n>1 and (matched/n<.55 or matched/len(heard)<.62):continue
                    leftovers=Counter(heard)-allowed
                    if sum(leftovers.values())>max(2,n//3):continue
                    bad=sum(leftovers[x] for x in FILLERS)
                    repeats=sum(c for w,c in leftovers.items() if allowed[w] and w not in ('и','в','на','а'))
                    speech=sum(max(0,min(w[1]-w[0],.85)) for w in span)
                    gap=max(0,last[1]-first[0]-speech)
                    key=(round((2*matched/(n+len(heard))) - .038*bad - .07*repeats - min(gap,9)*.010,5),matched,-len(heard),first[0])
                    if best is None or key>best[0]:best=(key,source,dur,words,i,j,line)
        if best is None:raise ValueError(f"В дублях не найдена реплика {pos}: «{line[:100]}». Добавьте дубль или поправьте текст.")
        _,source,dur,words,i,j,line=best
        used.update((source,k) for k in range(i,j+1))
        pieces=[];start_i=i
        for k in range(i,j+1):
            if k<j and words[k+1][0]-words[k][1]<=.32:continue
            a,b=words[start_i][0],words[k][1]
            left=words[start_i-1][1] if start_i else 0
            right=words[k+1][0] if k+1<len(words) else dur
            a=max(0,a-.065,(left+a)/2 if left<=a else a)
            b=min(dur,b+.075,(right+b)/2 if right>=b else b)
            if b-a>=.10:pieces.append(dict(source=source,start=round(a,6),end=round(b,6)))
            start_i=k+1
        if not pieces:raise ValueError(f"У реплики {pos} нет пригодных таймкодов.")
        chosen.append(dict(id=f"R{pos:02d}",source=source,start=pieces[0]["start"],end=pieces[-1]["end"],
            text=" ".join(w[2] for w in words[i:j+1]),script=line,speech=True,pieces=pieces))
    if sum(len(x["pieces"]) for x in chosen)>60:raise ValueError("Сценарий дал больше 60 склеек; сократите исходный текст.")
    return chosen

def caption_words(analysis,cuts,fps):
    source_words={s["source"]:s["words"] for s in analysis["sources"]}
    offset=0
    out=[]
    correct_rils="рилс" in norm(analysis["spoken_script"])
    for cut in cuts:
        a,b=float(cut["start"]),float(cut["end"])
        length=max(1,round((b-a)*fps))/fps
        for w in source_words[cut["source"]]:
            if w["start"]>=a-.025 and w["end"]<=b+.025:
                word=str(w["word"])[:120]
                if correct_rils and word.lower()=="лисы":word="рилсы"
                start=offset+max(0,w["start"]-a)
                end=offset+min(length,w["end"]-a)
                if start<end:out.append(dict(word=word,start=start,end=end))
        offset+=length
    return out
