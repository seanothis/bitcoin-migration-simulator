# Before and after: DoubleStone in version 3.2.3

**Verdict: the calculations are ready to freeze for external review and interface work.** Both issues affect DoubleStone only. Every Waystone and Hashstone result is identical to version 3.2.2, to the last digit. The assumptions about people remain unmeasured, and freezing the calculations doesn't change that.

"Before" is version 3.2.2, whose code is the same as version 3.2's. "After" is version 3.2.3.

## The two findings

**1. A calculation error, now fixed.** `reachNeeded(..., 'D')` asks how much of the eligible BTC wallet defaults must win over for DoubleStone to match Waystone. It named an option that doesn't exist, so it always stopped with an error. It never gave a wrong number, and nothing on the page used it.

**2. A change of assumption.** Under DoubleStone, a public label persuades some owners who would otherwise choose bare k1.

| | Before | After |
|---|---|---|
| Bare-k1 wallets come first | Persuaded owners take bare k1 at once | They wait for a stronger-key wallet, except for the share set to take the first wallet |
| Moving on from that bare k1 | At the slow rate for owners who want bare k1, 10% a year in the starting settings | At the normal pace, with a second payment |
| Stronger-key wallets come first, or both together | They take stronger keys | The same |

**Why it changed.** The page says owners wait for the wallet they want unless they're set to take the first one. Before, persuaded owners ignored that setting. A label is also part of the address rules, so owners can know about it from activation. A strict default is different: it's an offer a wallet can't make until it's ready.

**The case against.** The old rule could be defended. Nobody can create a strict address until a stronger-key wallet exists, so a label might persuade people only at the moment they choose. The new rule assumes they act on it sooner. Nobody has measured either. The figures below show how much the choice matters.

## Results before and after

Everything else is at the starting settings, with k1 breaking in month 48. Each cell compares DoubleStone with Waystone: who leaves less BTC at risk, and by how much. A tie is a gap of 50,000 BTC or less. Bold marks a change of leader.

| Label persuades, and stronger-key wallets come | Plain, slow | Plain, fast | Strict defaults, slow | Strict defaults, fast |
|---|---|---|---|---|
| 5%, 1 month later | Waystone 419,957 → 418,623 | Waystone 294,996 → 288,277 | Waystone 199,189 → 197,855 | tie 14,833 → 21,552 |
| 10%, 1 month later | Waystone 400,095 → 397,426 | Waystone 267,121 → 253,683 | Waystone 190,947 → 188,277 | tie 26,402 → 39,840 |
| 20%, 1 month later | Waystone 360,371 → 355,032 | Waystone 211,371 → 184,495 | Waystone 174,461 → 169,122 | **tie 49,538 → DoubleStone 76,414** |
| 5%, 2 months later | Waystone 415,870 → 413,306 | Waystone 415,857 → 402,951 | Waystone 212,135 → 209,572 | Waystone 129,933 → 117,026 |
| 10%, 2 months later | Waystone 397,540 → 392,413 | Waystone 390,133 → 364,320 | Waystone 204,529 → 199,401 | Waystone 119,257 → 93,445 |
| 20%, 2 months later | Waystone 360,881 → 350,626 | Waystone 338,684 → 287,059 | Waystone 189,315 → 179,060 | **Waystone 97,906 → tie 46,281** |
| 5%, 6 months later | Waystone 396,780 → 390,272 | Waystone 796,288 → 763,527 | Waystone 250,615 → 244,107 | Waystone 591,159 → 558,397 |
| 10%, 6 months later | Waystone 383,629 → 370,614 | Waystone 777,833 → 712,310 | Waystone 245,158 → 232,142 | Waystone 583,500 → 517,977 |
| 20%, 6 months later | Waystone 357,329 → 331,298 | Waystone 740,923 → 609,877 | Waystone 234,243 → 208,212 | Waystone 568,182 → 437,136 |

The size of the effect depends on wallet dates and backups. If stronger-key wallets come first, or both come together, nothing changes:

