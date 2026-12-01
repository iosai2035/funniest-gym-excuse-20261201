#!/usr/bin/env python3
"""The Funniest Gym Excuse -- the Excuse Selection Engine.

Picks the single funniest excuse for skipping the gym today from a
curated lexicon of candidate lines, using the judge's own five
published criteria, in their published order:

  1. Plainly a one-line excuse for skipping the gym today.
  2. The bigger laugh: a turn the reader does not see coming, with
     a payoff that lands on the last few words.
  3. Sounds like something a real person would actually say to get
     out of a workout, grounded in a recognisable reason to miss
     the gym.
  4. Earns its laugh from one specific, vivid detail rather than a
     vague claim or a joke anyone could have written.
  5. Fits in one breath and keeps every word doing work, with
     nothing padded or repeated. Shock value for its own sake does
     not count.

The judge goes through the criteria in order, lets the first one
where two lines differ decide, and only lets a later one matter when
it differs by much more. This engine mirrors that: candidates are
compared criterion by criterion, in order, and the first differing
criterion decides. A tied score line is settled by the higher total,
then the shorter line, then alphabetical order, so the pick is fully
deterministic: no randomness, no time, no network, no environment
dependence, standard library only.

Craft notes (mechanisms only -- every line below is drafted here,
none copied from any source):

  * Misdirection: the setup points the mind at the obvious meaning,
    the payoff flips to a second meaning. The surprising phrase goes
    LAST, so the laugh lands on the final beat.
  * Literal-minded logic taken to its conclusion: a test rep becomes
    a verdict, a tracker reading becomes the official record, a
    broken lift turns the stairs into leg day.
  * The body / home staging a tiny revolt: knees, backs and legs
    resign, vote, or file paperwork; the couch, the bed and the
    slippers stage sit-ins and file complaints.
  * One specific, vivid concrete detail: a named object, a precise
    number, a small domestic scene -- one squat, twelve calories,
    the walk to the fridge, a cat sitting on the gym clothes.
  * Deadpan understatement: the obstacle is small, the surrender is
    total, and the line reports it like a weather forecast.

The winning line is written to /output/entry.txt (or to the path in
OUTPUT_PATH when that is set, for local testing only).
"""

import os
import sys
from functools import cmp_to_key

# The five published criteria, in the judge's published order.
CRITERIA = (
    "on_subject",
    "surprise",
    "plausible",
    "specific",
    "brevity",
)

CRITERION_TITLES = {
    "on_subject": "1. Plainly a one-line excuse for skipping the gym today",
    "surprise": "2. Bigger laugh, unseen turn, payoff on the last words",
    "plausible": "3. Sounds like a real person getting out of a workout",
    "specific": "4. One specific, vivid detail, not a vague claim",
    "brevity": "5. One breath, every word doing work",
}

