# Change log

## Version 3.2.5, 24 December 2026

A private release candidate. Reporting only: every monthly balance, activation date and wallet date is the same as in version 3.2.4. `BEFORE-AND-AFTER-v3.2.5.md` has the figures.

An independent review found three reporting defects. All of them reproduce in the unchanged version 3.2.4, and we agree with all of them.

### Response to each finding

| Finding | Response |
|---|---|
| Rounding could give one design a month for a limit that every design only approaches | **Agreed, fixed. This was our error in version 3.2.4.** We treated a limit as reached if the share stopped changing the next month. When blocks are nearly full, moves are held back until the owners still deciding hold too little for the computer to see, and the share looks finished. Whether a limit is reached now depends on who is left, never on the share. |
| "Month 0" when nobody is willing to move | **Agreed, fixed.** The page says N/A and why. The JSON file has a null month and the reason `no_willing_btc`. |
| A DoubleStone warning could be hidden behind a Hashstone result that hadn't changed | **Agreed, fixed.** One warning covers both only if the balances agree and both get the same answer at both step sizes. |
| "Every balance, date and difference" was too broad | **Agreed, corrected** below, on the page, in the code comments and in `README.md`. Reported milestone months did change in version 3.2.4. |

### Also fixed

- **A very small willing amount** also gave month 0, because the rounding allowance was larger than the amount itself. With 0.018 BTC willing, it's month 48. Only a hand-edited link can get there.
- **Amounts under 1 BTC in a warning** say so, instead of 0.

### What hasn't changed

- **All 13,310 monthly records** in the 22 named scenarios are identical to version 3.2.4, to the last digit. So are the CSV files, byte for byte.
- **Every setting, range, starting value, sweep and named scenario**, and all saved links.
- **Every start-date result**, and every milestone outside the cases above.
- **The page's design and layout.**

### Added

- **`tests/run.js`, section 14**, and browser checks for all three findings.
- **`tests/milestone-limits.js`**, a slower check against an oracle that doesn't use the model's own rule.

### Files changed

- **Code:** `model.js`, `state.js`, `ui.js`, `checks.js` and `shell.html`, with `index.html` rebuilt.
- **Tests:** `tests/run.js` and `tests/browser.py`.
- **Documents:** `MODEL.md`, `README.md` and this file.
- **New:** `BEFORE-AND-AFTER-v3.2.5.md`, `tests/milestone-limits.js`, and unchanged copies of the version 3.2.4 page and model.

### Still limited

- **Milestones and DoubleStone's start dates are checked in JavaScript only.** Neither Python version covers them.
- **The 0.001 BTC limit for "equal" is a choice.** Results either side of it get different names, even though the difference means nothing in practice.
- The limits listed under version 3.2.4 still apply.

## Version 3.2.4, 24 December 2026

A private release candidate. Reporting only: every monthly balance, activation date, wallet date and start-date result is the same as in version 3.2.3. Some reported milestone months changed. (This line used to say "every balance, date and difference", which was too broad.)

An independent review found two reporting defects and some misleading labels. All of them reproduce in the unchanged version 3.2.3, and we agree with all of them.

### Response to each finding

| Finding | Response |
|---|---|
| The time-step warning never covered DoubleStone | **Agreed, fixed.** The check now covers both kinds of DoubleStone and both kinds of Hashstone, in each kind of break. There were two separate copies of it, and now there's one. The warning names the right option and direction. In the review's example, plain DoubleStone goes from Waystone by 904,557 BTC with monthly steps to DoubleStone by 710,250 with 16. |
| A target reached exactly was reported as "never quite" | **Agreed, fixed.** A target equal to the most that can ever qualify now counts, if the share gets there and then stops. In the review's example that's month 5. |
| "Extra wallet time, Hashstone only" also moved DoubleStone | **Agreed, relabelled.** It now says Hashstone and DoubleStone. The two named scenarios about slower wallets say so too. |
| DoubleStone's activation offset could be misread | **Agreed, relabelled.** All three activation offsets are now called planned activation, because each date is limited to month 0 or later. Waystone's and Hashstone's own offsets had the same problem. |

### One choice to know about

**Rounding alone doesn't count as reaching a target.** A share that only gets closer and closer can end up equal to its limit once the computer rounds it. With a one-month half-life, it matches a 75% limit to 12 decimal places about 40 months after the first wallets. So the test isn't whether the share looks equal. It's whether the share stops changing the month after it arrives.

**Corrected in version 3.2.5:** that test wasn't good enough either. When blocks are nearly full, rounding can make a share look as if it has stopped.

### What hasn't changed

- **All 13,310 monthly records** in the 22 named scenarios, for five options over months 0 to 120, are identical to version 3.2.3, to the last digit.
- **Every setting, range, starting value and sweep.** Two named scenarios have new wording and the same settings.
- **Links.** They still start with `s323`, and links from versions 3.2 to 3.2.2 still open. The CSV file has the same columns, and the JSON file has the same keys.
- **The page's design and layout.** One style rule was added. Where a long label wraps, its value used to stick out of its column by a few pixels. Now it stays inside.

