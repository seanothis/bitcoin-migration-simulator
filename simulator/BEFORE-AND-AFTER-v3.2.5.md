# Before and after: version 3.2.5

**Only reporting changed.** Every monthly balance, activation date and wallet date is the same as in version 3.2.4. "Before" is version 3.2.4 and "after" is version 3.2.5.

## 1. Limits that are only approached

In both cases below, every design has the same willing pool. A fraction of it is always still deciding, so no design ever reaches the limit.

| Settings | Target | Before | After |
|---|---:|---|---|
| `half-1-block-2-vb-180-stay-10-hold-0` | 90% | Waystone month 90. The other four never quite | All five never quite |
| `target-99-half-1-block-2-stay-1-hold-0` | 99% | Waystone and both strict-default options month 82. The other two never quite | All five never quite |

**Cause.** Version 3.2.4 checked whether the share stopped changing the next month. Nearly full blocks held moves back until month 90. By then only 0.0000000000000034 BTC was still undecided, under every design. That's far below one satoshi, and too small to show in the share. Whether the last digits happened to match decided who got a month.

**Correction.** The model now asks whether anyone left could still add to the share. It looks at the groups of owners at their starting size, never at how close the share is.

**How far it spread.** We tried 672 settings where all five designs must agree. Version 3.2.4 gave a wrong month in 16 and disagreed between designs in 3. All 16 had a one-month half-life and 2% or 3% of block space. This grid was chosen to look for trouble, so it says nothing about how common the error was.

**Limits that really are reached are kept.** In the example from version 3.2.4, 74% and 75% are still reached in month 5, and 76% never is. A limit reached in month 126 is still reported too.

## 2. Nobody willing to move

| Settings | Waystone, 90% of willing BTC | Before | After |
|---|---|---|---|
| `bL-100-bM-100-bS-100-hold-100-temp-0` | Nobody is willing | Month 0 of 0 ever willing | N/A. No willing BTC |
| The same with `hold-99p9999999` | 0.018 BTC is willing | Month 0 of 0 ever willing | Month 48 of under 1 BTC ever willing |

In the JSON file, the first case has a null month and the reason `no_willing_btc`. The second case wasn't in the review. It had the same cause: a rounding allowance larger than the amount itself.

## 3. Hidden warnings

With `T-52-actD-m2-half-1-hold-5-temp-100-come-1-exp-0-backup-100-expMode-free`, both DoubleStone options change from equal to a practical tie in a fast break. Hashstone stays equal.

| | Before | After |
|---|---|---|
| On the page, in the copied summary and in the JSON file | No warning | A warning naming both DoubleStone options |

The change is from 0.00097 to 0.00103 BTC, either side of the 0.001 BTC limit for "equal". It means nothing in practice, but a changed answer should never be hidden. The warning says the amount is under 1 BTC. When DoubleStone and Hashstone really do give the same result, there's still only one warning.

## What was checked

- **Monthly records:** all 13,310, for 22 scenarios, five options and months 0 to 120, are identical to version 3.2.4 to the last digit.
- **CSV files:** all 22 are byte-identical when downloaded from both pages.
- **Ordinary milestones:** all 39,000 compared are unchanged. That's every whole target from 50% to 99% in the named scenarios, and 250 random settings.
- **Limits:** the new rule agrees with an independent oracle in all 14,481 cases. The oracle slows everyone down, gives them plenty of room and watches whether the share still rises. It never looks at how close the share is.
- **Not covered by Python:** milestones and DoubleStone's start dates. Both are checked in JavaScript only.

`node tests/milestone-limits.js` repeats the 672-setting grid, the oracle and the 39,000 comparisons. `test-results/` has the logs.
