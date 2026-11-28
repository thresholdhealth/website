import re, sys, statistics as st
def body(path, proposal=False):
    t=open(path).read()
    if proposal:
        t=t.split('References')[0]
        lines=[l for l in t.split('\n') if l.strip() and not l.strip().startswith('-') and '  ' not in l.strip()[:3] and len(l.split())>12]
        t='\n\n'.join(lines)
    return t
def stats(t):
    paras=[p for p in re.split(r'\n\s*\n',t) if len(p.split())>8]
    sents=[s for s in re.split(r'(?<=[.!?])\s+(?=[A-Z"“])',' '.join(paras)) if len(s.split())>2]
    w=[len(s.split()) for s in sents]
    words=re.findall(r"[A-Za-z']+",t.lower()); n=len(words)
    hedges=sum(words.count(h) for h in ['may','might','suggest','suggests','likely','about','around','often','largely','could','uncertain'])
    fp=sum(words.count(h) for h in ['i','we','our','my'])
    punchy=sum(1 for x in w if x<=7)
    return dict(words=n,sent_mean=round(st.mean(w),1),sent_median=st.median(w),sent_over30=f"{round(100*sum(x>30 for x in w)/len(w))}%",short_sents_le7=f"{round(100*punchy/len(w))}%",para_mean_words=round(st.mean(len(p.split()) for p in paras)),sents_per_para=round(len(sents)/len(paras),1),hedges_per_1000=round(1000*hedges/n,1),first_person_per_1000=round(1000*fp/n,1),colons_per_1000=round(1000*t.count(':')/n,1),brackets_per_1000=round(1000*t.count('(')/n,1))
a=stats(body(sys.argv[1],True)); b=stats(body(sys.argv[2]))
print(f"{'measure':24}{'proposal':>12}{'draft':>12}")
for k in a: print(f"{k:24}{str(a[k]):>12}{str(b[k]):>12}")
