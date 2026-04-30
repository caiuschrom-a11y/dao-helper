# dao-helper

DAO governance research helper. Pulls active Snapshot proposals,
generates "how I'd vote and why" analysis via Claude. Sells to
DAO token-holders, delegate teams, governance researchers.

## ⚠️ Disclaimer

NOT financial advice. Output is research output the holder reads
before voting their own way.

## Pricing

- $19/mo individual holder (3 DAOs watched)
- $99/mo delegate (unlimited DAOs, daily digest)
- $999/mo governance research firm (white-label reports)

## Run

```powershell
cd C:\openclaw-products\dao-helper
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .
$env:ANTHROPIC_API_KEY="sk-ant-..."

# List active proposals
daohelper active aave.eth

# Generate full vote-analysis digest
daohelper digest aave.eth --priorities "treasury safety, decentralization, growth-focused"
```

## Roadmap
- [ ] On-chain governance (Tally, Compound Governor) integration
- [ ] Conflict-of-interest detection (proposal author = treasury beneficiary?)
- [ ] Historical-vote tracking (delegate consistency)
- [ ] Email / Discord daily digest
- [ ] Per-DAO custom prompt (Aave's risk framework vs Uniswap's growth focus)
