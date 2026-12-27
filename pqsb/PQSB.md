# Could early PQSB use offset a Bitcoin upgrade delay?

*27 December 2026 · Bitcoin Migration Simulator · Engine 3.2.5 · [One-page overview](PQSB-overview.pdf)*

[Practical Quantum Safe Bitcoin (PQSB)](https://delvingbitcoin.org/t/practical-quantum-safe-bitcoin/3228) lets holders move under existing Bitcoin rules. How much BTC would have to move early to match an upgrade that arrived on time?

## How much would have to move?

Compare each upgrade **on time without PQSB** with the **same upgrade delayed, with PQSB**. At the starting settings, activation is in month 12 and wallets are ready six months later. Half the BTC whose owners are willing and able to move but still waiting migrates every nine months. We compare fast-break exposure in month 48 (December 2030). This score combines BTC with exposed k1 keys and hidden-key BTC without a safe way to spend. It does not estimate theft.

| Delay from scheduled activation | Waystone | Hashstone with strict wallet defaults |
|---|---:|---:|
| 1 month | 5.7% | 6.0% |
| 3 months | 16.3% | 17.1% |
| **6 months** | **30.5%** | **31.7%** |
| 12 months | 52.9% | 54.5% |
| No activation by month 48 | 86.8% | 87.7% |

These are shares of the 18.09 million modelled BTC. Assume the same fraction of each group moves early by month 18, remains protected and can recover funds. Block space is sufficient. The two columns in the last row differ because the two on-time benchmarks differ.

The required share equals **1 − (on-time score ÷ delayed score)**, using both scores before early migration. These are monthly mathematical equalities, without the 50,000 BTC practical tie band. No evidence establishes any particular adoption rate.

## Why the assumed pace matters

Change the ordinary migration pace equally for both schedules. Hold early uptake timing fixed. Here is the effect on a **six-month delay**.

| Time for half the remaining willing BTC to move | Waystone | Hashstone with strict defaults | On-time Waystone BTC at risk without PQSB |
|---|---:|---:|---:|
| 9 months | 30.5% | 31.7% | 2.39 million |
| 18 months | 19.0% | 19.4% | 6.17 million |
| 36 months | 10.3% | 10.5% | 10.46 million |

Slower migration leaves more BTC at risk even when the upgrade arrives on time. That makes the benchmark easier to match. For example, 5 million BTC (27.6%) entering PQSB by month 18 would fall short for both upgrades at the nine-month pace and exceed both thresholds at the 18-month pace. This is a hypothetical scenario.

## What if PQSB is available either way?

As an illustration, suppose 5% of each group enters PQSB by month 18, or 904,557 BTC in total. With no upgrade by month 48, all 904,557 BTC reduce the fast-break score. With on-time upgrades at the starting pace, the additional reduction by month 48 is only 119,688 BTC for Waystone or 111,688 BTC for Hashstone with strict defaults. Most early adopters would have moved anyway.

With 5% uptake on **both** schedules, 95% of the original delay cost remains. A six-month Waystone delay then adds 996,443 BTC at risk. With 5% uptake **only on the delayed schedule**, the excess is 876,755 BTC. Which holders move, when they would otherwise have moved and whether onward spends compete for block space all matter.

[Anchorage Digital](https://www.anchorage.com/press-room/moving-bitcoin-through-a-post-quantum-vault-with-the-keys-in-our-hsm) ran PQSB signing searches inside its hardware security modules as a research demonstration. [Espresso](https://github.com/EspressoSystems/PQSB) describes its reference code as experimental and unaudited. Its [explorer](https://quantum.espressosys.com/) cannot identify all deposits before they are spent. These scenarios assume successful operation and do not recommend moving funds.

[Methods and reproduction](README.md) · [Delay table](delay-comparison.csv) · [Pace tests](pace-comparison.csv) · [Other scenarios](checkpoints.csv) · [Capacity](capacity.csv)
