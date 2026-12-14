# Seeds in short

## The rules

1. The master seed is the date the design was frozen, written as YYYYMMDD (2026-10-25 gives 20261025). It is
   written in the config and the registration and never changes afterwards.
2. Every other seed is derived: SHA-256 of "master:stream:stream...", first 8 bytes, modulo 2 to the power of the
   bit count. In code: `kp26kit.sub_seed(master, "items", 3)`. The same names always give the same seed; different
   names give unrelated seeds.
3. Development data uses a separate development seed. A self-check (`kp26kit.assert_disjoint`) confirms that no
   development item equals a registered item. If they overlap, that is a seed collision and the run must stop.
4. Never type a seed by hand in analysis code (`random.seed(42)`); derive it. Never use randomness with no seed.
5. Runs save the seeds they used, so any single item or sample can be rebuilt.
6. When a result could hinge on luck, report it over several named seeds.

## What a seed does not promise

The same seed can still give different numbers on a different random-number generator, library version, CPU or
GPU, thread count or AI model build. Pin versions, record the environment (`env/ENVIRONMENT.json`), set AI models
to temperature 0 with a fixed seed, and treat a rerun on another machine as evidence to collect.
