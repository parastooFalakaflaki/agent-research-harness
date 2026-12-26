# Meter: model API billed by tokens

For hosted language models billed by input and output tokens, called directly or through a cloud platform.

1. **Unit.** Input tokens and output tokens, priced separately and per model. Cached input, batch processing and reasoning tokens may be priced differently; read the current price page for the exact model and platform.
2. **The pilot measures** per item: input tokens, output tokens, number of calls, retries, latency, and rate-limit or overload errors. Read the token counts from the service's own usage field in each response. Do not estimate tokens from character counts.
3. **Fixed overheads.** Usually none per job. Grading with a model is a second bill; measure it separately.
4. **Typical waste and savings.**
   - The same long context sent on every call. Check whether the service offers prompt caching and what it requires.
   - Work that does not need an answer now. Check whether a cheaper batch mode exists.
   - A larger model than the item needs. Try a smaller one on the fixed sample; route only if the pass test holds.
   - Outputs longer than needed. Constrain the format.
   - Retries that resend everything. Count them; they are spend.
   - Several calls where one would do, or one overloaded call where two simple ones would be more reliable.
   Every one of these can change results. Outputs here are not deterministic, so the pass test is the scored one.
5. **Hard stop.** The service will not stop for you. Wrap every call in a spend counter that adds the cost from the reported usage and refuses the next call once the cap is reached (`scripts/spend_guard.py`). Also set a maximum output length on every call and a cap on retries. The owner sets a budget alert on the provider's side as well.
6. **The bill.** Often delayed by hours. The counter's total is an estimate until checked against it.
7. **Tested on.** Nothing yet. The spend counter is unit-tested; this meter has not been run against a live service. Treat its first use as its test, and correct this file afterwards.