| Label persuades 20% | Plain, slow | Plain, fast | Strict defaults, slow | Strict defaults, fast |
|---|---|---|---|---|
| Both wallets together | Waystone 359,336, unchanged | Waystone 72,362, unchanged | Waystone 158,065, unchanged | DoubleStone 210,105, unchanged |
| Stronger-key wallets 6 months earlier | Waystone 376,012, unchanged | Waystone 224,532, unchanged | Waystone 160,993, unchanged | DoubleStone 131,782, unchanged |
| 6 months later, half take the first wallet | Waystone 357,329 → 331,298 | Waystone 740,923 → 609,877 | Waystone 234,243 → 208,212 | Waystone 568,182 → 437,136 |
| 6 months later, early bare k1 has a backup | Waystone 357,329 → 331,298 | DoubleStone 78,623 → 92,344 | Waystone 234,243 → 208,212 | DoubleStone 251,364 → 265,085 |
| The same, and half take the first wallet | Waystone 357,329 → 331,298 | DoubleStone 382,779 → 407,906 | Waystone 234,243 → 208,212 | DoubleStone 555,520 → 580,647 |

- **Taking the first wallet makes no difference to exposure in the third row.** Owners who take bare k1 as a stopgap catch up at the same pace as owners who wait, so both groups are equally exposed. The stopgap still costs a second payment. With early backups it does change exposure.
- **The change usually favours DoubleStone, but not always.** We made 2,000 comparisons on random settings where the rule applies. DoubleStone left less BTC at risk in 1,854, more in 102 and the same in 44. In all 102, more BTC was still on old addresses, because persuaded owners were waiting. In each of them, either wallets could add backups early, or new bare-k1 keys were public less often than old ones.

### Where the leader changes

We tested labels persuading 1% to 30%, with stronger-key wallets 1 to 12 months after bare-k1 wallets, for both kinds of DoubleStone and both breaks. **The leader changes in 19 of 1,440 combinations.** All are strict defaults in a fast break:

- **One month later, label 13% to 20%:** a tie becomes a DoubleStone lead.
- **Two months later, label 20% to 30%:** a Waystone lead becomes a tie.

With 256 steps a month there are also 19, starting one point lower: 12% to 18%, and 19% to 30%. `node tests/doublestone.js 256` checks all 1,440 that way.

| Strict defaults, fast break, label 20% | 1 step a month | 16 | 64 | 256 |
|---|---|---|---|---|
| Stronger-key wallets 2 months later | **Waystone 97,906 → tie 46,281** | **Waystone 94,590 → tie 42,965** | **Waystone 94,421 → tie 42,796** | **Waystone 94,379 → tie 42,754** |
| Stronger-key wallets 1 month later | **tie 49,538 → DoubleStone 76,414** | DoubleStone 52,848 → 79,724 | DoubleStone 53,016 → 79,892 | DoubleStone 53,058 → 79,934 |

The first row is the reviewer's test case. Our figures match theirs at both resolutions: 97,906 to 46,281 BTC, and 94,379 to 42,754. The second row shows why ties need care. With monthly steps the leader changes, but with finer steps DoubleStone already led before.

### Default conversion DoubleStone needs

This is the share of eligible BTC that strict defaults must win over for DoubleStone to match Waystone in a fast break, with both wallets ready together. With no label effect it's the same as Hashstone's, as it should be.

| Label persuades | Level with Waystone | Practical tie |
|---:|---:|---:|
| 0% | 32.0% | 23.7% to 40.3% |
| 10% | 24.4% | 15.2% to 33.6% |
| 20% | 15.0% | 4.6% to 25.3% |
| 30% | 2.8% | 0.0% to 14.7% |

At 256 steps a month, the 20% row is level at 14.0% instead of 15.0%.

## What kind of change is each one?

