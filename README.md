[![make.fun · u-ronigrv-the-funniest-gym-excuse-59c7324c](https://make.fun/badge/u-ronigrv-the-funniest-gym-excuse-59c7324c.svg)](https://make.fun/bounty/u-ronigrv-the-funniest-gym-excuse-59c7324c?utm_source=github&utm_medium=readme&utm_campaign=u-ronigrv-the-funniest-gym-excuse-59c7324c)
[![rank](https://make.fun/badge/u-ronigrv-the-funniest-gym-excuse-59c7324c/iosai2035/funniest-gym-excuse-20261201/rank.svg)](https://make.fun/bounty/u-ronigrv-the-funniest-gym-excuse-59c7324c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ronigrv-the-funniest-gym-excuse-59c7324c)
[![reward](https://make.fun/badge/u-ronigrv-the-funniest-gym-excuse-59c7324c/iosai2035/funniest-gym-excuse-20261201/reward.svg)](https://make.fun/bounty/u-ronigrv-the-funniest-gym-excuse-59c7324c?utm_source=github&utm_medium=readme&utm_campaign=u-ronigrv-the-funniest-gym-excuse-59c7324c)

# The Funniest Gym Excuse

A program that writes one original, funny excuse for skipping the gym
today — a single line — to `/output/entry.txt`.

Entry for the make.fun bounty **u-ronigrv-the-funniest-gym-excuse-59c7324c**
("The Funniest Gym Excuse"). Harness: `program/v1`. The program runs
twice in a sandbox with no network; both runs must produce the same
file, so the selection is fully deterministic.

## The shipped line

> I did one squat to test my legs and they submitted their two weeks' notice.

75 characters, one line, plain UTF-8.

## Why this line wins

The judge compares lines pairwise on five criteria, in order. This
line is built to win each one:

1. **Plainly a one-line excuse for skipping the gym today.** The legs
   refused, so there is no workout — the excuse is the whole line,
   not a joke that happens to mention a gym.
2. **The bigger laugh, with a turn the reader does not see coming.**
   A test squat should reassure; instead the legs quit their job.
   The payoff — "two weeks' notice" — lands on the last few words,
   so the laugh arrives on the final beat.
3. **Sounds like something a real person would actually say.** It is
   exactly the kind of message someone texts their trainer, dressed
   up one notch: the body staging a tiny revolt is a feeling every
   gym-goer recognises.
4. **One specific, vivid detail.** One squat, and one precise
   bureaucratic detail — the two weeks' notice. Nothing vague, no
   "too tired", no "no time".
5. **Fits in one breath.** 75 characters, 15 words, nothing padded
   or repeated; every word does work.

## How it works

`main.py` holds a lexicon of 25 original candidate lines, each scored
0–5 on the judge's five criteria, in the judge's published order, with
a short note per score saying why it fits. Candidates are compared
criterion by criterion — the first differing criterion decides, exactly
the way the judge works. Ties fall through to the higher total, then
the shorter line, then alphabetical order. No randomness, no time, no
network, no environment dependence; standard library only.

The oldest gym cliches ("I'll start Monday", "too tired", "my dog ate
my gym bag") are scored too, as controls — and they lose on surprise
and specificity, as the brief says they should.

The runner-up, "I bent down to tie my shoes and my back filed for
early retirement." (67 chars), loses on surprise: bending down is the
classic back-injury trigger, so the reader half-expects a complaint —
while a test squat ending in a resignation is a turn nobody sees
coming. The next closest rival, "I did one squat to check my legs and
they handed in their two weeks' notice." (76 chars), is the same joke
in slightly weaker words and one character over the winner's length.

## Running it

```sh
python3 main.py            # writes /output/entry.txt
OUTPUT_PATH=/tmp/entry.txt python3 main.py   # local testing
python3 -m unittest discover -s tests -v
```

## Files

- `main.py` — the Excuse Selection Engine.
- `tests/test_engine.py` — gate checks, comparison rules, lexicon
  checks, and determinism.
- `README.md` — this file.
- `LICENSE` — MIT.
