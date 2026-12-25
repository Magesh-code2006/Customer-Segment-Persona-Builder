# Reflection

**What I built:** a web app that groups customers with RFM scoring and uses an AI model to write a persona, two offers and an SMS for each group.

**What went well:** keeping the work split clearly made the project reliable. pandas does every number, and the AI only
writes text from segment totals. Adding checks for SMS length, urgency words and privacy meant bad AI output was caught
instead of shown. Writing 11 tests, then scoring five prompts before and after, showed me that specific prompts give
more consistent results than vague ones.

**What was hard:** moving from Colab tunnels that failed, to VS Code on a shared college PC, to GitHub without Git commands,
and then deployment. I also hit a retired AI model, a mistake with my API key (which I replaced), and an average that was
wrong because of a placeholder value. Each problem taught me to read the error carefully and test with real output.

**What I learned about AI:** it writes code and text fast, but I still have to check results, protect secrets, and report
honestly when a change does not clearly help. My prompt change gave no pass/fail difference, and I reported that.

**What I would do next:** test on real anonymised data, compare several models, and A/B test the SMS messages.
