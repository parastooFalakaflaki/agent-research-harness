# Playbook

The plugin automates rules and routines. These are the habits behind them, and the decisions that stay with a person.

## Habits the routines are built on

1. **Measure before you optimise.** A confident guess about where the time or money goes is still a guess. In the project this came from, the estimate was that reusing one stage would save about half the run time; it saved 13%. A twelve-item timing job found the real cost, in a step nobody had suspected, and removing that step cut the run by more than four times.
2. **A saving that changes the answer is not a saving.** Every speed-up is compared with the reference on the same fixed sample, item by item, before it is kept.
3. **Pilot before you pay.** A small fixed sample gives cost per item and surfaces failures for pennies. The full run is a multiplication, shown against a cap, approved by a person.
4. **Freeze what gives results their meaning** before the first real result: scoring code, evaluation set, rubric, margin. Otherwise every awkward result is an invitation to adjust the ruler.
5. **Reproduce the old number before producing a new one.** If you cannot get the earlier result back, you do not yet know what your code does.
6. **Report what goes against the story first.** It is the most useful thing in the log, and the easiest to leave out.
7. **Count failures; never drop them.** A mean over the items that happened to succeed is a different statistic.
8. **Have someone with no stake recompute the numbers.** The verifier gets the document and the raw records, not the argument.
9. **No fact from memory.** Prices, interfaces, deadlines and citations are read on the day and logged with the date.
10. **End each session with one finished thing** and a short log entry, not a bigger plan.

## Decisions that stay with the owner

- The question, and what would count against the expected answer.
- The spending cap, and the limit set on the provider's side.
- Any change to a frozen file.
- The margin on the scored track: how much quality a saving may cost.
- Labels. Nothing replaces a person saying what the right answer is.
- Anything that reaches other people: messages, submissions, publications, accounts.

## What this does not do

- It does not make an agent right. It makes mistakes cheaper to catch.
- The frozen-file guard on shell commands is a tripwire, not a sandbox. It blocks commands that name a frozen path and look like they write. It errs on the side of blocking, so a harmless command such as redirecting a frozen script's output elsewhere can be refused, and an indirect write can get past it.
- The secret scan knows common token shapes. It will miss an unusual one.
- On work with no labels at all, it controls cost and catches regressions. It cannot tell you the output is correct.
