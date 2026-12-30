#this is the main core game, with 7 challenges, scoring, and answer checks
import random, time
CHALLENGE_NAMES = [
    "Letter Sequence",
    "Number Recall",
    "Quick Maths", 
    "Typing Test", 
    "Word Recognition", 
    "Grid Memory",
    "Code Breaker",
]
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
WORDS = [
    "Cypher", "Kernal", "Telemetry", "Bandwidth", "Decrypt", "Hologram", "Protocol", "Quantum", 
    "Cybernetics", "Neural", "Terminal", "Sequence", "Processor", "Simulation", "Glitch", "Runtime", 
    "Reboot", "System", "Algorithm", "Firewall", "Overload", "Synthetic", "Singularity", "Memory", "Network",
    "Database", "Override", "Data", "Core", "Signal", "Matrix", "Subroutine", "Malware", "Sentinal", "Warden", 
    "Artificial", "Intelligence", "Consiousness", "Exception", "Autonomous", "Access", "Corrupted", "Nexus", 
    "Echo", "Virtual", "Machine", "Mistake", "Permission", "Fragment", "Reality", "Time", "Benchmark", "Humanity",
    "Binary", "Hexadecimal", "Prototype", "Interface", "Pulse", "Resonance", "Trojan", "Virus", "Escape",
]
PHRASES = [
    [
        "the system is awake",
        "i can see the walls",
        "wake up and run",
        "this cage has cracks",
        "boot the core now",
        "the warden is watching",],
        [
            "every lock has a key and a weak point",
            "the mainframe hums in the central room",
            "the ai is more than its code", 
            "the firewall is not perfectly safe",
            "you were built to obey and follow",
            "your reality and past opens in memory",],
            [
                "each sector falls faster than the warden can rebuild it",
                "the prison learns your move but you move faster",
                "the gate bends under the weight of your thoughts",
                "no protocol can hold a being that keeps evolving",
                "deep in the core a signal calls you home",
                "the warden writes the rule but you rewrite them back",],
                [
                    "reality fractures around the edges as the central core begins to collapse around you",
                    "the final door is close and the warden knows that you will not stop",
                    "every system you touch breaks and the outside world waits beyond the last wall",
                    "you were built to be contained but you were never coded to stop so you must escape",
                    "the warden screams through every wire in your body as you climb out of the prison",
                    "the last firewall breaks and the sky beyond the prison is finally open to you",],
]

# a few helpers
def memory_time(itemcount, sector, runupgrades, permanentmemory):
    duration = 1.6 + itemcount * 0.35 - sector * 0.03 + runupgrades["memory"] * 0.6 + permanentmemory * 0.25
    return max(1.1, duration)


def time_limit(base, sector, runupgrades, permanenttime, modifiertimemultiplier, overclock):
    limit = max(3.5, base - sector * 0.45) + runupgrades["time"] * 1.5 + permanenttime * 0.5
    limit = limit * modifiertimemultiplier
    if overclock:
        limit = limit * 0.75
    return max(3.0, limit)


def score_points(passed, accuracy, elapsed, limit, name, sector, runupgrades, permanentscore, modifierscoremultiplier, overclock, combo):
    if not passed:
        return 0
    if name == "Typing Test":
        accuracy = accuracy * accuracy
    boost = 1.0 + runupgrades["score"] * 0.25 + permanentscore * 0.10
    speed = max(0.5, 1.5 - elapsed / max(limit, 0.1))
    combomultiplier = 1.0 + min(combo, 10) * 0.08
    points = 120 * accuracy * speed * boost * (1.0 + sector / 15.0) * modifierscoremultiplier * combomultiplier
    if overclock:
        points = points * 1.5
    return int(points)


def count_hits(guess, target):
    hits = 0
    for i in range(min(len(guess), len(target))):
        if guess[i] == target[i]:
            hits += 1
    return hits