### Added

- **`tests/run.js`, section 13**: every finding, the comparison with version 3.2.3, and random limits of both kinds.
- **Browser checks** for the warnings, milestones, labels and exports.

### Files changed

- **Code:** `model.js`, `state.js`, `ui.js`, `checks.js` and `shell.html`, with `index.html` rebuilt.
- **Tests:** `tests/run.js`, `tests/browser.py`, and a label in `tests/reversals.js`.
- **Documents:** `MODEL.md`, `README.md` and this file.
- **New:** `tests/fixtures/v3.2.3-model.js` and `previous-versions/version-3.2.3.html`, both unchanged copies.

### Still limited

- **The time-step check covers the dates you chose, not every other start date.** It compares 1 step a month with 16. Neither is the true answer, and results close to a tie can change again at finer steps.
- **DoubleStone has no start-date search on the page or in the JSON file.** That's unchanged.
- The limits listed under version 3.2.3 still apply, apart from the one about the time-step warning.

## Version 3.2.3, 24 December 2026

A private release candidate. It corrects two DoubleStone issues found by independent reviews. Every Waystone and Hashstone result is the same as in versions 3.2 to 3.2.2. `BEFORE-AND-AFTER.md` has the figures and a list of every file changed.

### Response to each finding

| Finding | Response |
|---|---|
| Asking how much wallet defaults must win over for DoubleStone always failed | **Agreed, fixed. A programming error.** The function named an option that doesn't exist. It could only stop with an error, never give a wrong number, and nothing on the page used it. It now matches direct runs. |
| Owners persuaded by a public label took bare k1 if its wallets came first, whatever share was set to take the first wallet | **Agreed, changed. A change of assumption, not an arithmetic error.** They now act like owners who prefer stronger keys. The old rule could be defended if a label works only at the moment of choice, but it wasn't documented, and it broke the page's own rule that owners wait for the wallet they want. Those who do take bare k1 as a stopgap now upgrade at the normal pace and pay for the second move. Before, they upgraded only at the slow rate for owners who want bare k1. |

### What can differ from version 3.2.2

Only DoubleStone, and only if a label persuades someone **and** bare-k1 wallets are ready before stronger-key wallets. No named scenario, published figure or starting result is like that.

### What hasn't changed

- **Two lines of `model.js` differ**, and a test checks that nothing else does.
- **Every setting, range, sweep and named scenario** is identical.
- **Holdouts and strict defaults** follow the same rules as before.

### Links and saved files

- New links start with `s323`. Links from versions 3.2 to 3.2.2 (`s32`) still open.
- If a scenario's DoubleStone figures can differ from those versions, the page, the copied summary and the JSON file say so.

### Added

- **Regression tests for DoubleStone**: wallet order, interim use, upgrades and their cost, conversion thresholds, time steps and links.
- **`tests/doublestone_check.py`**, a separate Python version of DoubleStone, which the existing Python check doesn't cover. That check is unchanged.
- **`tests/doublestone.js`**, which prints the before-and-after tables.

### Corrected wording

- The page said the label acts on owners whom defaults missed. The model does the reverse: defaults act on owners the label didn't persuade.

### Still limited

- **Nobody has measured what a public label is worth**, or what persuaded owners would do before a stronger wallet exists.
- **The page's time-step warning doesn't cover DoubleStone.** Close to a tie, finer steps can change who leads.
- The limits listed under versions 3.2.1 and 3.2.2 still apply.

## Version 3.2.2, 24 December 2026

A private release candidate. One wording fix, and `MODEL.md` joins the package. The model, its assumptions, its settings and its results are the same as in versions 3.2 and 3.2.1.

### What hasn't changed

- **The model's code.** `model.js` matches version 3.2 character for character once comments are removed.
- **Every result.** All balances and dates in 25 scenarios are identical to version 3.2, to the last digit.
- **Every setting, range, sweep and named scenario.** They're identical to version 3.2.1.
- **Links.** A link saved in version 3.2 or 3.2.1 opens here and gives the same numbers.

### What changed

| Finding | Response |
|---|---|
| The page said no early bare-k1 coins had been spent again when the amount was under 500 BTC | **Agreed, fixed.** In the review's example, `#s32-T-25-rP-12-rot-1`, it now says 217 BTC. The note on permanent holdouts had the same kind of cut-off, at 1 BTC, and is fixed too. |
| Fixed and linked holdouts can point to different designs | **Agreed, and explained in `MODEL.md`.** Both modes come down to one number: the share of bare-k1-preferring BTC whose owners refuse every Waystone-compatible option. Fixed holdouts are exactly linked holdouts at the matching share. |
| Two refusal results change with finer time steps | **Agreed, reproduced.** Strict defaults at 14% go from Waystone by 50,135 BTC to a tie at 47,363. Plain Hashstone at 31% goes from Waystone by 55,746 to a tie at 48,914. No other whole percentage changes. |
| Break-even refusal depends on backups | **Agreed, reproduced.** At 256 steps a month: 16.5% and 33.1% with 90% backups, 50.1% and 75.4% with 50%, 63.4% and 86.7% with 40%. |

