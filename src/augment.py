"""Deterministic synthetic English diary entries. Only the training split is extended."""
from collections import Counter
import random
import re
from itertools import product


# A sentence can express a feeling without literally naming the class.
CLAUSES = {
    "love": (
        "I still love him", "I love her deeply", "I'm in love with my partner",
        "I loved him with all my heart", "I adore my wife", "I fell for him",
        "I love my boyfriend", "I still care about her", "I'm crazy about him",
        "I love my husband dearly", "I'm still in love", "I have feelings for her",
        "I can't stop loving him", "I love this person", "I love him so much",
        "I loved her more than anything",
    ),
    "sadness": (
        "he betrayed me", "she cheated on me", "I got cheated on", "he broke my heart",
        "I was betrayed", "it hurts so much", "I feel heartbroken", "she left me",
        "I cried all night", "I'm devastated", "my heart is broken",
        "I feel so lonely", "I'm sad about the breakup", "I was left in tears",
        "I found out about the affair and cried", "the betrayal hurts", "I miss home",
        "I'm grieving", "I feel empty", "I feel miserable",
    ),
    "joy": (
        "I feel happy", "I'm so excited", "I can't stop smiling", "I got good news",
        "I am thrilled", "I feel so grateful", "I'm having a wonderful day",
        "I passed my exam and smiled", "I'm delighted", "I'm so glad",
    ),
    "anger": (
        "I'm furious", "I am really annoyed", "I'm mad at the lies", "I'm so angry",
        "I lost my temper", "I feel outraged", "I'm frustrated", "I'm irritated",
    ),
    "fear": (
        "I'm afraid of losing everything", "I'm scared", "I am anxious about tomorrow",
        "I'm nervous", "I'm terrified", "I feel panicky", "I worry about the future",
    ),
    "disgust": (
        "the smell makes me sick", "I'm disgusted", "it is gross", "I feel repulsed",
        "I'm sickened by what I saw", "it makes me want to throw up",
    ),
    "surprise": (
        "I didn't see it coming", "I was so surprised", "I'm shocked",
        "I wasn't expecting this", "I'm stunned", "I can hardly believe it",
    ),
}
FLIRT = (
    "I'm blushing", "I blushed", "I blush", "I was blushing", "I have butterflies",
    "I'm so flustered", "I'm blushing so much", "I turned red", "I'm all shy",
    "I was so blushing", "I can't stop blushing", "I feel butterflies in my stomach",
)
TRIGGERS = (
    "my crush called me beautiful", "she flirted with me", "he gave me flowers",
    "he called me cute", "we held hands", "my date complimented me",
    "she blew me a kiss", "he smiled at me", "my crush texted me",
    "she asked me out", "we kissed", "he said I was pretty",
)
CONTROLS = {
    "love": ["I love him and he never cheated on me", "I love her and she never betrayed me",
             "I adore my partner and I trust them", "I love my family"],
    "neutral": ["I am not blushing", "he did not cheat on me", "we have a date today",
                "I bought flowers", "she never betrayed me", "I'm not in love"],
    "sadness": ["I blushed in embarrassment after falling down", "I am no longer in love and it hurts",
                "I was embarrassed in front of everyone", "I'm sad he didn't love me"],
    "fear": ["I'm afraid he might cheat", "I am scared of getting hurt", "I'm nervous about a date"],
    "anger": ["I hate being flirted with", "I am angry he cheated on me"],
    "joy": ["I'm not sad anymore and I'm smiling", "I'm happy for my friend"],
}


