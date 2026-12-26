---
name: verify-claims
description: Check every number, citation and factual statement in a document against its source before it is shown to anyone else. Use on any memo, report, paper section, table or summary.
argument-hint: "<file> [run-records folder]"
---
1. If the file cites arXiv papers, run `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/check_arxiv_ids.py" <file>`. It confirms each identifier exists and prints its real title. A title that does not match how the document describes the paper is an error.
2. Hand the file to the `claim-checker` agent. It returns each claim, its source, and a verdict.
3. If the file contains results, hand it to the `results-verifier` agent with the path to the run records. It recomputes each number.
4. Give the two agents only the file and the sources. Do not give them the conversation that argued for the claims, and do not tell them what answer is expected.
5. Fix or remove every unsupported item. Mark every "could not check" item in the text itself, not only in the report.
6. Report counts: claims checked, supported, removed, left marked. Paste the checker output.