# Each candidate: the line, one score 0-5 per criterion, and a short
# note per criterion saying why the score fits. Scores are honest
# readings of the published brief, not numbers tuned to a favourite:
# the weak lanes (the oldest gym cliches) are scored too, as
# controls, and they lose on the early criteria.
#
# Scoring discipline:
#   on_subject -- 5: the line is plainly an excuse for skipping the
#                 gym today; lower only if it drifts off-topic.
#   surprise   -- 5: the last word(s) snap the setup somewhere
#                 unseen; 4: a good twist, partly telegraphed;
#                 3: a mild or familiar payoff; 1-2: no turn at all.
#   plausible  -- 5: words a real person would actually text their
#                 trainer; lower when the voice turns cartoonish or
#                 the premise needs explaining.
#   specific   -- 5: one named object, precise number, or small
#                 domestic scene carrying the joke; 2 or less for
#                 vague claims anyone could have written.
#   brevity    -- 5: 75 chars or under; 4: under ~95; 3: under
#                 ~120; 2: longer. (The gate allows 200; the judge
#                 rewards fewer words, so length is scored, not
#                 just capped.)
LEXICON = (
    {
        "line": "I did one squat to test my legs and they submitted their two weeks' notice.",
        "scores": {"on_subject": 5, "surprise": 5, "plausible": 5,
                   "specific": 5, "brevity": 5},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today: the legs refused, so no workout.",
            "surprise": "A test squat should reassure; instead the legs quit their job -- the payoff 'two weeks' notice' lands last.",
            "plausible": "Exactly the kind of message a real person texts their trainer, dressed up one notch.",
            "specific": "One squat, one precise bureaucratic detail: the two weeks' notice.",
            "brevity": "75 chars, 15 words; nothing to cut.",
        },
    },
    {
        "line": "I did one squat to check my legs and they handed in their two weeks' notice.",
        "scores": {"on_subject": 5, "surprise": 5, "plausible": 5,
                   "specific": 5, "brevity": 4},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "Same twist as the winner: a test rep ends in a resignation.",
            "plausible": "Same real-person voice as the winner.",
            "specific": "One squat, the two weeks' notice.",
            "brevity": "76 chars; one char longer than the winner, and 'handed in' is a hair less crisp than 'submitted'.",
        },
    },
    {
        "line": "I bent down to tie my shoes and my back filed for early retirement.",
        "scores": {"on_subject": 5, "surprise": 4, "plausible": 5,
                   "specific": 5, "brevity": 5},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "Tying shoes is an innocent setup and the back retiring is a snap -- but bending down is the classic back-injury trigger, so the reader half-expects a complaint.",
            "plausible": "Everyone has felt their back complain bending down; the voice stays human.",
            "specific": "Tying shoes, early retirement -- one small scene, one precise detail.",
            "brevity": "67 chars, 15 words; nothing to cut.",
        },
    },
    {
        "line": "My knees held an emergency meeting this morning and voted unanimously for retirement.",
        "scores": {"on_subject": 5, "surprise": 5, "plausible": 5,
                   "specific": 5, "brevity": 4},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "Knees holding a meeting is absurd; the unanimous vote for retirement is the snap.",
            "plausible": "Aching knees in the morning are a genuinely recognisable reason to skip.",
            "specific": "An emergency meeting, a unanimous vote -- the bureaucracy is the vivid detail.",
            "brevity": "85 chars; the meeting setup costs words.",
        },
    },
    {
        "line": "My back sent me a calendar invite for a rest day, and I don't argue with management.",
        "scores": {"on_subject": 5, "surprise": 4, "plausible": 5,
                   "specific": 5, "brevity": 4},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "The calendar invite is a good twist, but 'management' is telegraphed once the invite appears.",
            "plausible": "A rest day ordered by your own back is a reason anyone recognises.",
            "specific": "A calendar invite from your own back is one concrete, modern detail.",
            "brevity": "84 chars.",
        },
    },
    {
        "line": "My watch says I burned 12 calories walking to the fridge, so today's workout is officially done.",
        "scores": {"on_subject": 5, "surprise": 5, "plausible": 5,
                   "specific": 5, "brevity": 3},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "A fridge walk counted as a workout -- literal-minded logic taken to its conclusion, payoff last.",
            "plausible": "People really do quote their watch's calorie count as if it were a verdict.",
            "specific": "12 calories, the walk to the fridge -- a precise number and a small domestic scene.",
            "brevity": "96 chars; the premise needs its words.",
        },
    },
    {
        "line": "I put my gym clothes on and my cat sat on them, which is legally binding in this house.",
        "scores": {"on_subject": 5, "surprise": 4, "plausible": 5,
                   "specific": 5, "brevity": 4},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "A cat sitting on clothes is familiar; 'legally binding' is the twist, but the cat gag is well worn.",
            "plausible": "Cat owners will recognise the scene instantly; the voice is a real text to a trainer.",
            "specific": "The cat on the gym clothes is one vivid domestic scene.",
            "brevity": "87 chars.",
        },
    },
    {
        "line": "I was going to go, then my body held a vote and the motion to stay in bed passed 1-0.",
        "scores": {"on_subject": 5, "surprise": 4, "plausible": 5,
                   "specific": 4, "brevity": 4},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "A body holding a vote is a good turn; '1-0' is the punch, but the setup gives it away.",
            "plausible": "Staying in bed after a body vote is a recognisable feeling.",
            "specific": "The 1-0 vote is one concrete detail, but 'my body' is vaguer than a named part.",
            "brevity": "85 chars.",
        },
    },
    {
        "line": "The lift is broken, so the stairs are leg day, and I already did leg day climbing out of bed.",
        "scores": {"on_subject": 5, "surprise": 4, "plausible": 4,
                   "specific": 4, "brevity": 4},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "The stairs-as-leg-day logic turns on itself; the payoff is good but the chain is long.",
            "plausible": "Climbing out of bed as leg day is a stretch a real person might joke about, but it is a stretch.",
            "specific": "The broken lift and the stairs are concrete, but two details compete for the line.",
            "brevity": "93 chars.",
        },
    },
    {
        "line": "I tried to leave for the gym but my slippers staged a sit-in at the front door.",
        "scores": {"on_subject": 5, "surprise": 4, "plausible": 4,
                   "specific": 4, "brevity": 4},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "Slippers staging a sit-in is a fresh image; the payoff is the sit-in itself.",
            "plausible": "The voice is human, but nobody's slippers actually block the door -- the premise is whimsy, not a reason.",
            "specific": "The slippers at the front door are one concrete image.",
            "brevity": "79 chars.",
        },
    },
    {
        "line": "I laced my shoes, stood up, and my lower back filed a formal letter of resignation.",
        "scores": {"on_subject": 5, "surprise": 4, "plausible": 5,
                   "specific": 5, "brevity": 4},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "Same resignation device as the winner, but 'formal letter of resignation' spells out what 'two weeks' notice' implies.",
            "plausible": "A back complaining on standing up is a real, recognisable reason.",
            "specific": "Lacing shoes, standing up, the letter -- the scene is vivid.",
            "brevity": "83 chars; 'formal letter of' is padding the winner avoids.",
        },
    },
    {
        "line": "I stretched for the gym, pulled something, and now the warm-up is the workout.",
        "scores": {"on_subject": 5, "surprise": 4, "plausible": 5,
                   "specific": 4, "brevity": 4},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "The warm-up becoming the workout is a neat logic flip, but a gentle one.",
            "plausible": "Pulling something while stretching is a real, believable mishap.",
            "specific": "'Something' is deliberately vague -- the line never names what was pulled.",
            "brevity": "78 chars.",
        },
    },
    {
        "line": "My pre-workout kicked in at 2 a.m., so technically I already trained in my sleep.",
        "scores": {"on_subject": 5, "surprise": 4, "plausible": 4,
                   "specific": 4, "brevity": 4},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "Training in your sleep is a good literal-minded twist.",
            "plausible": "Pre-workout at 2 a.m. is a real mistake, but the sleep-training claim is a joke, not a reason.",
            "specific": "2 a.m. is one precise detail.",
            "brevity": "81 chars.",
        },
    },
    {
        "line": "My gym bag is packed and my shoes are tied, but my couch has filed a formal complaint.",
        "scores": {"on_subject": 5, "surprise": 3, "plausible": 4,
                   "specific": 4, "brevity": 4},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "The couch complaining is a familiar trope; the reader sees the complaint coming.",
            "plausible": "The couch keeping you home is a feeling everyone knows, but it is a feeling, not a reason.",
            "specific": "A packed bag, tied shoes, a complaint -- the scene is set, but no single detail carries it.",
            "brevity": "86 chars.",
        },
    },
    {
        "line": "My water bottle leaked all over my gym bag, so my workout today is mopping.",
        "scores": {"on_subject": 5, "surprise": 3, "plausible": 5,
                   "specific": 4, "brevity": 5},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "Mopping as the workout is a mild payoff; the leak points at it from the start.",
            "plausible": "A leaked bottle ruining a gym bag is a genuinely believable mishap.",
            "specific": "The leaked bottle and the gym bag are concrete, but the payoff is a chore, not a snap.",
            "brevity": "75 chars, tight.",
        },
    },
    {
        "line": "I was halfway out the door when my bed reminded me it does cardio every time I get up.",
        "scores": {"on_subject": 5, "surprise": 3, "plausible": 4,
                   "specific": 4, "brevity": 4},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "The bed doing cardio is a cute twist, but the setup hands it over early.",
            "plausible": "Getting up being cardio is a joke, not a reason a trainer would accept.",
            "specific": "Halfway out the door is a vivid moment, but the payoff is generic.",
            "brevity": "86 chars.",
        },
    },
    {
        "line": "My fitness tracker says I'm already at 98% of my daily goal, and who am I to argue with data.",
        "scores": {"on_subject": 5, "surprise": 4, "plausible": 4,
                   "specific": 4, "brevity": 3},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "Arguing with data as an excuse is a good twist, but the punch lands on 'data', a flat word.",
            "plausible": "People really do treat tracker goals as verdicts.",
            "specific": "98% is one precise number, but the line never says what the goal is.",
            "brevity": "93 chars.",
        },
    },
    {
        "line": "I did a push-up to test the floor and the floor won.",
        "scores": {"on_subject": 5, "surprise": 3, "plausible": 4,
                   "specific": 3, "brevity": 5},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "The floor winning is a small shrug of a payoff, not a snap.",
            "plausible": "A failed push-up is believable, but the line reads as a quip, not an excuse.",
            "specific": "One push-up is concrete, but 'the floor won' names no detail.",
            "brevity": "52 chars, the shortest line in the pool.",
        },
    },
    {
        "line": "I put on my gym shoes and immediately pulled a muscle in my motivation.",
        "scores": {"on_subject": 5, "surprise": 3, "plausible": 3,
                   "specific": 3, "brevity": 5},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "Pulling a muscle in your motivation is a wordplay twist, not a turn of events.",
            "plausible": "Nobody texts their trainer about an injured motivation; the voice is a joke, not an excuse.",
            "specific": "'Motivation' is abstract -- the line has no concrete object.",
            "brevity": "71 chars, tight.",
        },
    },
    {
        "line": "I warmed up by reaching for the remote and pulled something, so the gym will have to wait.",
        "scores": {"on_subject": 5, "surprise": 3, "plausible": 4,
                   "specific": 4, "brevity": 4},
        "notes": {
            "on_subject": "A direct excuse for skipping the gym today.",
            "surprise": "The remote as a warm-up is a mild gag; the payoff is a shrug.",
            "plausible": "Reaching for the remote is a recognisable couch moment.",
            "specific": "The remote is one concrete object.",
            "brevity": "90 chars.",
        },
    },
    {
        "line": "I'll start on Monday, I promise.",
        "scores": {"on_subject": 5, "surprise": 1, "plausible": 5,
                   "specific": 1, "brevity": 5},
        "notes": {
            "on_subject": "It is an excuse for skipping the gym today.",
            "surprise": "CONTROL: the oldest gym cliche there is -- no turn, no payoff, the reader wrote it before reading it.",
            "plausible": "Real people say it constantly, which is exactly why it is not funny any more.",
            "specific": "CONTROL: no detail at all -- no object, no number, no scene.",
            "brevity": "32 chars, but brevity cannot rescue a line with nothing in it.",
        },
    },
    {
        "line": "I'm too tired today, I'll go tomorrow.",
        "scores": {"on_subject": 5, "surprise": 1, "plausible": 5,
                   "specific": 1, "brevity": 5},
        "notes": {
            "on_subject": "It is an excuse for skipping the gym today.",
            "surprise": "CONTROL: 'too tired' is the first excuse everyone reaches for -- zero turn.",
            "plausible": "Real, but so common it is invisible.",
            "specific": "CONTROL: 'too tired' is a vague claim with no detail.",
            "brevity": "38 chars.",
        },
    },
    {
        "line": "My dog ate my gym bag.",
        "scores": {"on_subject": 5, "surprise": 1, "plausible": 2,
                   "specific": 2, "brevity": 5},
        "notes": {
            "on_subject": "It is an excuse for skipping the gym today.",
            "surprise": "CONTROL: the homework-eating dog, transplanted to the gym -- the reader sees it coming from the first word.",
            "plausible": "Nobody's dog eats a whole gym bag; the premise is a borrowed school joke.",
            "specific": "CONTROL: a gym bag is named, but the scene is recycled, not vivid.",
            "brevity": "22 chars.",
        },
    },
    {
        "line": "It's leg day and my legs are still sore from last time.",
        "scores": {"on_subject": 5, "surprise": 1, "plausible": 4,
                   "specific": 2, "brevity": 4},
        "notes": {
            "on_subject": "It is an excuse for skipping the gym today.",
            "surprise": "CONTROL: 'still sore' is the default gym excuse -- no turn at all.",
            "plausible": "Sore legs are a real reason, which is why the line is an excuse and not a joke.",
            "specific": "CONTROL: 'sore' is a vague claim with no scene and no number.",
            "brevity": "55 chars.",
        },
    },
    {
        "line": "I forgot my gym clothes at home.",
        "scores": {"on_subject": 5, "surprise": 1, "plausible": 5,
                   "specific": 1, "brevity": 5},
        "notes": {
            "on_subject": "It is an excuse for skipping the gym today.",
            "surprise": "CONTROL: a flat report of a forgotten item -- no turn, no payoff.",
            "plausible": "Real and common, which is why it is not funny.",
            "specific": "CONTROL: gym clothes are named, but nothing vivid happens with them.",
            "brevity": "32 chars.",
        },
    },
)