### Added

- **`MODEL.md`**, copied exactly from the private repository and then updated. It has a new section on refusal, and corrected version references. Its list of what the Python check leaves out is now complete.
- **`tests/refusal.js`**, which prints the new tables from the model.
- **Tests** that check every table, code example, version number and file name in `MODEL.md` against the package.

### Still limited

- **Refusal, reconsideration and backup rates are illustrative assumptions.** No public survey of any of them was found. They decide who leads in a fast break.
- The limits listed under version 3.2.1 still apply.

## Version 3.2.1, 23 December 2026

Reporting and documentation only. The model, its assumptions and its results are the same as in version 3.2.

The version 3.2 audit recommended private external review and found no outstanding defect that should hold it back. Its scripts were run first against the unchanged version 3.2, and every remaining finding reproduces.

### What hasn't changed

- **The model's code.** `model.js` matches version 3.2 character for character once comments are removed.
- **Every result.** All balances and dates in 25 scenarios are identical to the last digit.
- **Every setting, range and named scenario.** One scenario's note is reworded.
- **Links.** A link saved in version 3.2 opens here and gives the same numbers.

| Compared with Waystone | Difference in BTC at risk, month 48 | Latest Waystone start that matches | Latest Hashstone start that matches |
|---|---:|---:|---:|
| Plain Hashstone, slow break | Waystone 445,349 less | 28 | None |
| Plain Hashstone, fast break | Waystone 193,075 less | 19 | 16 |
| Strict defaults, slow break | Waystone 193,760 less | 23 | 7 |
| Strict defaults, fast break | Hashstone 160,009 less | 16 | 19 |

### Response to each audit finding

| Finding | Response |
|---|---|
| Copied summaries and JSON files dropped the time-step warning | **Agreed, fixed.** Both now carry the page's warning, word for word. It names each affected comparison and gives both answers. In the audit's example that's plain Hashstone in a fast break: Waystone 114k less with monthly steps, Hashstone 106k less with 16. The JSON file also marks each comparison. |
| "One crossing at 64 steps" is false | **Agreed. This was our error.** Our search was too coarse. There are at least five, near month 20.7, and more steps don't settle it. The test now checks the result that is stable: months 21 to 24 qualify, and no others, at 1, 16, 64 and 256 steps a month. |
| A jump from exact equality was reported as "0 BTC less" and "no level point" | **Agreed, fixed.** The page and summary now say exactly level in month 18, then a jump. The JSON note is corrected too. |
| 66,463 BTC "gained a backup" with no backup coverage | **Agreed, fixed.** The page now says those coins could have one. It also gives the BTC on bare k1 with no usable backup, which is all 3.26M in that example. |
| The holdout panel guessed why a setting had no effect | **Agreed, fixed.** It gives a reason only when no backup can be used yet, which is certain. Otherwise it says only that the figures don't change. |
| "Hidden-key backups at 50%" also changes permanent holdouts' public keys | **Agreed, fixed** in the note, and on both settings. |
| Changing the public-key rate can move the slow-break date when owners pay to hide keys | **Agreed, fixed.** The statement now has that condition. The audit's example, month 12 to month 10, is a test. |
| The statement about a named lab was unsupported | **Agreed, removed.** The page now just says who makes Claude and ChatGPT. |
| 41% is approximate | **Agreed.** The page says "level at about 41%", beside the tie range. |

### Also corrected

- The note on the Waycover pledge no longer says it had no signatories. That was only true when read, and could go out of date.
- The figure for recently created outputs, a quarter exposed, now names its source. It was checked against the census: 977,559 of 3.91M BTC.
- Copied summaries now say that whole months are calculated directly and decimals are estimates.

- The version 3.2 entry below has one correction, marked in place. Other earlier entries are unchanged.

### Still limited

- **The time-step check covers the chosen dates only.** The audit tested 176 latest-month answers at 64 steps a month. Four changed, all within 5,097 BTC of level and well inside the tie band. Three named scenarios are involved: few holdouts, hidden-key backups at 50%, and bare-k1 wallets 12 months later.
- **The CSV has no warnings.** Its settings code reopens the page, which does.
- **Browser tests have only been run in Chrome and Chromium.**
- **Most settings about people and wallets are guesses.** That's still the main limit.

## Version 3.2, 23 December 2026

