"""Logic for the Customer Segment Persona Builder: RFM (pandas) + Groq personas."""
import os, re, json, datetime
import pandas as pd

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")   # change in .env if Groq retires it
PROMPT_VERSION = os.getenv("PROMPT_VERSION", "v1")
MIN_SEGMENT = 30
LOG_PATH = "logs/prompts_log.jsonl"
REQUIRED = ["customer_id", "city_tier", "last_purchase_date", "orders_12m", "spend_12m", "top_category"]
BANNED = ["last chance", "hurry", "only today", "expires tonight", "act now", "don't miss out",
          "limited time", "final hours", "running out"]

def load_system_prompt(version=None):
    with open(f"prompts/system_prompt_{version or PROMPT_VERSION}.txt") as f:
        return f.read().strip()

# ---------- data + RFM (all numbers come from pandas, never the LLM) ----------
def load_and_validate(file):
    try:
        df = pd.read_csv(file)
    except Exception as e:
        raise ValueError(f"Not a readable CSV file ({e}).")
    if df.empty: raise ValueError("The file is empty.")
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing: raise ValueError(f"Missing required columns: {missing}")
    if len(df) < 5: raise ValueError("Need at least 5 customers to compute RFM scores.")
    df["last_purchase_date"] = pd.to_datetime(df["last_purchase_date"], errors="coerce")
    for c in ["orders_12m", "spend_12m"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    return df

def score(s, higher_is_better=True):
    r = s.rank(method="first", ascending=higher_is_better)      # rank first: ties never break qcut
    return pd.qcut(r, 5, labels=[1, 2, 3, 4, 5]).astype(int)

def assign_segments(df):
    df = df.copy()
    snap = df["last_purchase_date"].max() + pd.Timedelta(days=1)
    df["recency_days"] = (snap - df["last_purchase_date"]).dt.days      # NaN = never bought
    df["R"] = score(df["recency_days"].fillna(9999), False)             # fewer days = better
    df["F"] = score(df["orders_12m"]); df["M"] = score(df["spend_12m"])
    def seg(r):
        if r.orders_12m == 0:       return "Lost"
        if r.R >= 4 and r.F >= 4:   return "Champions"
        if r.R <= 2 and r.F <= 2:   return "Lost"
        if r.R <= 2:                return "At Risk"
        return "Loyal"
    df["segment"] = df.apply(seg, axis=1)
    return df

def segment_stats(df):
    return df.groupby("segment").agg(
        customers=("customer_id", "count"), avg_orders=("orders_12m", "mean"),
        avg_spend=("spend_12m", "mean"), total_spend=("spend_12m", "sum"),
        avg_recency_days=("recency_days", "mean"),
        top_category=("top_category", lambda s: s.mode().iat[0]),
        tier1_pct=("city_tier", lambda s: (s == 1).mean() * 100)).round(1)

# ---------- AI layer (aggregates only) ----------
def build_prompt(name, row):
    p = (f"Segment: {name}\nCustomers: {int(row.customers)}\nAvg orders/12m: {row.avg_orders}\n"
         f"Avg spend/12m (INR): {row.avg_spend}\nAvg days since last purchase: {row.avg_recency_days}\n"
         f"Top category: {row.top_category}\nShare in Tier-1 cities: {row.tier1_pct}%")
    if row.customers < MIN_SEGMENT:
        p += "\nNote: this is a small segment, so keep claims cautious and general."
    return p

def privacy_guard(prompt):
    if re.search(r"\bC\d{3,}\b", prompt) or "customer_id" in prompt:
        raise ValueError("Blocked: prompt contains customer-level data.")

def check(out):
    if not isinstance(out, dict) or set(out) != {"persona", "offers", "sms"}: return "wrong keys"
    if not (isinstance(out["offers"], list) and len(out["offers"]) == 2): return "need exactly 2 offers"
    if not all(isinstance(x, str) for x in [out["persona"], out["sms"], *out["offers"]]): return "values must be text"
    if len(out["sms"]) > 160: return f"SMS too long ({len(out['sms'])} chars)"
    if any(b in out["sms"].lower() for b in BANNED): return "false-urgency wording in SMS"
    return None

def make_client(key):
    from groq import Groq
    return Groq(api_key=key)

def _log(segment, prompt, attempt, err):
    os.makedirs("logs", exist_ok=True)
    with open(LOG_PATH, "a") as f:
        f.write(json.dumps({"time": str(datetime.datetime.now()), "model": MODEL, "prompt_version": PROMPT_VERSION,
                            "segment": segment, "prompt": prompt, "attempt": attempt, "error": err}) + "\n")

def generate(client, name, row, retries=1):
    """Returns (output_dict | None, prompt, error | None). Every prompt is logged."""
    prompt = build_prompt(name, row); privacy_guard(prompt)
    system, err = load_system_prompt(), None
    for attempt in range(retries + 1):
        out = None
        try:
            kw = dict(model=MODEL, temperature=0.4,
                      messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}])
            try:
                r = client.chat.completions.create(response_format={"type": "json_object"}, **kw)
            except Exception as e:
                if "response_format" in str(e) or "json" in str(e).lower(): r = client.chat.completions.create(**kw)
                else: raise
            txt = re.sub(r"^```(json)?|```$", "", (r.choices[0].message.content or "").strip()).strip()
            out = json.loads(txt); err = check(out)
        except Exception as e:
            err = f"API/parse error: {e}"
        _log(name, prompt, attempt, err)
        if not err: return out, prompt, None
    return None, prompt, err
