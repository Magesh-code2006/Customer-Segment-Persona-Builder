# Customer Segment Persona Builder (AI-58)

**Live app:** [https://customer-segment-persona-builder-placement-training-project.streamlit.app/](https://customer-segment-persona-builder-placement-training-project.streamlit.app/)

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

**Prompts:** all in `prompts/` (`system_prompt_v1.txt`, `system_prompt_v2.txt`). Every prompt sent is logged to `logs/prompts_log.jsonl`.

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
Both versions stayed within the 160-character limit.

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
