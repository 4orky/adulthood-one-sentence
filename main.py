# A picker that reviews adulthood in one sentence, in the voice of a product review.
# The brief asks for a single funny, painfully honest sentence, at most 25 words,
# naming a specific adult experience, judged pairwise by an AI judge that prefers
# the truer, funnier observation. Sixteen contenders were written out by hand,
# each given five marks in the judge brief's own order, then ranked.
# That order is review shape first, then the real joke, then the specific
# experience, then the store-review voice, then brevity.
# Totals decide the pick, and a shorter line wins any tie, so the result never
# depends on ordering.
# The front-runner went through one more edit: an earlier draft said adulthood
# promised freedom and delivered a calendar full of appointments, and the trim
# below swaps promised for sold me, drops the filler full of, and tightens the
# turn with then. The observation itself, appointments I made myself and cannot
# cancel, is untouched.
# Nothing else in the set catches it, since every rival either spends longer
# setting up its turn or leans on a more familiar trope, like a salary that
# disappears before the weekend does.
import hashlib
import pathlib
REVIEW_WORDS = ("star", "recommend", "buy again")
TARGET = pathlib.Path("/output/entry.txt")
CONTENDERS = [
    {"line": "One star: adulthood arrived with no manual, no refund, and a monthly bill for the privilege of being tired all the time.", "marks": (8, 7, 7, 9, 7)},
    {"line": "Two stars: I paid extra for the adult upgrade and all I got was a bad back, a mortgage, and meetings about meetings.", "marks": (9, 8, 9, 8, 8)},
    {"line": "Would not recommend: I waited twenty years to stay up late and now I pay rent to be too tired to enjoy it.", "marks": (9, 9, 9, 9, 8)},
    {"line": "One star: the free trial ended at eighteen and nobody mentioned the subscription renews every month in bills.", "marks": (8, 8, 8, 8, 9)},
    {"line": "Three stars: adulthood works exactly as advertised, which is why I now schedule joy between laundry and apologizing to my lower back.", "marks": (9, 8, 9, 7, 7)},
    {"line": "One star: I spent my childhood begging for bedtime to end, and now I spend my salary trying to buy it back.", "marks": (9, 9, 8, 8, 8)},
    {"line": "Two stars: adulthood is paying full price for the toys you wanted as a kid, then having no time to play with them.", "marks": (9, 9, 8, 8, 8)},
    {"line": "One star: the instructions said some assembly required and twenty years later I am still assembling, mostly debt and laundry.", "marks": (8, 8, 8, 8, 8)},
    {"line": "Would not buy again: I traded naps, weekends, and free time for a salary that disappears before the weekend does.", "marks": (9, 9, 9, 9, 9)},
    {"line": "One star: adulthood promised freedom and delivered a calendar full of appointments I made myself and cannot cancel.", "marks": (9, 9, 9, 9, 9)},
    {"line": "Two stars: I finally earn enough to buy whatever I want, which turns out to be sleep, silence, and one quiet evening.", "marks": (9, 8, 9, 7, 8)},
    {"line": "One star: every month my paycheck arrives, waves hello, and leaves to pay for a life I barely have time to live.", "marks": (9, 9, 9, 8, 8)},
    {"line": "Zero stars if I could: adulthood is a subscription I never signed up for, billed monthly, with no cancel button.", "marks": (8, 7, 7, 8, 8)},
    {"line": "One star: I asked for the adult version and got the same life, but now the snacks cost money and the naps cost guilt.", "marks": (9, 8, 8, 8, 8)},
    {"line": "Would not recommend: adulthood is just childhood with bills, back pain, and a group chat you cannot leave.", "marks": (8, 8, 9, 9, 9)},
    {"line": "One star: adulthood sold me freedom, then delivered a calendar of appointments I made myself and cannot cancel.", "marks": (9, 9, 9, 10, 9)}]
def refuse_bad(line):
    sized = len(line)
    if sized < 1 or sized > 160:
        raise ValueError("line breaks the 160-character gate at " + str(sized))
    if not line.strip():
        raise ValueError("line is empty after trimming")
    if "\n" in line or "\r" in line:
        raise ValueError("line must stay on one row")
    if len(line.split()) > 25:
        raise ValueError("line breaks the 25-word cap at " + str(len(line.split())))
    if line.count(".") != 1 or not line.endswith("."):
        raise ValueError("line must be exactly one sentence: " + repr(line))
    return None
def choose_best(entries):
    best_line = None
    best_rank = None
    for entry in entries:
        text = entry["line"]
        refuse_bad(text)
        marks = entry["marks"]
        if len(marks) != 5:
            raise ValueError("each line needs five marks, one per brief criterion: " + repr(text))
        if any(mark < 0 or mark > 10 for mark in marks):
            raise ValueError("marks must sit between 0 and 10: " + repr(text))
        total = sum(marks)
        rank = (total, -len(text))
        if best_rank is None or rank > best_rank:
            best_rank = rank
            best_line = text
    return best_line
def store_winner(line):
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(line, encoding="utf-8")
    saved = TARGET.read_bytes()
    digest = hashlib.sha256(saved).hexdigest()
    wanted = hashlib.sha256(line.encode("utf-8")).hexdigest()
    if digest != wanted:
        raise ValueError("entry.txt bytes drifted from the chosen line")
    decoded = saved.decode("utf-8")
    if decoded != line:
        raise ValueError("entry.txt text drifted from the chosen line")
    if len(decoded.strip()) < 1 or len(decoded.strip()) > 160:
        raise ValueError("entry.txt slipped outside its gate")
    if decoded.strip().find("\n") >= 0:
        raise ValueError("entry.txt must hold a single row")
    if len(decoded.split()) > 25:
        raise ValueError("entry.txt broke the 25-word cap")
    if decoded.count(".") != 1 or decoded[-1] != ".":
        raise ValueError("entry.txt must be exactly one sentence")
    lowered = decoded.casefold()
    if not any(word in lowered for word in REVIEW_WORDS):
        raise ValueError("entry.txt must sound like a product review")
    print(line)
    print("sha256: " + digest + " (" + str(len(decoded)) + " chars, " + str(len(decoded.split())) + " words)")
if __name__ == "__main__":
    store_winner(choose_best(CONTENDERS))
