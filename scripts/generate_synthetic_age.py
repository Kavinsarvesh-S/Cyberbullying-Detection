"""Generate diverse, realistic synthetic age-based cyberbullying samples.

Covers:
1. Anti-elderly / boomer / senior ageism (direct insults, tech exclusion, workplace dismissal)
2. Anti-youth / child / teen dismissal & online harassment (gaming, social media, gatekeeping)
3. School / peer grade-level bullying statements (matching real cyberbullying_tweets age domain)
4. Generational / mid-life age shaming across online spaces

Avoids racial, religious, or gendered slurs so Stage 2 / multi-class boundaries stay clean.
"""
import csv
import html
import os
import random
import re
import string

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_PATH = os.path.join(BASE_DIR, "data", "external_cache", "synthetic_age.csv")

URL_RE = re.compile(r"https?://\S+|www\.\S+")
MENTION_RE = re.compile(r"@\w+")
RT_RE = re.compile(r"\brt\b")
NUMBER_RE = re.compile(r"\d+")
PUNCT_TABLE = str.maketrans("", "", string.punctuation)


def normalize_for_dedup(text: str) -> str:
    t = html.unescape(str(text)).lower()
    t = URL_RE.sub(" ", t)
    t = MENTION_RE.sub(" ", t)
    t = RT_RE.sub(" ", t)
    t = t.translate(PUNCT_TABLE)
    t = NUMBER_RE.sub(" ", t)
    return " ".join(t.split())


OPENERS = [
    "", "", "", "",
    "honestly ", "seriously ", "lol ", "lmao ", "bro ", "bruh ", "look ",
    "wait ", "imagine ", "no way ", "frankly ", "man ", "listen ", "oof ",
]

CLOSERS = [
    "", "", "", "",
    " smh", " fr", " tbh", " lol", " lmao", " seriously", " honestly", " gtfo", " grow up",
]

ELDER_LABELS = [
    "boomer", "old man", "old timer", "grandpa", "grandma", "senior citizen",
    "dinosaur", "fossil", "ancient relic", "geriatric", "retiree", "pensioner",
    "old fart", "gray hair", "old head", "elderly person", "washed up boomer",
    "60 year old", "70 year old", "55 year old", "outdated fossil", "old geezer",
]

ELDER_ADJ = [
    "useless", "senile", "clueless", "outdated", "irrelevant", "pathetic", "delusional",
    "slow", "washed up", "bitter", "stubborn", "grumpy", "obsolete", "feeble",
    "ignorant", "helpless", "embarrassing", "out of touch", "braindead", "forgetful",
]

ELDER_ACTIONS = [
    "log off the internet", "go back to the nursing home", "retire already",
    "take your meds and log off", "stay off social media", "stop embarrassing yourself online",
    "stick to facebook", "stop commenting on things you cannot understand",
    "let younger people handle this", "go yell at clouds somewhere else",
    "get off this app", "leave the gaming lobby", "stop acting like your opinion matters",
    "learn how technology works before typing", "sit down and stay quiet",
]

ELDER_CONTEXTS = [
    "in a gaming lobby", "on social media", "in the comments", "in this thread",
    "at the office", "on tiktok", "on twitter", "in a group chat", "in tech",
    "in modern society", "on discord", "at work", "on reddit", "in the stream",
]

YOUTH_LABELS = [
    "little kid", "toddler", "middle schooler", "12 year old", "13 year old",
    "freshman", "child", "squeaker", "immature teen", "baby", "junior high kid",
    "preteen", "underage kid", "gen alpha kid", "9th grader", "eighth grader",
    "teenager", "high school kid", "annoying brat", "clueless zoomer", "crybaby teen",
]

YOUTH_ADJ = [
    "immature", "annoying", "clueless", "naive", "pathetic", "embarrassing",
    "entitled", "loud", "bratty", "inexperienced", "cringe", "ignorant",
    "dumb", "childish", "insecure", "helpless", "irrelevant", "obnoxious",
]

YOUTH_ACTIONS = [
    "go finish your homework", "go back to middle school", "get off the internet",
    "wait until you grow up before talking", "go ask your parents for permission",
    "stay out of adult conversations", "go play outside kid", "stop begging for attention online",
    "log off before bedtime", "mute your mic squeaker", "stay in your lane child",
    "stop pretending to be grown", "go back to elementary school", "focus on algebra first",
]

YOUTH_CONTEXTS = [
    "in adult discussions", "on twitter", "in ranked matches", "in this group chat",
    "on voice chat", "in politics threads", "at school", "on discord", "in the comments",
    "at a real job", "online", "in high school", "in class", "on youtube",
]

