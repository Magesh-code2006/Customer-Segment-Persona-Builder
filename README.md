# Customer Segment Persona Builder (AI-58)

**Name:** Magesh.K  
**Course:** Advance Java and Data Structures    
**Live app:** [https://customer-segment-persona-builder-placement-training-project.streamlit.app/](https://customer-segment-persona-builder-placement-training-project.streamlit.app/)

## Skills learned
- Customer segmentation with RFM scoring in **pandas** (quintiles, fixed segment rules, edge cases)
- Building a web app with **Streamlit** (sidebar controls, charts, persona cards, session state)
- Using an LLM through the **Groq API** with JSON output, validation, retries and error handling
- **Prompt engineering**: writing 5 prompt templates, improving them, and scoring before vs after
- **Responsible AI**: aggregate-only prompts, privacy guard, no stereotypes, no false urgency
- **Testing** (11 automated tests + a prompt scoring lab), **Git/GitHub** and **deployment** on Streamlit Community Cloud
- **Working with AI tools**: AI-assisted coding and debugging, plus productivity writing (see links below)

## Problem & dataset
Marketers need to turn raw purchase summaries into actionable customer groups. The app segments customers with RFM
(Recency, Frequency, Monetary) and uses an LLM to write a persona, 2 campaign offers and a promotional SMS per segment.

Dataset: `data/customer_purchases.csv` — 300 **synthetic** rows (no real personal data).
Columns: customer_id, city_tier, last_purchase_date, orders_12m, spend_12m (INR), top_category.

## AI workflow
1. Upload CSV -> columns validated (clear errors for wrong or empty files).
2. **pandas** computes R/F/M scores (quintiles) and segments: Champions, Loyal, At Risk, Lost. Fixed rules in `core.py`.
3. **pandas** computes segment aggregates (count, avg orders, avg spend, recency, top category, Tier-1 share).
4. Only those aggregates go to the Groq API; the model returns JSON (persona, 2 offers, SMS <= 160 chars).
5. Output is validated in code (keys, 2 offers, SMS length, false-urgency words), with one automatic retry and clear UI errors.

**Model:** `openai/gpt-oss-120b` via Groq (configurable with `GROQ_MODEL`).

## Aggregates-only proof
- `core.build_prompt` receives only the segment statistics row, never customer rows.
- `core.privacy_guard` blocks any prompt containing a customer id or `customer_id`.
- The app shows "What the AI saw" for each segment, and `logs/prompts_log.jsonl` contains the real prompts.
- Example prompt (At Risk segment):

```
Segment: At Risk
Customers: 25
Avg orders/12m: 7.3
Avg spend/12m (INR): 6876.4
Avg days since last purchase: 221.2
Top category: Books
Share in Tier-1 cities: 44.0%
Note: this is a small segment, so keep claims cautious and general.
```

## Prompt templates: 5 prompts, before vs after, scored
**All 5 prompts, before and after, with scores: see [PROMPTS.md](PROMPTS.md).**
Five prompt templates live in `prompts/lab/` as `*_v1.txt` (before, vague) and `*_v2.txt` (after, specific).
`python tests/prompt_lab.py` runs every prompt on all 4 segments and scores each output with 4 automatic checks
(length limits, required details, no stereotypes, no urgency). 16 points per prompt version. Full details and sample outputs: [prompt-scores.md](prompt-scores.md).

<!-- SCORES-START -->
| Prompt | Before (v1) | After (v2) | Change |
|---|---|---|---|
| Persona | 9/16 | 16/16 | +7 |
| Campaign offers | 7/16 | 13/16 | +6 |
| Promotional SMS | 13/16 | 16/16 | +3 |
| Manager insight | 12/16 | 16/16 | +4 |
| Email subject + preview | 4/16 | 16/16 | +12 |
| **Total** | **45/80 (56%)** | **77/80 (96%)** | **+32** |
<!-- SCORES-END -->
Scores come from one run per version at temperature 0.4. The improved prompts raised the total from 56% to 96%;
campaign offers improved least (13/16), so that prompt still has room to improve.

## Tests
Run `python tests/run_tests.py`. Results are appended to `test-log.md`.

- Prompt v1: 11 tests, 11 pass, 0 fail.
- Prompt v2: 11 tests, 11 pass, 0 fail.

Covered: wrong and empty file errors, zero-order customer (goes to Lost), all 4 segments produced, counts add up to 300,
aggregate-only prompts (customer id blocked), small-segment caution note, SMS over 160 characters rejected,
false-urgency SMS rejected, and live AI output validated for all 4 segments and for the small At Risk segment.

## Improvement & re-test
Changed ONE thing: added one line to the system prompt (`prompts/system_prompt_v2.txt`):
"Keep the SMS under 140 characters so it fits comfortably in one message."
Re-ran the full test suite with `PROMPT_VERSION=v2`.

Result: no change in pass/fail (11/11 before and after), because v1 already produced valid output.
The change made the At Risk SMS shorter: 121 characters (v1) vs 95 characters (v2).
This is one run per version at temperature 0.4, so it suggests the change works but does not prove it.

## More work
- [AI coding: code, bugs found and fixed](AI_CODING.md)
- [Productivity samples: summary, email, slide outline](PRODUCTIVITY.md)
- [Reflection](REFLECTION.md)

## Responsible AI checks
- Prompt forbids stereotypes (gender, religion, region); personas are built from behaviour only.
- SMS is checked in code for false-urgency phrases and the 160-character limit.
- Small segments (under 30 customers) get a warning in the UI and a caution note in the prompt.
- Only synthetic data is used; the API key lives in Streamlit Secrets or `.env` and is never committed.

## Run locally
```
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```
Then add your `GROQ_API_KEY` to `.env` (or type it in the app sidebar).