A corrective release. The version 3.1 audit's scripts were run first against the unchanged version 3.1, and every finding reproduces. Both release blockers were real and are fixed. The audit's eight checks now pass, from its own file, unchanged.

### Starting results don't change

Both designs activate in month 12, their first wallets are ready in month 18, and k1 breaks in month 48, December 2030. Whole months are the answer. The decimals are estimates.

| Compared with Waystone | Difference in BTC at risk | Latest Waystone start that matches | Latest Hashstone start that matches |
|---|---:|---:|---:|
| Plain Hashstone, slow break | Waystone 445,349 less | 28 (28.6) | None, even activating today |
| Plain Hashstone, fast break | Waystone 193,075 less | 19 (19.3) | 16 (16.5) |
| Strict defaults, slow break | Waystone 193,760 less | 23 (23.7) | 7 (7.7) |
| Strict defaults, fast break | Hashstone 160,009 less | 16 (16.8) | 19 (19.1) |

All 22 named scenarios also give the same balances as version 3.1. The two defects only showed with settings no named scenario uses. These results depend on the settings, most of which are guesses. `README.md` now has a table of where each one reverses.

### Response to each audit finding

**Blocker A: timing**

| Finding | Response |
|---|---|
| A jump was reported as an exact match and a tie | **Agreed, fixed.** With a break in month 24 and backups usable six months late, the answer is month 18, with no level point and no tie. The page says the result jumps from 109k BTC less to 417k more. |
| Two crossings inside one month were missed | **Agreed, fixed, with a caveat.** Both are found, at 18.09752 and 18.49933. See "Where I disagree". |
| Keep whole months authoritative | **Done.** They lead every timing result, in the page, the copied summary and the JSON file. Decimals are labelled as estimates. |
| Check the balance at every claimed level point | **Done.** A date is only called level if the two balances there are within 0.001 BTC. |
| Test ties separately | **Done.** Tie months are calculated directly too. |
| The map filled in between whole months | **Agreed, fixed.** Each square is now one pair of whole months. |
| The Python version made the same mistake | **Agreed, fixed.** It checks its own balances at each level point and rejects jumps. |

**Blocker B: wallets**

| Finding | Response |
|---|---|
| A default that wasn't out yet delayed people: 600,334 BTC | **Agreed, fixed.** The difference is now zero. The defect favoured Waystone. |
| Identical policies differed by 545,583 BTC when the default came late | **Agreed, fixed.** Also zero. |
| Test Hashstone with and without defaults before the default is offered | **Done, for random settings as well.** The two must be identical in every measure until that month. |
| "The two Hashstone lines overlap" isn't always true | **Agreed, fixed.** The sentence now follows the settings. With bare-k1 wallets 12 months later it says they're up to 996k BTC apart. At month 48 the gap is the audit's 249,014. |

**Reporting**

| Finding | Response |
|---|---|
| The CSV backup column was misnamed | **Agreed, fixed.** `bare_k1_no_backup_committed_btc` is now `bare_k1_created_before_backups_btc`. The README says how to get the current figure. |
| "None of it counts as having a backup" was wrong | **Agreed, fixed.** In the audit's example the page now says 66k of 1.34M BTC has gained one since. |
| Show the tie range beside 41% | **Done.** Exactly level at 40.99%. Waystone leaves less from 0 to 25%, it's a tie from 26 to 56%, and Hashstone leaves less from 57%. |
| "No permanent holdout is on bare k1" was wrong in month 24 | **Agreed, fixed.** It now says 134k BTC is, but no backup can be used yet. |
| Hashstone "leaves less even at 0%" while inside the tie band | **Agreed, fixed.** Both sides now get the same qualifier. |
| "Backups at 50%" left public keys at 90% | **Agreed, renamed** "Hidden-key backups at 50%", with a note. |
| 90% backups is unverified | **Agreed.** It's marked "Illustrative, not verified" on the setting, under the headline result, in the list of assumptions and in the README. |
| Two old test descriptions left out an assumption | **Agreed, fixed.** Both now name the early-backup treatment and give the other one too: 134,137 or 441,581 BTC, and 27.57 or 36.07 months. |

**Tests and documents**

| Finding | Response |
|---|---|
| The browser test failed under load | **Agreed, fixed.** It has no fixed waits. The page marks itself "done" once everything is up to date. Two copies pass side by side on an overloaded machine. |
| Text briefly disappeared after saving a link | **Fixed at the cause.** Saving a link no longer redraws the page. |
| Python didn't refuse everything it claimed to | **Agreed, fixed.** It now refuses DoubleStone and any case where blocks could fill up. The README lists what it covers. |
| Credit Written in Bitcoin's CC BY 4.0 data in the page | **Done,** with what was changed. |

### Where I disagree, or go further

