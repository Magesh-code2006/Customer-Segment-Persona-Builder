# AI coding: code, bug found, bug fixed

## Where AI wrote code
I used Claude and Gemini to generate the project code (`core.py` RFM and Groq logic, `app.py` Streamlit UI, `tests/run_tests.py`,
`tests/prompt_lab.py`). I ran everything myself in Google Colab and then VS Code, checked the outputs, and reported errors back.

## Bug 1: wrong "days since last purchase" for customers who never bought
**How it was found:** the Colab segment table showed Lost customers with an average of 681 days since last purchase,
which looked too high. Cause: customers with zero orders have no purchase date, and the code replaced the missing
value with a placeholder of 9999 days *before* calculating averages, so those 4 customers inflated the number.

**Before (buggy):**
```python
df["recency_days"] = (snapshot - df["last_purchase_date"]).dt.days.fillna(9999)
```
**After (fixed):** keep the real value (NaN) for statistics and use the placeholder only for scoring:
```python
df["recency_days"] = (snapshot - df["last_purchase_date"]).dt.days      # NaN = never bought
df["R"] = score(df["recency_days"].fillna(9999), higher_is_better=False)
```
pandas ignores NaN when averaging, so averages now use real purchases only. Test T3 in `tests/run_tests.py`
(customer with zero orders goes to Lost) protects the behaviour.

## Bug 2: AI call failed with 404 "model not found"
**Found:** the app showed `model_not_found` for `llama-3.3-70b-versatile`; Groq had retired that model.
**Fix:** switched to `openai/gpt-oss-120b` and made the model configurable so a future retirement needs no code change:
```python
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
```

## Bug 3: API key handling
**Found:** a real API key was pasted in the wrong place while debugging. **Fix:** deleted that key and created a new one,
keys are now read only from Streamlit Secrets, `.env` (ignored by Git) or the sidebar box, never from code.

## Lesson
AI-generated code often works on the first run but still hides data-handling mistakes. Checking real outputs and adding a test for each bug caught them.