def compare(a, b):
    """Compare two candidates the way the judge does: criterion by
    criterion, in the published order; the first differing criterion
    decides. Ties fall through to the higher total, then the shorter
    line, then alphabetical order (deterministic)."""
    for criterion in CRITERIA:
        if a["scores"][criterion] != b["scores"][criterion]:
            return b["scores"][criterion] - a["scores"][criterion]
    total_a = sum(a["scores"].values())
    total_b = sum(b["scores"].values())
    if total_a != total_b:
        return total_b - total_a
    if len(a["line"]) != len(b["line"]):
        return len(a["line"]) - len(b["line"])
    return -1 if a["line"] < b["line"] else (1 if a["line"] > b["line"] else 0)


def pick_best(candidates):
    """Return the winning candidate, deterministically."""
    return sorted(candidates, key=cmp_to_key(compare))[0]


def validate(line):
    """The competition gate: UTF-8 text, 1-200 characters, not only
    whitespace, exactly one line, no leading or trailing whitespace
    (stray spaces would waste the judge's brevity criterion)."""
    if not line or not line.strip():
        raise ValueError("entry is empty or only whitespace")
    if line != line.strip():
        raise ValueError("entry has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    chars = len(line)
    if chars > 200:
        raise ValueError("entry is %d characters, over the 200 cap" % chars)
    line.encode("utf-8")  # raises if not valid UTF-8-encodable text
    return chars


def main():
    winner = pick_best(list(LEXICON))
    chars = validate(winner["line"])

    output_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    out_dir = os.path.dirname(output_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(winner["line"] + "\n")

    # Round-trip check: what landed on disk must be exactly the
    # winning line plus one trailing newline, and must still pass
    # the gate. A program that cannot verify its own output is not
    # a program worth submitting.
    with open(output_path, "r", encoding="utf-8", newline="") as fh:
        written = fh.read()
    if written != winner["line"] + "\n":
        raise ValueError("round-trip check failed: file content differs")
    validate(written.rstrip("\n"))

    print("The Funniest Gym Excuse -- selection table")
    print("==========================================")
    ranked = sorted(LEXICON, key=cmp_to_key(compare))
    for rank, cand in enumerate(ranked, 1):
        marks = " ".join(
            "%s=%d" % (c, cand["scores"][c]) for c in CRITERIA
        )
        total = sum(cand["scores"].values())
        print("%2d. [%2d] (%3d chars) %s" % (rank, total, len(cand["line"]), cand["line"]))
        print("        %s" % marks)
    print()
    print("Winner (%d chars): %s" % (chars, winner["line"]))
    print("Wrote: %s" % output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