- **The crossings inside one month aren't real dates.** The audit's example has seven, not three, and the monthly time step causes them. At month 18.25 the monthly model has Hashstone 10,625 BTC ahead. With 64 steps a month, Waystone is 29,982 ahead and there's one crossing, near month 20.7. *[Corrected in 3.2.1: "one crossing" was wrong. There are at least five at 64 steps, all near month 20.7.]* So they're found and saved in the JSON file, but the page says not to trust them. The whole-month answer, 21 to 24, is the same at 64 steps, in all 19 whole months.
- **The CSV keeps one backup column, not two.** The current figure is already the difference between two other columns, and a new column would break anything that reads the file by position.

### What's still limited

- **Estimates between whole months can miss a sliver.** On 420 random settings, 2,734,876 dates were compared with direct runs. Seven disagreed, all in two slivers inside a month, and at most 3,134 BTC from the limit. None of the 70,288 whole months disagreed.
- **Whole months are only as good as monthly steps.** The page compares the result on your dates with 16 steps a month, and warns if the lead changes. It doesn't do that for every other start date.
- **The Python version doesn't cover** full blocks, key hiding or several level points inside one month.
- **The browser test was run here in Chrome only.**
- **The assumptions are still guesses.** That's now the main limit, not the arithmetic.

### Corrections to version 3.1's own claims

- "Every stretch of matching months is found" wasn't true inside a month.
- "It refuses to run those", about the Python version, wasn't true for DoubleStone or full blocks.
- "The lead changes hands at about 41%" left out that the result is a tie from 26% to 56%.
- The withdrawn claim about shared delays used an example, 27.57 months, that needs early backups. Without them a shared delay leaves Waystone 36.07 months to spare, more than the 29.91 with its own delay.

The version 3.1 entry below is unchanged.

### Best places to challenge version 3.2

1. **Backups.** Do the earliest bare-k1 coins include one, and would permanent holdouts have one? Either answer can decide a fast break.
2. **Wallet readiness.** Two extra months for one design alone is enough to change who leads in a fast break.
3. **Holdouts.** 25% of BTC preferring bare k1 is a guess. The strict-defaults fast result reverses below 15%, and the plain fast result above 35%.
4. Holdouts are assumed to all prefer bare k1, and defaults never slow anyone down.
5. Coin sizes from 6 December are combined with public keys from 21 December, and large coins moved in between.
6. A fast break counts a public key and a stuck coin equally.

## Version 3.1, 23 December 2026

A corrective release. The version 3 review's scripts were run first, and every counterexample in it reproduces. All three release blockers were real and are fixed.

### Starting results don't change

Both designs activate in month 12, their first wallets are ready in month 18, and k1 breaks in month 48, December 2030.

| Compared with Waystone | Difference in BTC at risk | Latest Waystone start that matches | Latest Hashstone start that matches |
|---|---:|---:|---:|
| Plain Hashstone, slow break | Waystone 445,349 less | 28.6 | None, even activating today |
| Plain Hashstone, fast break | Waystone 193,075 less | 19.3 | 16.5 |
| Strict defaults, slow break | Waystone 193,760 less | 23.7 | 7.7 |
| Strict defaults, fast break | Hashstone 160,009 less | 16.8 | 19.1 |

Each date column holds the other design at month 18. These are results of the settings, most of which are guesses.

### What permanent holdouts' backups do

These owners reject every Waystone key type for everyday use. Version 3 gave them the same 90% backup rate as everyone else. Version 3.1 has a separate setting for them. Only fast breaks are affected.

| Permanent holdouts with a usable backup | Plain Hashstone, fast | Strict defaults, fast |
|---:|---:|---:|
| 0% | Waystone 486,906 less | **Waystone 133,822 less** |
| 25% | Waystone 405,286 less | Waystone 52,202 less |
| 50% | Waystone 323,666 less | Tie, 29,418 apart |
| 75% | Waystone 242,047 less | Hashstone 111,037 less |
| 90%, the starting point | Waystone 193,075 less | **Hashstone 160,009 less** |
| 100% | Waystone 160,427 less | Hashstone 192,657 less |

Against strict defaults the lead changes hands at about 41%. So Hashstone's one lead at the starting settings depends on a number nobody has measured. It isn't always decisive: with 5% holdouts Waystone leads at every backup rate, and with 60% Hashstone with strict defaults does.

### Which way the corrections cut

Only scenarios touched by a corrected rule changed. Fast break unless stated, BTC less at risk.

| Scenario | Version 3 | Version 3.1 | The version 3 error favoured |
|---|---|---|---|
| Stronger-key wallets 6 months later, plain | Tie | Waystone 815k | Hashstone |
| The same, strict defaults | Hashstone 221k | Waystone 599k | Hashstone |
| Bare-k1 wallets 12 months later, strict defaults | Waystone 319k | Waystone 70k | Waystone |
| The same, slow break | Waystone 255k | Waystone 205k | Waystone |
| Owners hide 30% of public keys a year, plain | Tie | Hashstone 193k | Waystone |
| The same, slow break | Waystone 288k | Waystone 107k | Waystone |