def normalized(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def original_examples(dataset):
    rng = random.Random(42)
    reserved = {normalized(row["text"]) for rows in dataset.values() for row in rows}
    entries = {}

    def add(text, *labels):
        key = normalized(text)
        if key not in reserved:
            entries.setdefault(key, (text, list(labels)))

    for label, sentences in CLAUSES.items():
        for sentence in sentences:
            add(sentence, label)
            add("Today " + sentence, label)
    for label, sentences in CONTROLS.items():
        for sentence in sentences:
            for prefix in ["", "Actually ", "For the record ", "Honestly "]:
                add(prefix + sentence, label)
    for reaction, event in product(FLIRT, TRIGGERS):
        add(event + " and " + reaction, "love")
        add(reaction + " because " + event + " and I'm happy", "love", "joy")
    for reaction in FLIRT[:4] + FLIRT[6:7] + FLIRT[9:11]:
        for suffix in ["", " today", " so hard right now", " right now", " at him"]:
            add(reaction + suffix, "love")

    pairs = [("love", "sadness"), ("love", "joy"), ("love", "anger"),
             ("love", "fear"), ("joy", "sadness"), ("joy", "fear"),
             ("joy", "surprise"), ("anger", "sadness"), ("anger", "disgust"),
             ("fear", "sadness"), ("anger", "fear"), ("anger", "surprise")]
    for first, second in pairs:
        options = list(product(CLAUSES[first], CLAUSES[second]))
        rng.shuffle(options)
        for left, right in options[:220 if first == "love" and second == "sadness" else 85]:
            if ("him" in left or "husband" in left or "boyfriend" in left) and right.startswith("she "):
                continue
            if ("her" in left or "wife" in left) and right.startswith("he "):
                continue
            if rng.random() < 0.35:
                left, right = right, left
            joiner = rng.choice([", but ", " and ", ". ", ", yet "])
            add(left + joiner + right, first, second)
    return list(entries.values())


def pairs():
    subjects = ["the results are", "my grades are", "the scores were", "my marks are",
                "those results were", "my scores are", "the final results are",
                "the results of the test were", "my grades this term are", "the results seem"]
    for subject, adjective, ending in product(
        subjects, ["satisfying", "good enough", "great", "what I hoped for", "satisfactory"],
        ["", " this time", " for me", " this semester"]
    ):
        yield f"{subject} {adjective}{ending}", ["joy"]
        yield f"{subject} not {adjective}{ending}", ["sadness"]
    for topic, feeling, start in product(
        ["my results", "my performance", "the score", "my progress", "this outcome",
         "how it went", "the final grade", "the news", "my work", "the interview"],
        ["happy", "pleased", "satisfied", "disappointed", "sad"],
        ["I am", "I was", "I'm", "I feel"]
    ):
        positive = feeling in ["happy", "pleased", "satisfied"]
        yield f"{start} {feeling} with {topic}", ["joy" if positive else "sadness"]
        yield f"{start} not {feeling} with {topic}", ["sadness" if positive else "neutral"]
    for person, action, start, join in product(
        ["him", "her", "my partner", "my spouse", "them", "my boyfriend", "my girlfriend"],
        ["betrayed me", "cheated on me", "broke my heart", "lied to me", "abandoned me"],
        ["I love", "I loved", "I still love"], [", but ", " and ", ", "]
    ):
        pronoun = {"her": "she", "my girlfriend": "she", "him": "he", "my boyfriend": "he"}.get(person, "they")
        prefix = f"{start} {person}{join}{pronoun}"
        yield f"{prefix} {action}", ["love", "sadness"]
        yield f"{prefix} never {action}", ["love"]
    for good, bad in product(
        ["I passed and feel happy", "I am excited to leave", "I'm so proud", "I am delighted",
         "I'm happy for you", "I feel grateful", "I'm thrilled about my new job"],
        ["I am sad to leave", "I miss my family", "I can't stop crying", "I feel lonely",
         "I'm disappointed", "I am heartbroken"]
    ):
        yield f"{good} but {bad}", ["joy", "sadness"]
        yield f"{bad} even though {good}", ["joy", "sadness"]


def generate(dataset):
    """Keep paired opposites together and limit overrepresented synthetic labels."""

    rng = random.Random(42)
    reserved = {normalized(row["text"]) for rows in dataset.values() for row in rows}
    counts = Counter()
    entries = []

    def add(text, tags):
        key = normalized(text)
        if key in reserved or any(counts[tag] >= 740 for tag in tags):
            return
        reserved.add(key)
        entries.append((text, tags))
        counts.update(tags)

    # Keep 100 positive/negative pairs about trust and all evaluative contrasts.
    contrasts = list(pairs())
    trust = [i for i in range(0, len(contrasts), 2) if " never " in contrasts[i+1][0]]
    chosen = set(rng.sample(trust, 100))
    for i in range(0, len(contrasts), 2):
        if i in trust and i not in chosen:
            continue
        for sentence, tags in contrasts[i:i+2]:
            add(sentence, tags)

    originals = original_examples(dataset)
    rng.shuffle(originals)
    for sentence, tags in originals:
        add(sentence, tags)

    # Vary both the presence and absence of feelings in everyday settings.
    contexts = ["during class", "at the station", "this morning", "after the call",
                "at the office", "on the bus", "on my way home", "after dinner",
                "when I read the message", "during the meeting", "after the interview",
                "at lunch", "when I walked in", "while waiting", "last night"]
    feelings = {
        "fear": ["scared", "anxious", "afraid", "terrified", "nervous", "worried"],
        "anger": ["angry", "irritated", "annoyed", "furious", "frustrated"],
        "surprise": ["surprised", "shocked", "astonished", "amazed", "stunned"],
        "disgust": ["disgusted", "repulsed", "sickened", "grossed out", "revolted"],
    }
    for label, words in feelings.items():
        for scene, word in product(contexts, words):
            add(f"I felt {word} {scene}", [label])
            add(f"I was not {word} {scene}", ["neutral"])
    for first, second in [("disgust", "surprise"), ("fear", "disgust"),
                          ("surprise", "fear"), ("surprise", "anger"), ("anger", "disgust")]:
        samples = list(product(feelings[first], feelings[second], contexts))
        for left, right, scene in rng.sample(samples, 110):
            add(f"I was {left} and {right} {scene}", [first, second])
    return entries
