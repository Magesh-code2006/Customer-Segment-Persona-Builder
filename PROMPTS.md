# Prompt templates: 5 prompts, before vs after, scored

Each prompt has a **before** version (vague, `*_v1.txt`) and an **after** version (specific, `*_v2.txt`) in `prompts/lab/`.
Each output is scored by code with 4 checks on all 4 segments (16 points per version). Run `python tests/prompt_lab.py` to reproduce. Real outputs: [prompt-scores.md](prompt-scores.md).

## 1. Persona
- **Before:** `Write a customer persona for the segment described by the user.`
- **After:** `You are a marketing analyst. Using only the aggregate statistics given, write ONE paragraph persona of 60-90 words. Describe behaviour (how often, how much and how recently they buy). Mention the top category and the average spend. Refer to them as 'they', with no gender, religion or region stereotypes. Plain text only.`
- **Checks:** 60-90 words, mentions top category, includes a number, no stereotype words.
- **Score:** 9/16 -> 16/16

## 2. Campaign offers
- **Before:** `Suggest campaign offers for this segment.`
- **After:** `Suggest exactly 2 campaign offers for this customer segment, one per line, numbered 1. and 2. Each offer must be under 25 words, tied to the segment's behaviour and top category, with no urgency or pressure wording. Plain text only, no heading.`
- **Checks:** exactly 2 offers, each under 25 words, mentions top category, no urgency words.
- **Score:** 7/16 -> 13/16

## 3. Promotional SMS
- **Before:** `Write an SMS for this segment.`
- **After:** `Write ONE promotional SMS for this segment: a single line, max 160 characters, friendly tone, with a clear call to action (for example browse, shop or explore). No false urgency (no 'hurry', 'last chance', 'only today'). Plain text only.`
- **Checks:** single line, max 160 characters, has a call to action, no urgency words.
- **Score:** 13/16 -> 16/16

## 4. Manager insight
- **Before:** `Summarise this segment.`
- **After:** `Write a 2-sentence insight for a marketing manager. Sentence 1: state the segment size (number of customers) and what defines their behaviour. Sentence 2: recommend one action. Under 50 words in total and mention the top category. Plain text only.`
- **Checks:** max 2 sentences, under 50 words, mentions top category, states customer count.
- **Score:** 12/16 -> 16/16

## 5. Email subject + preview
- **Before:** `Write an email subject for this segment.`
- **After:** `Write an email subject line and preview text for this segment. Use exactly this format: Subject: <max 50 characters> / Preview: <max 90 characters>. No ALL-CAPS words and no urgency or pressure wording. Plain text only.`
- **Checks:** has Subject and Preview lines, subject max 50 characters, preview max 90 characters, no ALL-CAPS words or urgency.
- **Score:** 4/16 -> 16/16

## Overall result
| | Before | After |
|---|---|---|
| Total score | 45/80 (56%) | 77/80 (96%) |

Specific prompts with clear limits and format gave far more consistent output. Campaign offers improved least (13/16), so that prompt could still be tightened. One run per version at temperature 0.4, so results are indicative, not proof.

## The app's own prompt (also before/after)
`prompts/system_prompt_v1.txt` -> `system_prompt_v2.txt`: one line added ("Keep the SMS under 140 characters..."). All 11 tests passed on both; the At Risk SMS got shorter (121 -> 95 characters).