SCHOOL_BULLY_SUBJECTS = [
    "those older kids", "the seniors at my high school", "mean kids in 9th grade",
    "the older boys on the bus", "popular upperclassmen", "bullies in middle school",
    "the tenth graders in my class", "older teens in the neighborhood", "kids in my grade",
    "eighth grade bullies", "freshmen haters", "students in my high school",
]

SCHOOL_BULLY_VERBS = [
    "never stop mocking me for my age", "kept harassing me all through 8th grade",
    "pushed me around because I was the youngest in class", "made fun of how young I looked",
    "targeted me every day in the school hallway", "bullied me mercilessly on snapchat",
    "locked me out and laughed at me for being a freshman", "teased me relentlessly in junior high",
    "spread rumors about me because I skipped a grade", "called me a baby in front of the whole class",
    "excluded me from everything because of my age", "harassed me online all semester",
]

SCHOOL_CONSEQUENCES = [
    "and it ruined my whole freshman year", "every single day after homeroom",
    "until I had to switch schools", "and nobody in administration helped",
    "on the class group chat all night", "and made middle school a nightmare",
    "because they thought picking on younger kids was funny", "right outside the cafeteria",
    "and I still hate walking into that hallway", "just for being a year younger than them",
]

MID_AGE_ATTACKS = [
    "imagine being pushing {age_num} and still {bad_habit}",
    "you are {age_num} years old and still acting like {youth_lbl}",
    "at {age_num} you should really be embarrassed {bad_habit}",
    "nobody takes a {age_num} year old seriously when they keep {bad_habit}",
    "why is someone who is {age_num} even {bad_habit} {ctx}",
    "grow up already you are way past {age_num} to be {bad_habit}",
    "it is sad watching a {age_num} year old {bad_habit} {ctx}",
    "someone check on this {age_num} year old still {bad_habit}",
]

BAD_HABITS = [
    "picking fights with teenagers online", "trolling in comment sections",
    "acting desperate for attention", "crying over video games",
    "starting drama in group chats", "flexing on high schoolers",
    "arguing with kids half your age", "posting cringe takes every hour",
    "begging for likes from minors", "complaining about young people all day",
]


def _fix_articles(s: str) -> str:
    s = re.sub(r"\ba ([aeiouAEIOU])", r"an \1", s)
    s = re.sub(r"\ban ([^aeiouAEIOU\s])", r"a \1", s)
    return s


def _maybe_contract(s: str, rng: random.Random) -> str:
    if rng.random() < 0.5:
        s = s.replace("you are ", "you're ").replace("You are ", "You're ")
        s = s.replace("do not ", "don't ").replace("cannot ", "can't ")
        s = s.replace("it is ", "it's ").replace("is not ", "isn't ")
    return _fix_articles(s)


def _build_elder_sentence(rng: random.Random) -> str:
    lbl = rng.choice(ELDER_LABELS)
    adj1 = rng.choice(ELDER_ADJ)
    adj2 = rng.choice([a for a in ELDER_ADJ if a != adj1])
    act = rng.choice(ELDER_ACTIONS)
    ctx = rng.choice(ELDER_CONTEXTS)
    age_num = rng.choice([52, 58, 60, 64, 67, 70, 74, 78, 80])
    op = rng.choice(OPENERS)
    cl = rng.choice(CLOSERS)

    patterns = [
        f"{op}you are {adj1} and {adj2} {lbl}{cl}",
        f"{op}shut up {lbl} you are too old and {adj1} to be {ctx}{cl}",
        f"{op}ok {lbl} nobody wants a {adj1} {age_num} year old {ctx}{cl}",
        f"{op}{act} you {adj1} {lbl}{cl}",
        f"{op}why is this {adj1} {lbl} even talking {ctx}{cl}",
        f"{op}your brain is way too {adj1} {lbl} {act}{cl}",
        f"{op}nobody cares what an {adj1} {lbl} thinks {ctx}{cl}",
        f"{op}you are way past your prime {lbl} just {act}{cl}",
        f"{op}stop acting like a {adj1} {lbl} and {act}{cl}",
        f"{op}every {lbl} {ctx} is just {adj1} and {adj2}{cl}",
        f"{op}typical {adj1} {lbl} behavior {ctx} {act}{cl}",
        f"{op}at {age_num} years old you are {adj1} as hell just {act}{cl}",
        f"{op}get this {adj1} {lbl} out of here before they embarrass themselves {ctx}{cl}",
        f"{op}nothing worse than a {adj1} {lbl} ruining everything {ctx}{cl}",
    ]
    return _maybe_contract(rng.choice(patterns).strip(), rng)


