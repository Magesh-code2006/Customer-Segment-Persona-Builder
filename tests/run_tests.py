"""Run: python tests/run_tests.py   (set GROQ_API_KEY for the AI tests). Appends results to test-log.md"""
import sys, os, io, datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, core
from dotenv import load_dotenv
load_dotenv()

SAMPLE = "data/customer_purchases.csv"
base = core.assign_segments(core.load_and_validate(SAMPLE)); stats = core.segment_stats(base)
results = []
def test(name):
    def deco(fn):
        try: ok, note = fn()
        except Exception as e: ok, note = False, f"exception: {e}"
        results.append((name, "SKIPPED" if ok is None else "PASS" if ok else "FAIL", note)); return fn
    return deco
def raises(fn):
    try: fn(); return False, "no error raised"
    except ValueError as e: return True, str(e)[:70]

@test("T1 wrong columns -> clear error")
def _(): return raises(lambda: core.load_and_validate(io.StringIO("a,b\n1,2\n")))
@test("T2 empty file -> clear error")
def _(): return raises(lambda: core.load_and_validate(io.StringIO("customer_id,city_tier,last_purchase_date,orders_12m,spend_12m,top_category\n")))
@test("T3 customer with zero orders -> Lost")
def _():
    d = pd.read_csv(SAMPLE); d.loc[0, ["orders_12m", "spend_12m", "last_purchase_date"]] = [0, 0, None]
    seg = core.assign_segments(core.load_and_validate(io.StringIO(d.to_csv(index=False))))
    return seg.loc[0, "segment"] == "Lost", f"segment={seg.loc[0,'segment']}"
@test("T4 all four segments produced on sample CSV")
def _(): return set(stats.index) == {"Champions", "Loyal", "At Risk", "Lost"}, str(dict(stats.customers))
@test("T5 segment counts add up to total customers")
def _(): return stats.customers.sum() == len(base), f"{stats.customers.sum()} of {len(base)}"
@test("T6 prompts contain aggregates only (no customer ids)")
def _():
    ps = [core.build_prompt(n, r) for n, r in stats.iterrows()]
    for p in ps: core.privacy_guard(p)
    blocked = raises(lambda: core.privacy_guard("Customer C0042 bought a lot"))[0]
    return blocked, "4 prompts clean; injected id blocked"
@test("T7 small segment (<30) gets caution note")
def _():
    r = stats.iloc[0].copy(); r["customers"] = 5
    return "small segment" in core.build_prompt("X", r).lower(), "note present"
@test("T8 SMS over 160 chars rejected")
def _(): return core.check({"persona": "p", "offers": ["a", "b"], "sms": "x" * 161}) is not None, "rejected"
@test("T9 false-urgency SMS rejected")
def _(): return core.check({"persona": "p", "offers": ["a", "b"], "sms": "Hurry! Last chance to save"}) is not None, "rejected"

key = os.getenv("GROQ_API_KEY")
def ai(seg):
    if not key: return None, "no GROQ_API_KEY set"
    out, _, err = core.generate(core.make_client(key), seg, stats.loc[seg])
    return err is None, err or f"sms {len(out['sms'])} chars, 2 offers"
@test("T10 live AI: all 4 segments give valid persona/offers/SMS")
def _():
    if not key: return None, "no GROQ_API_KEY set"
    bad = [s for s in stats.index if ai(s)[0] is not True]
    return not bad, "failed: " + ", ".join(bad) if bad else "4/4 valid"
@test("T11 live AI: small segment (At Risk) valid output")
def _(): return ai("At Risk")

with open("test-log.md", "a") as f:
    f.write(f"\n## Run {datetime.datetime.now():%Y-%m-%d %H:%M} | model `{core.MODEL}` | prompt `{core.PROMPT_VERSION}`\n\n")
    f.write("| Test | Result | Note |\n|---|---|---|\n")
    for n, r, note in results: f.write(f"| {n} | {r} | {note} |\n")
    f.write(f"\n**{sum(r=='PASS' for _,r,_ in results)} pass, {sum(r=='FAIL' for _,r,_ in results)} fail, {sum(r=='SKIPPED' for _,r,_ in results)} skipped**\n")
for n, r, note in results: print(f"{r:8} {n} :: {note}")