The first two rows depend on whether the earliest bare-k1 coins already include a backup path. If they do, version 3's numbers come back exactly. The page shows both, side by side.

### Reply to each review finding

**Blocker 1: timing**

| Finding | Response |
|---|---|
| The solver picked the nearest matching date, not the latest | **Agreed, fixed.** Every stretch of matching months is found and listed. In the review's example both 9.617 and 13.366 are reported wherever Hashstone is set, and the page says sooner isn't better. |
| Exact boundaries showed as month 17, not 18 | **Agreed, fixed.** Whole months are tested directly, before any searching between them. |
| Equal designs shown with a winner, or as "can't match" | **Agreed, fixed.** Equal, not started, no match, matched at an edge and matched throughout are separate results. |
| Practical ties hidden when there's no exact match | **Agreed, fixed.** The tie range is worked out separately. With a break in month 84 the page reports no exact match, and a tie up to month 9.8. |
| 50% and 75% milestones a month late | **Agreed, fixed.** Months 27 and 36. |
| Default thresholds wrong when nothing differs, or with no holdouts | **Agreed, fixed.** |
| Chart, table, text and export could disagree | **Agreed, fixed.** All use one function. |

**Blocker 2: wallets and backups**

| Finding | Response |
|---|---|
| Early bare k1 got backup credit before backups existed | **Agreed, fixed.** There are now two dates: when wallets can add a backup path, and when owners can spend through it. A coin created before the first has none until it's spent again. |
| Which treatment of early backups to start from | **A judgement, so both are shown.** This model defines stronger-key wallets as ones that can create, sign and recover, so a backup can't come earlier unless you say so. That choice favours Waystone whenever stronger-key wallets come second. It has no effect at the starting settings, where both arrive together. |
| Owners waited for a bare-k1 wallet they'd never use | **Agreed, fixed.** Owners who'd accept the strict default move when their own wallet is ready. If everyone accepts it, strict defaults and Waystone are now identical, however late bare-k1 wallets are. |
| Identical policies treated differently | **Agreed, fixed and tested** in both wallet orders. Taking the first available wallet now works both ways round too. |
| "A shared delay always costs Waystone less than its own delay" is false | **Agreed, withdrawn.** The review's example gives 35.91 months to spare, 29.91 with Waystone's own delay and 27.57 with a shared one. |
| Holdouts' backups may differ from other users' | **Agreed.** Separate setting, table above, a named scenario and a place in the sweeps. |

**Blocker 3: saved scenarios**

| Finding | Response |
|---|---|
| The two-year half-life was rounded from 3.61 to 4 | **Agreed, fixed.** Links keep every digit. |
| The fee wasn't saved, and reset ignored it | **Agreed, fixed.** The fee and the selected view are saved, exported and reset. |
| Test every scenario by saving and reopening it | **Done.** All 22 were saved, reopened in a real browser with empty storage and compared. 300 random unrounded scenarios are also tested without a browser. |

**Everything else**

| Finding | Response |
|---|---|
| "Finer time steps move dates by less than 0.05 months" is false | **Agreed, corrected** to up to 0.06. |
| Very fast settings can change who leads | **Agreed, with a warning instead of finer steps.** The page reruns the result at 16 steps a month and warns if the lead changes. Finer steps everywhere would slow the page to fix settings few people would choose. |
| "Never is proven" was too strong | **Fixed so that it holds.** "Never" is now backed by an upper limit that counts everyone still waiting as if they'd qualify. |
| Shared block space ignored key hiding | **Agreed, fixed.** 282,387 BTC in the review's example, not 435,682. |
| Paid key hiding was lost on moving to bare k1 | **Went further.** The review offered disclosure. The benefit now carries over, because losing it had no good reason and it favoured Waystone. |
| Size mode could describe impossible coins | **Agreed, fixed.** |
| Python dormancy rule differed | **Agreed, fixed.** It also now refuses settings it doesn't cover. |
| "19.8% of outputs of 0.01 BTC or more" | **Agreed, wrong.** It's 19.96%, or 18.49% after leaving out never-moving coins. |
| "Real size" of never-moving outputs | **Agreed.** Estimated size. |
| Impossible fixed holdout size exported as if used | **Agreed, fixed.** The export gives the size actually used. |
| Annual rate equation, fee label, whole virtual bytes | **Agreed, fixed.** |
| Cost totals leave out affordable small outputs | **Agreed, disclosed, not added.** Including them needs guesses about whether their owners would bother. |
| Sweeps left out several settings | **Agreed.** Bare-k1 readiness, taking the first wallet, wallet mix, fixed holdouts and backup timing are in. Block order is a pair of named scenarios. |
| The page led with how long Waystone could wait | **Agreed.** It now leads with BTC at risk on the chosen dates, then gives both designs' dates equal space. |
| "Hashstone has more key types to support" | **Agreed, removed.** |
| Notices, pinned inputs, scope of the tests, older pages' fonts | **Agreed, done.** See the README. |
| A grid of backups against defaults, readiness curves, fee feedback, more wallet groups | **Not added.** They're outside a corrective release. The page gives the defaults needed for a level result at your backup settings: 32% at 90% backups, and 85% at 50%. |