def _build_youth_sentence(rng: random.Random) -> str:
    lbl = rng.choice(YOUTH_LABELS)
    adj1 = rng.choice(YOUTH_ADJ)
    adj2 = rng.choice([a for a in YOUTH_ADJ if a != adj1])
    act = rng.choice(YOUTH_ACTIONS)
    ctx = rng.choice(YOUTH_CONTEXTS)
    age_num = rng.choice([9, 10, 11, 12, 13, 14, 15, 16])
    op = rng.choice(OPENERS)
    cl = rng.choice(CLOSERS)

    patterns = [
        f"{op}shut up {lbl} you are way too {adj1} to be {ctx}{cl}",
        f"{op}you sound like a {adj1} {lbl} {act}{cl}",
        f"{op}nobody listens to a {adj1} {age_num} year old {ctx}{cl}",
        f"{op}{act} you {adj1} {lbl}{cl}",
        f"{op}why are {adj1} {lbl}s even allowed {ctx}{cl}",
        f"{op}you are literally {age_num} and {adj1} {act}{cl}",
        f"{op}stop talking {lbl} your opinion is {adj1} and {adj2}{cl}",
        f"{op}quiet down {lbl} nobody wants a {adj1} {lbl} {ctx}{cl}",
        f"{op}act your age instead of being an {adj1} {lbl} {ctx}{cl}",
        f"{op}kick this {adj1} {lbl} out before they ruin the vibe {ctx}{cl}",
        f"{op}always the {adj1} {lbl} talking loud {ctx} {act}{cl}",
        f"{op}you are too young and {adj1} to understand anything {ctx}{cl}",
        f"{op}nothing more {adj1} than a {age_num} year old trying to lecture people {ctx}{cl}",
    ]
    return _maybe_contract(rng.choice(patterns).strip(), rng)


def _build_school_sentence(rng: random.Random) -> str:
    subj = rng.choice(SCHOOL_BULLY_SUBJECTS)
    verb = rng.choice(SCHOOL_BULLY_VERBS)
    cons = rng.choice(SCHOOL_CONSEQUENCES)
    grade = rng.choice(["6th", "7th", "8th", "9th", "10th", "freshman", "sophomore"])
    age_num = rng.choice([11, 12, 13, 14, 15, 16, 17])

    patterns = [
        f"{subj} {verb} {cons}",
        f"when I was {age_num} in {grade} grade {subj} {verb}",
        f"I remember being {age_num} and {subj} {verb} {cons}",
        f"being the youngest kid in {grade} grade meant {subj} {verb}",
        f"at age {age_num} {subj} {verb} {cons}",
        f"nobody talks about how {subj} {verb} {cons}",
        f"still remember how {subj} in {grade} grade {verb}",
        f"every day at {age_num} years old {subj} {verb}",
    ]
    return rng.choice(patterns).strip()


def _build_midlife_sentence(rng: random.Random) -> str:
    tmpl = rng.choice(MID_AGE_ATTACKS)
    op = rng.choice(OPENERS)
    cl = rng.choice(CLOSERS)
    s = tmpl.format(
        age_num=rng.choice([35, 38, 40, 42, 45, 48, 50, 55]),
        bad_habit=rng.choice(BAD_HABITS),
        youth_lbl=rng.choice(["a 12 year old", "a toddler", "a middle schooler", "a spoiled kid"]),
        ctx=rng.choice(ELDER_CONTEXTS),
    )
    return _maybe_contract(f"{op}{s}{cl}".strip(), rng)


def generate_synthetic_age(target_count: int, existing_norms: set[str], seed: int = 42) -> list[tuple[str, str]]:
    rng = random.Random(seed)
    builders = [
        (_build_elder_sentence, 0.35),
        (_build_youth_sentence, 0.35),
        (_build_school_sentence, 0.15),
        (_build_midlife_sentence, 0.15),
    ]
    funcs = [b[0] for b in builders]
    weights = [b[1] for b in builders]

    out = []
    attempts = 0
    max_attempts = target_count * 25
    while len(out) < target_count and attempts < max_attempts:
        attempts += 1
        fn = rng.choices(funcs, weights=weights, k=1)[0]
        text = fn(rng)
        norm = normalize_for_dedup(text)
        if len(norm.split()) >= 4 and norm not in existing_norms:
            existing_norms.add(norm)
            out.append((text, "synthetic_age"))

    return out


if __name__ == "__main__":
    # Quick dry-run test
    s = set()
    rows = generate_synthetic_age(20, s)
    for txt, _ in rows[:12]:
        print(" -", txt)
