import os,re,json
from disclosure_snippets import DISCLOSURE_SNIPPETS

def extract_signals(snippet: str) -> dict:
    text=snippet.lower()
    flags=[]
    if 'litigation' in text: flags.append('litigation')
    if 'regulatory' in text or 'regulator' in text or 'data-localization' in text: flags.append('regulatory')
    if re.search(r'top\s+three\s+customers|customer[s]?\s+.*account.*revenue|concentration',text): flags.append('customer concentration')
    hedging=any(p in text for p in ['assuming','cautiously','visibility'])
    if 'confident' in text or 'approved' in text: sentiment='confident'
    elif hedging: sentiment='cautious'
    else: sentiment='neutral'
    return {'risk_flags':flags,'hedging_detected':hedging,'sentiment':sentiment}

if __name__=='__main__':
    results=[]
    for s in DISCLOSURE_SNIPPETS:
        doc=s.split(':',1)[0]; results.append({'doc_id':doc,**extract_signals(s)})
    json.dump(results,open('disclosure_outputs.json','w'),indent=2)
    with open('disclosure_run.md','w') as f:
        f.write('# Structured Disclosure Extraction — MOCK_LLM\n\n')
        for r in results:f.write(f"- **{r['doc_id']}** — risk_flags={r['risk_flags']}; hedging_detected={r['hedging_detected']}; sentiment={r['sentiment']}\n")