| Kind | What belongs here |
|---|---|
| Calculation error | `reachNeeded(..., 'D')` failing. |
| Changed assumption | How owners persuaded by a label act when bare-k1 wallets come first. |
| Consequence of that assumption | Every changed figure above, including the 19 changes of leader. They follow from the rule and are not evidence for it. |
| Still unknown | How many owners a label would persuade, what they'd do before a stronger wallet exists, when each kind of wallet would be ready, how many owners would refuse Waystone, and how many have backups they can use. |

## Do earlier conclusions still hold?

**Yes.** All four starting comparisons between Waystone and Hashstone are unchanged:

| Against Waystone, month 48 | Gap in BTC | Latest Waystone wallet month | Latest Hashstone wallet month |
|---|---:|---:|---:|
| Plain Hashstone, slow break | Waystone 445,349 less | 28 | None |
| Plain Hashstone, fast break | Waystone 193,075 less | 19 | 16 |
| Strict defaults, slow break | Waystone 193,760 less | 23 | 7 |
| Strict defaults, fast break | Hashstone 160,009 less | 16 | 19 |

So are the refusal, backup and reversal tables, and all 22 named scenarios. No earlier version published a DoubleStone figure where the new rule applies.

## Old links and saved files

- **Old links still open.** Links from versions 3.2 to 3.2.2 start with `s32`. New ones start with `s323`.
- **The same settings can give different DoubleStone figures.** That happens only if a label persuades someone and bare-k1 wallets come first. The page, the copied summary and the JSON file say so for every scenario like that.
- **Files already exported keep their old figures.** To tell them apart, check the version in the JSON file, or the `settings_code` column in the CSV.
- **Version 3.2.2 refuses `s323` links**, so it can't show new scenarios with old rules.

## What was checked, and by what

| Calculation | JavaScript tests | Existing Python check | New DoubleStone Python check |
|---|:---:|:---:|:---:|
| Waystone and Hashstone balances | ✓ | ✓ 20 cases | ✓ 14 cases |
| Waystone and Hashstone start dates | ✓ | ✓ | |
| DoubleStone balances and space for second moves | ✓ | | ✓ 14 cases |
| DoubleStone conversion thresholds | ✓ | | ✓ |
| DoubleStone start dates | ✓ | | |
| Milestones | ✓ | | |
| Full blocks, key hiding, fixed holdouts, exposure by coin size | ✓ | | |
| Steps shorter than a month | ✓ | | |

Both Python checks share the model's assumptions. They show the arithmetic is right, not that the assumptions are.

One test needs no second implementation. With no wavering holdouts, a label that persuades some owners is the same thing as fewer owners preferring bare k1. So DoubleStone must match a Hashstone run with that lower preference. It does, on random settings that include full blocks and key hiding, using version 3.2's own Hashstone code.

## Every file changed

| File | Why |
|---|---|
| `model.js` | The two corrections, one line each, and comments |
| `state.js` | Version, the `s323` link code, old links still open, and the test for when DoubleStone's figures differ |
| `ui.js` | The note about differing figures, the label setting's description, saved-state key and file names |
| `shell.html` | The rule for persuaded owners, version notes and version numbers |
| `index.html` | Rebuilt with `build.py` |
| `MODEL.md` | The label assumption and the other reading of it, link codes, and what Python covers |
| `README.md` | Version, link rules, what Python covers, and the file list |
| `CHANGELOG.md` | The version 3.2.3 entry |
| `BEFORE-AND-AFTER.md` | New. This document |
| `tests/run.js` | New section 12 for DoubleStone. The check that the code matches version 3.2 now allows exactly two differences. Link and settings checks accept the new code |
| `tests/browser.py` | New link codes, and checks for the note and for old links |
| `tests/doublestone.js` | New. Prints the tables here |
| `tests/doublestone_check.py`, `tests/doublestone-results.json` | New. The separate Python check and its saved output |
| `previous-versions/version-3.2.2.html` | New. The version 3.2.2 page, unchanged |
| `test-results/` | Logs and checksums from this version |

Not changed: `checks.js`, `build.py`, `data/`, `fonts/`, `LICENSE`, the existing Python check with its cases and results, every other test file, and every earlier version.
