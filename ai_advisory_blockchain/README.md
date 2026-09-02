# Part 3 — AI-Augmented FinTech Advisory & Blockchain Risk

The graded baseline runs with `MOCK_LLM` unset or set to `1`; therefore it makes no network calls and needs no API key.

## Run

```bash
cd ai_advisory_blockchain
python advisory_agent.py
python extract_disclosure.py
python debate.py
python dcf_calculator.py
```

## Advisory agent

The agent has explicit **Think → Act → Observe/Decide** stages. The allocation is prescribed exactly by risk tier and each security is retrieved through the local `get_stock_data(ticker)` tool. CAPM expected return uses beta only; the separate analyst expected return is deliberately excluded. Pairwise correlation is 0.3. Volatility above 20% escalates to `ESCALATED_TO_HUMAN_ADVISOR`.

Results: INV01 = 8.44% volatility, finalized; INV02 and INV04 = 12.57%, finalized; INV03 and INV05 = 20.58%, escalated.

## Structured extraction and debate

`extract_signals()` uses deterministic keyword/regex rules in mock mode and produces structured JSON-compatible outputs for all six disclosure snippets. `debate.py` demonstrates bull, bear and synthesizer agents using the selected ticker's actual beta, analyst reference return and standard deviation.

## DCF

The illustrative model starts from INR 100 million FCFF, fades growth from 12% to 6% over five years, and computes WACC from PAYINFRA beta 1.10, a 9% pre-tax cost of debt, 25% tax, and a 75/25 equity/debt structure. Base WACC is **11.89%**, terminal growth is **6.00%**, and the DCF enterprise value is approximately **INR 2.02 billion**. The 3×3 sensitivity table confirms WACC remains at least 1 percentage point above terminal growth in the worst-case cell.

## Crypto appendix

See `blockchain_risk_note.md` for stablecoin design, DAO/tokenomics governance, a 2% maximum retail crypto allocation recommendation, and the T.A.N.G. social-engineering analysis.
