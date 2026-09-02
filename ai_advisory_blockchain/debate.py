from stock_universe import STOCK_UNIVERSE

def debate(ticker='PAYTECH'):
    d=STOCK_UNIVERSE[ticker]; r=d['analyst_expected_return']; b=d['beta']; s=d['std_dev']
    bull=f"With an illustrative analyst expected return of {r:.1%} against a beta of {b:.2f}, {ticker} offers attractive upside if growth expectations are realised."
    bear=f"The beta of {b:.2f} and standard deviation of {s:.1%} imply meaningful market sensitivity and volatility, so downside can be material."
    synth=f"Bull case: {bull} Bear case: {bear} The balanced view is to treat {ticker} as a higher-risk allocation and size it according to investor tolerance rather than relying on the headline return alone."
    return {'ticker':ticker,'bull':bull,'bear':bear,'synthesizer':synth}

if __name__=='__main__':
    import json
    out=debate('PAYTECH'); print(json.dumps(out,indent=2)); open('debate_run.md','w').write('# Multi-Agent Debate — MOCK_LLM\n\n'+f"**Ticker:** {out['ticker']}\n\n**Bull:** {out['bull']}\n\n**Bear:** {out['bear']}\n\n**Synthesizer:** {out['synthesizer']}\n")
