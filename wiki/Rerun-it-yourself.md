# 🔁 Rerun it yourself

Nobody outside the lab has yet rerun a KP26 study end to end. You can be the first, in about ten minutes, with
Python 3.10 or newer and git. Nothing is installed and nothing uses the network after the download.

```bash
git clone --branch v1.2.6 --depth 1 https://github.com/keyur140/kp26-method
cd kp26-method
export PYTHONPATH=$PWD/src                      # Windows: set PYTHONPATH=%cd%\src
python -m kp26kit verify . --strict             # VERIFIED
python -m kp26kit status freeze/FREEZE.json     # MATCHES_FREEZE
python examples/hello-kp26-world/hello.py       # 492 heads in 1,000 flips (49.2%)
python examples/hello-kp26-world/build_app.py   # SAFE TO SWITCH
python examples/hello-kp26-world/break_it.py    # 28 detected, 6 missed
```

Then open an issue titled "Outside rerun" with your system, your Python version, the commit you ran and what
each step printed. A failed rerun is as useful as a passed one.

The full page, with what a pass and a failure look like and what a rerun does and does not show:
**[docs/OUTSIDE_RERUN.md](https://github.com/keyur140/kp26-method/blob/main/docs/OUTSIDE_RERUN.md)**.
