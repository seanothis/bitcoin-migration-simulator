"""Recompute the timing table from distributions of event dates.

Restricted to equal readiness, spare capacity, Reset behaviour and no rotation.
No engine import. Run with Python 3.9+ from any working directory.
"""
import csv
from functools import lru_cache
import math
from pathlib import Path

POOL = 20_121_519.84183232 - 10_378.66921557 - 2_020_000
PUBLIC = (5_617_017.06 - 2_020_000) / (20_128_047.94 - 2_020_000)
OPT_OUT = 1 - .90 * (.80 + .50) / 2
SAMPLE = 5_000_000


@lru_cache(None)
def exposure(option, half, steps, elapsed):
    n = elapsed * steps
    if n == 0:
        return POOL
    # Per-step retention for a first move, reconsideration and later upgrade.
    a = 2 ** (-1 / (half * steps))
    b = 2 ** (-1 / (18 * steps))
    t = .90 ** (1 / (12 * steps))
    if option == 'W':
        # The 2.5% permanent group never moves to W. Another 2.5% can
        # start moving on the same step as first reconsideration.
        after_reconsideration = math.fsum(
            (1 - b) * b**(i-1) * a**(n-i+1) for i in range(1, n+1)
        )
        return POOL * (.95 * a**n + .025 + .025 * (b**n + after_reconsideration))
    # A default can influence those who reconsider before or at first move.
    # A later upgrade can happen from the next step after that first move.
    flexible = math.fsum(
        (1 - a) * a**(i-1) * t**(n-i) * OPT_OUT * (.15 + .025 * (1 - b**i))
        for i in range(1, n+1)
    )
    # Owners already on bare k1 can upgrade from the reconsideration step.
    reconsidered_after_move = math.fsum(
        (1 - b) * b**(j-1) * (1 - a**(j-1)) * t**(n-j+1) for j in range(1, n+1)
    )
    bare_without_reconsideration = .025 * (1 - a**n) * (1 + b**n)
    bare = flexible + bare_without_reconsideration + .025 * reconsidered_after_move
    return POOL * (a**n + bare * (1 - (1 - PUBLIC) * .9))


def verify():
    expected = {(o, h, k, d) for o in ('W', 'HX') for h in (9, 18, 36)
                for k in (1, 16, 256) for d in ('6', 'no_activation_by_48')}
    errors = []
    with Path(__file__).with_name('pace-comparison.csv').open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            o, delay = row['option'], row['activation_delay_months']
            half, k = int(row['move_half_life_months']), int(row['steps_per_month'])
            key = (o, half, k, delay)
            if key not in expected or row['month'] != '48':
                raise ValueError(f'Unexpected score or duplicate row {key}')
            expected.remove(key)
            a = exposure(o, half, k, 30)
            d = exposure(o, half, k, 24 if delay == '6' else 0)
            q = SAMPLE / POOL
            values = {
                'on_time_no_PQSB_fast_BTC': a,
                'delayed_no_PQSB_fast_BTC': d,
                'uptake_pct_for_equality_vs_on_time_none': 100 * (1 - a/d),
                'uptake_BTC_for_equality_vs_on_time_none': POOL * (1 - a/d),
                'illustrative_early_BTC': SAMPLE,
                'illustrative_early_pct': 100 * q,
                'on_time_with_5m_fast_BTC': (1-q) * a,
                'delayed_with_5m_fast_BTC': (1-q) * d,
                'extra_fast_delayed_5m_vs_on_time_none_BTC': (1-q) * d - a,
                'extra_fast_delayed_5m_vs_on_time_5m_BTC': (1-q) * (d-a),
            }
            for column, value in values.items():
                gap = abs(value - float(row[column]))
                tolerance = 1e-4 if '_BTC' in column else 1e-7
                if not gap <= tolerance:
                    raise ValueError(f'{key} {column} differs by {gap}')
                errors.append(gap)
    if expected:
        raise ValueError(f'Missing combinations {expected}')
    print(f'Passed {len(errors)} comparisons across 36 timing scenarios.')


if __name__ == '__main__':
    verify()
