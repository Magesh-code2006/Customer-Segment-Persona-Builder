
## Run 2026-12-24 19:46 | model `openai/gpt-oss-120b` | prompt `v1`

| Test | Result | Note |
|---|---|---|
| T1 wrong columns -> clear error | PASS | Missing required columns: ['customer_id', 'city_tier', 'last_purchase_ |
| T2 empty file -> clear error | PASS | The file is empty. |
| T3 customer with zero orders -> Lost | PASS | segment=Lost |
| T4 all four segments produced on sample CSV | PASS | {'At Risk': np.int64(25), 'Champions': np.int64(95), 'Lost': np.int64(95), 'Loyal': np.int64(85)} |
| T5 segment counts add up to total customers | PASS | 300 of 300 |
| T6 prompts contain aggregates only (no customer ids) | PASS | 4 prompts clean; injected id blocked |
| T7 small segment (<30) gets caution note | PASS | note present |
| T8 SMS over 160 chars rejected | PASS | rejected |
| T9 false-urgency SMS rejected | PASS | rejected |
| T10 live AI: all 4 segments give valid persona/offers/SMS | PASS | 4/4 valid |
| T11 live AI: small segment (At Risk) valid output | PASS | sms 102 chars, 2 offers |

**11 pass, 0 fail, 0 skipped**