### Corrections to version 3's own claims

- The Python version did not agree to "a tiny fraction of a satoshi", as reported when version 3 was delivered. The largest difference was about 2 satoshis.
- Its 232 comparisons were 168 balances, 56 dates and 8 cases where neither found a match.

Version 3.1 compares 336 balances, which agree to 6 satoshis, and 139 dates, which agree to 0.0005 months. In 14 cases neither finds a match.

### Best places to challenge version 3.1

1. **Backups.** Do the earliest bare-k1 coins include one, and would permanent holdouts have one? Either answer can decide a fast break.
2. Every setting about people and wallets is still a guess, including 20% bare k1 and 25% holdouts.
3. The sweep ranges were chosen by hand, and the ranking depends on them.
4. Holdouts are assumed to all prefer bare k1, and defaults never slow anyone down.
5. Coin sizes from 6 December are combined with public keys from 21 December, and large coins moved in between.
6. A fast break counts a public key and a stuck coin equally.

## Version 3, 23 December 2026

The version 2 review was run first. Its script reproduces line for line, and every defect it marks is real.

### Results at the starting settings

Both designs activate in month 12 and their first wallets are ready in month 18. k1 breaks in month 48, December 2030. Gaps are in months.

| Comparison | Waystone's latest matching start, Hashstone fixed at 18 | Hashstone's latest matching start, Waystone fixed at 18 |
|---|---|---|
| Plain, slow break | 28.6 (10.6 later) | None, even activating today |
| Plain, fast break | 19.3 (1.3 later) | 16.5 (1.5 sooner) |
| Strict defaults, slow break | 23.7 (5.7 later) | 7.7 (10.3 sooner) |
| Strict defaults, fast break | 16.8 (1.2 sooner) | 19.1 (1.1 later) |

These are conditional results, not a recommendation. Several flip under plausible settings. The clearest cases:

| Change | Spare Waystone delay: plain slow | Strict slow | Plain fast | Strict fast |
|---|---:|---:|---:|---:|
| Starting point | 10.6 | 5.7 | 1.3 | -1.2 |
| P-521 wallets 6 months later under both designs | 7.2 | 4.9 | 0.0 | -1.1 |
| The same 6 months, Waystone only | 4.6 | -0.3 | -4.7 | -7.2 |
| Defaults cover single-signer wallets only | 10.6 | 7.8 | 1.3 | -0.2 |
| Half as many usable backups | 10.6 | 5.7 | 6.3 | 2.3 |
| Owners hide 30% of public keys a year | 19.4 | 13.0 | -0.2 | -2.2 |

### Reply to each review finding