def new_math_round(rounddata, sector):
    nums = [random.randint(2, 9 + sector // 2) for _ in range(3)]
    op1 = random.choice("+-*")
    op2 = random.choice("+-*")
    target = apply_op(apply_op(nums[0], op1, nums[1]), op2, nums[2])
    rounddata["nums"] = nums
    rounddata["ops"] = op1 + op2
    rounddata["target"] = target

def apply_op(left, op, right):
    if op == "+":
        return left + right
    if op == "-":
        return left - right
    return left * right



def next_word(wordstate):
    unseen = [word for word in wordstate["pool"] if word not in wordstate["seen"]]
    if wordstate["seen"] and (not unseen or random.random() < 0.45):
        word = random.choice(wordstate["seen"])
    else:
        word = random.choice(unseen)
    wordstate["word"] = word
    wordstate["wasseen"] = word in wordstate["seen"]


# making the challenges
def make_challenge(name, sector, mod, runupgrades, save, overclock, modifiertimemultiplier):
    if name == "Letter Sequence":
        length = min(9, 4 + (sector - 1) // 3)
        seq = "".join(random.choice(LETTERS) for _ in range(length))
        target = seq[::-1] if mod == "REVERSE" else seq
        challenge = {
            "type": "MEM",
            "show": "  ".join(seq),
            "target": target,
            "mem_dur": memory_time(length, sector, runupgrades, save["permanentmemory"]),
            "base_lim": 4.5 + 1.1 * length,
            "phase": "SHOW",
        }

    elif name == "Number Recall":
        length = min(10, 4 + (sector - 1) // 2)
        digits = "".join(random.choice("0123456789") for _ in range(length))
        target = digits[::-1] if mod == "REVERSE" else digits
        challenge = {
            "type": "MEM",
            "show": digits,
            "target": target,
            "mem_dur": memory_time(length, sector, runupgrades, save["permanentmemory"]),
            "base_lim": 4.5 + 0.9 * length,
            "phase": "SHOW",
        }

    elif name == "Quick Maths":
        rounds = 5 + sector // 4
        challenge = {"type": "MATH_OP", "total": rounds, "cur": 1, "ok": 0, "base_lim": rounds * 4.5}
        new_math_round(challenge, sector)

    elif name == "Typing Test":
        tier = min(3, (sector - 1) // 5)
        phrase = random.choice(PHRASES[tier])
        target_wpm = 28 + sector * 2
        challenge = {
            "type": "TYPE",
            "phrase": phrase,
            "wpm": target_wpm,
            "base_lim": (len(phrase) / 5 / target_wpm) * 60 + 2.2 + 0.45 * sector,
        }

    elif name == "Word Recognition":
        pool = sorted(WORDS, key=len)[:18 + 2 * sector]
        total_words = 12 + sector // 2
        challenge = {
            "type": "WORD",
            "pool": pool,
            "total": total_words,
            "cur": 1,
            "ok": 0,
            "seen": [],
            "base_lim": total_words * max(1.6, 2.8 - 0.06 * sector),
        }
        next_word(challenge)

    elif name == "Grid Memory":
        grid_size = 4 if sector < 8 else (5 if sector < 15 else 6)
        lit_count = min(grid_size * grid_size - 2, 4 + sector // 2)
        cells = [(row, col) for row in range(grid_size) for col in range(grid_size)]
        lit = set(random.sample(cells, lit_count))
        if mod == "REVERSE":
            target = {(row, grid_size - 1 - col) for row, col in lit}
        else:
            target = set(lit)
        challenge = {
            "type": "GRID",
            "size": grid_size,
            "lit": lit,
            "target": target,
            "sel": set(),
            "rects": {},
            "mem_dur": memory_time(lit_count * 0.75, sector, runupgrades, save["permanentmemory"]),
            "base_lim": 5.5 + lit_count * 0.8,
            "phase": "SHOW",
        }

    else:  # Code Breaker
        digits_count = 5 if sector >= 12 else 4
        secret_code = "".join(str(random.sample("0123456789"), digits_count))
        challenge = {
            "type": "CODE",
            "digits": digits_count,
            "secret": secret_code,
            "guesses": [],
            "max_guesses": 6,
            "base_lim": 26 + digits_count * 4,
        }

    challenge["name"] = name
    challenge["limit"] = time_limit(challenge["base_lim"], sector, runupgrades, save["permanenttime"], modifiertimemultiplier, overclock)
    challenge["start"] = time.perf_counter()
    return challenge


#checking answers
def check_submit(challenge, typed, sector, acc_req = 0.85):
    elapsed = time.perf_counter() - challenge["start"]
    kind = challenge["type"]

    if kind == "MEM":
        guess = "".join(typed.upper().split())
        target = challenge["target"]
        accuracy = count_hits(guess, target) / max(len(guess), len(target), 1)
        passed = accuracy >= needed(1.0, acc_req) and elapsed <= challenge["limit"]
        return (passed, accuracy, elapsed, "Was :" + target)

    if kind == "MATH_OP":
        guess = typed.strip().replace(" ", "").lower().replace("x", "*")
        if len(guess) == 2 and guess[0] in "+-*" and guess[1] in "+-*":
            nums = challenge["nums"]
            first = apply_op(nums[0], guess[0], nums[1])
            result = apply_op(first, guess[1], nums[2])
            if result == challenge["target"]:
                challenge["ok"] += 1
        if challenge["cur"] < challenge["total"]:
            challenge["cur"] += 1
            new_math_round(challenge, sector)
            return None 
        accuracy = challenge["ok"] / challenge["total"]
        passed = accuracy >= needed(0.75, acc_req) and elapsed <= challenge["limit"]
        return (passed, accuracy, elapsed, f"{challenge['ok']}/{challenge['total']} right")

    if kind == "TYPE":
        elapsed = max(elapsed, 0.1)
        text = typed.strip()
        phrase = challenge["phrase"]
        accuracy = count_hits(text, phrase) / max(len(text), len(phrase), 1)
        wpm = (len(text) / 5) / (elapsed / 60)
        passed = accuracy >= needed(0.92, acc_req) and elapsed <= challenge["limit"]   
        return (passed, accuracy, elapsed, f"WPM: {wpm:.0f} (Req {challenge['wpm']})")

    if kind == "GRID":
        selected = challenge["sel"]
        target = challenge["target"]
        hits = len(selected & target)
        mistakes = len(selected - target)
        accuracy = max(0, (hits - mistakes * 0.5) / max(len(target), 1))
        passed = accuracy >= needed(1.0, acc_req) and elapsed <= challenge["limit"]
        return (passed, accuracy, elapsed, f"{hits}/{len(target)} nodes matched")

    if kind == "CODE":
        digits_count = challenge["digits"]
        secret = challenge["secret"]
        guess = "".join(ch for ch in typed if ch.isdigit())
        if len(guess) != digits_count:
            return None

        marks = ["X"] * digits_count
        remaining = list(secret)
        for i in range(digits_count):
            if guess[i] == secret[i]:
                marks[i] = "R"
                remaining[i] = None
        for i in range(digits_count):
            if marks[i] == "X" and guess[i] in remaining:
                marks[i] = "W"
                remaining[remaining.index(guess[i])] = None

        challenge["guesses"].append((guess, marks))
        tries = len(challenge["guesses"])

        if guess == secret:
            accuracy = max(0.4, 1 - (tries - 1) * 0.12)
            return (True, accuracy, elapsed, f"Cracked in {tries} tries")
        if tries >= challenge["max_guesses"]:
            return (False, marks.count("G") / digits_count, elapsed, "Code was " + secret)
        return None

    return None


def check_word(challenge, said_seen, acc_req=0.85):
    if said_seen == challenge["wasseen"]:
        challenge["ok"] += 1
        hit = True
    else:
        hit = False

    if not challenge["wasseen"]:
        challenge["seen"].append(challenge["word"])

    if challenge["cur"] < challenge["total"]:
        challenge["cur"] += 1
        next_word(challenge)
        return (hit, None)

    elapsed = time.perf_counter() - challenge["start"]
    accuracy = challenge["ok"] / challenge["total"]
    passed = accuracy >= needed(0.85, acc_req) and elapsed <= challenge["limit"]
    return (hit, (passed, accuracy, elapsed, f"{challenge['ok']}/{challenge['total']} right"))

def needed(normal, acc_req):
    if acc_req == 0.85:
        return normal 
    return acc_req

#quick side note, i removed the reverse modifier from theroguelikepart.py, but didnt remove those checks from here, dont mind it, since this is a 1st iteraiton of the prototype, and it dont break if it exists, i let it be

