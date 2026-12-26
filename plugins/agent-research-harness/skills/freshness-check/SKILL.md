---
name: freshness-check
description: Check that a library, model or service interface, price, deadline or document is current before relying on it. Use before writing code against an external API, before quoting a price or date, and when a document and the code it describes may have drifted apart.
---
1. Name the fact being relied on in one line.
2. Find its primary source: the repository at the pinned commit, the official documentation or pricing page, the organiser's own page. Not a blog, not memory.
3. Read it now. Record a row in `docs/SOURCES.md`: date, fact, source, and whether you read the page, the code, or only a search excerpt.
4. For a pinned dependency or model: compare the pin with the current release. If the interface in use changed, say so and stop before coding against either.
5. For the project's own documents: open the code each statement describes. Fix or delete what no longer matches. Do not leave a note saying it may be stale.
6. If the source cannot be reached, write "not verified" in the answer and in the table. Do not fill the gap from memory.
