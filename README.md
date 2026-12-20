# RugRadar
**Know before you buy.** Paste a public Solana token mint and see market activity, ownership concentration and security warnings in one report. No wallet connection or trading.

## Run locally
Install Python 3.10+ and curl. From the project folder run `python3 server.py` and open http://localhost:8000. On Windows use `py server.py`. Set PORT to change the port.

## Reading a scan
- RugCheck provides the normalized 0–100 score, token permissions, top accounts and matching pool lock estimates. RugRadar labels scores under 30 lower, 30–59 elevated and 60+ high. These are display thresholds, not probabilities. Missing scores stay unrated.
- DEX Screener supplies markets and promotions. The leading pool has the highest reported USD liquidity among returned Solana pairs with the exact base mint. Pool age can differ from token age.
- Large accounts may be pools or exchanges. The scanner highlights combined holdings above 30% among up to ten accounts, pool liquidity below $25,000 and pools younger than one day. These warnings do not change the provider score.
- Data can be delayed or incomplete. Even a low score can miss a rug. Verify the mint independently. External links may be malicious.

## Development
Run `python3 -m unittest -v` for offline tests. The Python standard library server calls curl in parallel. The frontend is standalone HTML, CSS and JavaScript.

Opening the app queries an example WIF mint. Submitted addresses appear in server logs and are sent to providers. Results are cached for up to 45 seconds. Recent scans are stored in the browser. Never paste secrets.

For personal development. Add rate limiting, production hosting and monitoring before public release. GMGN is a manual link. Influencer callouts and trading are outside this version.