| # | Finding | Response |
|---|---|---|
| 1 | The headline fixed the wrong date | **Agreed.** Both directions are shown with both dates, plus a map of every pair of start dates. |
| 1 | DoubleStone's offset counted wrongly | **Agreed, fixed.** With DoubleStone six months early, Waystone matches at 14.12, which is 2.12 months later. |
| 1 | Coins could move before activation | **Agreed, fixed.** Activation and wallet times can't go below zero. |
| 1 | "Same" reported when one design was active | **Agreed, fixed.** Not started, level everywhere, level only at an edge, and no matching date are now separate results. |
| 1 | Tie band ignored | **Agreed, fixed** wherever the page says who leads. |
| 1 | Hashstone tested from month 0 | **Partly disagree.** Wallets come after activation, so its earliest start is month 6 when they take 6 months. That makes plain Hashstone's shortfall 225k BTC, not 157k. The conclusion is the same. |
| 2 | Shared wallet work charged only to Waystone | **Agreed. This is the most important change.** Stronger-key wallets have one date for every option, with separate extra time for each design. |
| 2 | Owners facing a gap need choices | **Agreed.** They can wait, or use bare k1 first and pay for a second move. |
| 2 | Size of the shared two-month example | **Small difference.** The review left later upgrades running before stronger-key wallets existed. An upgrade needs those wallets, so here Waystone leads by 138k BTC, not 131k. |
| 2 | Coverage should be by BTC, among eligible owners | **Agreed.** Relabelled, and the page shows how much defaults must win over for the two to be level (32% in a fast break). |
| 2 | Custom wallets are outside the pledge | **Agreed, but not adopted as the starting point.** A pledge's scope doesn't tell us what those wallets will do. It's a named scenario, and it turns the strict fast result into a tie. |
| 2 | Fixed holdouts changed size | **Agreed, fixed.** The group keeps its size and is spread across BTC that prefers bare k1. Impossible sizes are flagged and left out of the sweeps. |
| 2 | Holdouts' clock unclear | **Agreed.** It starts when stronger-key wallets exist under that design, and the page says so. |
| 3 | "Never" came from a search limit | **Agreed, fixed.** Ceilings come from the coins themselves. 95% with 1% upgrading a year is found at months 2,358 and 1,458. |
| 3 | Wrong ceilings, and a target at the ceiling "reached" | **Agreed, fixed.** 89.28% and 81.55% match the review. |
| 3 | Willing BTC changed between months | **Agreed.** It now means everyone who would ever move. |
| 3 | Selected scenarios presented as one-at-a-time ranges | **Agreed, withdrawn.** Real one-at-a-time sweeps are separate from named scenarios, and the pace of moving varies both ways. |
| 3 | The break month isn't always the biggest factor | **Agreed.** The claim is gone and the bars rank themselves. |
| 4 | 0.42 BTC data-entry error | **Agreed, fixed.** Source data is stored in satoshis and must add up exactly. |
| 4 | Exposure not tied to the never-moving assumption | **Agreed.** The census rate now follows it. A custom rate and measured rates by size are also available. |
| 4 | BTC shares used for output counts | **Partly agree.** Rates by size now use separate output counts. The single rate stays for both, because a separate count gives 19.8% of outputs of 0.01 BTC or more, against 19.9% of BTC. |
| 4 | Public keys faded for free | **Agreed, fixed.** Hiding a key is a payment that uses block space. At 30% a year the plain fast result becomes a tie, instead of the clear reversal in version 2. |
| 4 | The paper's totals "higher than the census" | **Agreed, withdrawn.** At the same block they're 630 BTC lower. |
| 4 | Costs, repeat moves, 146 vB, a binding space scenario | **Agreed, all added.** 146 is an average over every output, including dust, so it's labelled as derived and can be changed. |
| 4 | No basis for a chosen middle weight | **Agreed, removed.** Only the slow and fast ends remain. |
| 5 | No basis for odds or a preference | **Agreed.** The page has never carried odds and makes no recommendation. |
| 6 | Licence, tests, pinned inputs, plain CSV, reset | **Agreed, done.** |
| 6 | Capacity sharing, event order, step size, embedded fonts | **Agreed, done.** Sixteen steps a month instead of one moves the starting dates by less than 0.05 months. |
| 6 | Readiness curves, varied turnover, fee-driven choices | **Not added.** Each needs several more unmeasured inputs. Wallet makers' answers should come first. |

### Found while building version 3

- **Never-moving outputs were overcounted.** Version 2 removed the same share of outputs as of BTC. Most of that BTC is in early 50 BTC outputs, so the pool now holds 38.4M outputs, not 36.7M. BTC results don't change.
- **Hiding keys has to be even-handed.** An early build applied it only to old addresses, which favoured Waystone. It now covers bare k1 too.
- **The public-key rate is a snapshot.** Counts found 35.7% on 6 December and 27.9% on 21 December.

### From version 2's numbers to version 3's

Millions of BTC at risk in month 48, slow / fast. Gaps are plain slow, plain fast, strict slow, strict fast. Each row adds to the one above.

| Change | Waystone | Hashstone | Strict defaults | Gaps |
|---|---|---|---|---|
| Version 2 as released | 0.479 / 2.396 | 0.924 / 2.588 | 0.673 / 2.236 | 10.55, 1.31, 5.62, -1.21 |
| Size band corrected, upgrades sized on the opening balance, never-moving outputs at real size | 0.479 / 2.396 | 0.928 / 2.593 | 0.675 / 2.238 | 10.61, 1.35, 5.66, -1.19 |
| Never-moving BTC 2.02M, public-key rate from the census | 0.476 / 2.394 | 0.921 / 2.587 | 0.669 / 2.234 | 10.61, 1.32, 5.66, -1.21 |
| First move takes 146 vB, not 120 | 0.476 / 2.394 | 0.921 / 2.587 | 0.669 / 2.234 | 10.61, 1.32, 5.66, -1.21 |

The starting numbers barely move. What changed is what they're said to mean, and how the model behaves away from the starting point.

### Best places to challenge version 3

1. Every setting about people and wallets is still a guess, including 20% bare k1, 25% holdouts and 90% backups.
2. The sweep ranges were chosen by hand, and the ranking depends on them.
3. Holdouts are assumed to all prefer bare k1.
4. Defaults never slow anyone down.
5. Coin sizes from 6 December are combined with public keys from 21 December, and large coins moved in between.
6. A fast break counts a public key and a stuck coin equally.

## Version 2, 23 December 2026

Common starting pool, two milestones, temporary holdouts, later upgrades and equal start dates. Its headline described the wrong direction. The full log is in the reviewer's package.

## Version 1, 23 December 2026

First version. Its eight published totals are still tested.
