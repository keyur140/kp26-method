# Hello, KP26 World: the plan

This plan was written and frozen before the coin was flipped. `hello.py` refuses to run if it has changed.

## Question

Does Python's simulated coin land heads about half the time?

## What I expect

In 1,000 flips, the share of heads is between 45% and 55%.

## What would prove me wrong

A share of heads below 45% or above 55%. If that happens the report says "NOT as expected", and it is still
written and still reported.

## How it is tested

1. Master seed: 20261214 (the freeze date, 2026-12-14). Every random number comes from it.
2. The coin is flipped 1,000 times with the sub-seed named `flips`.
3. Before that, the same counting code is run on two coins with a known answer (sub-seeds `proof-fair` and
   `proof-rigged`): a rigged coin that lands heads 90% of the time must be caught, and a fair one must pass.
   If either check fails, the run stops.
4. The report is filled in by code from the counted numbers. No number is typed by hand.
