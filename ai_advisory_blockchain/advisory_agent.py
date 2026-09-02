import os
from itertools import combinations
from stock_universe import STOCK_UNIVERSE, RISK_FREE_RATE, MARKET_RETURN
from investor_profiles import INVESTOR_PROFILES

ALLOCATION_RULES = {
    "Conservative": ["PAYBOND", "PAYGOLD", "PAYRETAIL"],
    "Moderate": ["PAYRETAIL", "PAYINFRA", "PAYGOLD"],
    "Aggressive": ["PAYTECH", "PAYFIN", "PAYINFRA"],
}

def get_stock_data(ticker):
    """Local tool simulation: replaces a real market-data API."""
    return STOCK_UNIVERSE[ticker].copy()

def capm_return(beta):
    return RISK_FREE_RATE + beta * (MARKET_RETURN - RISK_FREE_RATE)

def portfolio_metrics(tickers, rho=0.3):
    w=1/3
    data=[get_stock_data(t) for t in tickers]
    returns=[capm_return(d['beta']) for d in data]
    sigmas=[d['std_dev'] for d in data]
    expected=sum(w*r for r in returns)
    variance=sum((w**2)*(s**2) for s in sigmas)
    variance += 2*sum(w*w*(rho*sigmas[i]*sigmas[j]) for i,j in combinations(range(3),2))
    return expected, variance, variance**0.5

def run_agent(profile):
    # THINK: prescribed risk-tier lookup; no model-generated allocation.
    tickers=ALLOCATION_RULES[profile['risk_tolerance']]
    # ACT: tool call for each security.
    market_data={t:get_stock_data(t) for t in tickers}
    # OBSERVE -> DECIDE: calculate CAPM return and portfolio risk, then apply escalation rule.
    expected, variance, std=portfolio_metrics(tickers)
    status='ESCALATED_TO_HUMAN_ADVISOR' if std>0.20 else 'FINALIZED'
    mock=os.getenv('MOCK_LLM','1')!='0'
    if mock:
        narrative=(f"For {profile['risk_tolerance']} investor {profile['investor_id']}, we recommend an allocation across "
                   f"{', '.join(tickers)} with an expected portfolio return of {expected:.1%} and volatility of {std:.1%}.")
    else:
        narrative=(f"For {profile['risk_tolerance']} investor {profile['investor_id']}, the prescribed allocation across "
                   f"{', '.join(tickers)} targets {expected:.1%} expected return with {std:.1%} volatility.")
    return {**profile,'tickers':tickers,'market_data':market_data,'capm_expected_return':expected,'variance':variance,'portfolio_std':std,'status':status,'narrative':narrative}

if __name__=='__main__':
    import json
    results=[run_agent(p) for p in INVESTOR_PROFILES]
    print(json.dumps(results,indent=2))
    with open('agent_run.md','w') as f:
        f.write('# Advisory Agent Run — MOCK_LLM default\n\n')
        for r in results:
            f.write(f"## {r['investor_id']} — {r['risk_tolerance']}\n")
            f.write(f"Think allocation: {', '.join(r['tickers'])} (equal 1/3 weights).\n\n")
            f.write(f"Act tool calls: {', '.join(r['market_data'])}.\n\n")
            f.write(f"Observe/decide: CAPM return {r['capm_expected_return']:.2%}; variance {r['variance']:.6f}; std dev {r['portfolio_std']:.2%}; status **{r['status']}**.\n\n")
            f.write(f"Narrative: {r['narrative']}\n\n")
