# Productivity samples (written with AI assistance, checked and edited by me)

## 1. Summary of the project (5 sentences)
The Customer Segment Persona Builder turns a customer purchase summary into marketing-ready personas. pandas scores each
customer on Recency, Frequency and Monetary value and places them in Champions, Loyal, At Risk or Lost segments. Only
segment-level totals are sent to the Groq LLM, which writes a persona, two campaign offers and an SMS per segment.
Every output is checked in code for length, structure and false-urgency wording. On the synthetic sample of 300
customers, Champions are about 32% of customers but roughly 75% of spend, so retention of that group matters most.

## 2. Email
**Subject:** Customer persona tool ready for your review

Respected Sir/Madam,

I have finished the Customer Segment Persona Builder and deployed it here:
https://customer-segment-persona-builder-placement-training-project.streamlit.app/

You can upload a customer purchase CSV, or use the sample data, and the app creates four customer segments with a
persona, two campaign offers and a short SMS for each. Only segment-level totals reach the AI, never individual
customer rows. On the sample data, Champions are about 32% of customers but roughly 75% of spend, so they are the
group to protect first. The code, tests and prompt scores are in the GitHub repository linked from the app.

Could you try it with your own data format and tell me what to change?

Thank you,
Magesh.K

## 3. Slide outline (6 slides)
1. **Title:** Customer Segment Persona Builder, name and course.
2. **Problem:** raw purchase data is hard for marketers to act on.
3. **Solution:** RFM segments (pandas) plus AI personas, offers and SMS (Groq); the workflow diagram.
4. **Privacy and safety:** aggregate-only prompts, privacy guard, no stereotypes, no false urgency, code validation.
5. **Results:** 11 of 11 tests passing, prompt scores before vs after, live demo screenshot.
6. **Learnings and next steps:** what went wrong and was fixed, ideas such as real data and A/B testing of SMS.
