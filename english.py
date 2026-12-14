"""Native English synthetic absurdity corpus primitives.

All sentence frames and vocabulary here were authored directly in English.
Tokens are readable text fragments. Joining a returned list reconstructs a
sentence, with ``<主题>`` reserved for runtime topic substitution.
"""

styles = {
    "学术": (
        ["According to the anonymous reviewer", "According to the preliminary report", "In the published appendix", "After the final seminar", "By the department's estimate", "According to the research team", "For reasons still under review", "In a footnote no one requested", "According to the latest survey", "At the edge of the literature"],
        ["the survey", "the footnote", "the sample", "the abstract", "the bibliography", "the hypothesis", "the peer review", "the appendix", "the citation", "the questionnaire", "the margin", "the seminar", "the index", "the conclusion", "the methodology", "the committee", "the draft", "the replication", "the journal", "the table"],
    ),
    "哲学": (
        ["From the standpoint of existence", "If we suspend ordinary certainty", "After a long silence", "Under the old metaphysical rule", "At the limit of free will", "On the question of being", "In the mirror of doubt", "By a very generous definition", "On the last page of nothingness", "For the sake of consciousness"],
        ["the self", "the void", "the observer", "free will", "the absolute", "the memory", "the shadow", "the question", "the answer", "the moment", "the idea", "the horizon", "the witness", "the present", "the argument", "the silence", "the mirror", "the beginning", "the ending", "the possibility"],
    ),
    "经济": (
        ["According to the quarterly forecast", "Before the market opened", "At the current rate of inflation", "In the central bank's teacup", "In the household ledger", "After adjusting for optimism", "At the exchange", "During the latest recovery", "By the close of trading", "On the supply side of breakfast"],
        ["the cash flow", "the household budget", "the interest rate", "the futures market", "the purchasing power", "the price index", "the quarterly loss", "the labor market", "the dividend", "the transaction", "the currency", "the inventory", "the market share", "the tax return", "the forecast", "the recession", "the bond yield", "the savings account", "the trade balance", "the profit margin"],
    ),
    "科学": (
        ["According to the laboratory notebook", "Under standard atmospheric pressure", "After three careful measurements", "Through the microscope", "According to the instrument log", "Among results not covered by the manual", "In the control group", "Near the absolute zero of patience", "Through the telescope", "At the edge of the data"],
        ["the magnetic field", "the electron", "the background noise", "the temperature", "the orbit", "the light source", "the particle", "the laboratory", "the signal", "the sample", "the current", "the measurement", "the spectrum", "the detector", "the pressure", "the frequency", "the molecule", "the variable", "the experiment", "the result"],
    ),
    "纯荒诞": (
        ["According to a very senior sock", "At eight o'clock on a ninth day", "Under the umbrella's last will", "After the refrigerator adjourned", "While the horizon was distracted", "According to the hallway rumor", "By unanimous vote of the shadows", "In a letter from next Thursday", "After the moon clocked out", "According to the staircase's legal counsel"],
        ["the shoe committee", "the pocket-sized sunrise", "the retired thunderstorm", "the chair's second cousin", "the invisible parade", "the diplomatic potato", "the paper moon", "the unemployed echo", "the borrowed Tuesday", "the velvet emergency", "the sleepy compass", "the suspicious teapot", "the backwards bakery", "the honorary puddle", "the wandering doorknob", "the unpaid moon intern", "the seasonal staircase", "the confused lighthouse", "the reversible cloud", "the ceremonial spoon"],
    ),
}

# These are deliberately nonsensical objects, but each is a well-formed noun
# phrase which can follow ordinary English transitive verbs.
odd = [
    "a teaspoon of Tuesday", "the moon's unpaid intern", "the weather's retirement plan",
    "a suitcase full of longitude", "the committee's emergency cloud", "a quiet handful of thunder",
    "the ocean's spare receipt", "an officially licensed shadow", "a ceremonial bowl of distance",
    "the staircase's private opinion", "a pension for lost afternoons", "the alphabet's wet umbrella",
    "a retired piece of gravity", "the attic's junior ambassador", "a very small appointment with winter",
    "the moon's second lunch", "a confidential box of echoes", "the hallway's export license",
    "a three-year-old forecast of cheese", "the weather's unpaid invoice",
]

# Predicate pairs are explicitly incompatible and are used in a single
# sentence that asserts both claims about the same topic.
pairs = [
    ("always available", "never available"),
    ("completely empty", "completely full"),
    ("perfectly still", "moving at full speed"),
    ("already finished", "not yet begun"),
    ("present in every room", "absent from every room"),
    ("divisible into equal halves", "impossible to divide"),
    ("certainly correct", "certainly incorrect"),
    ("exactly one", "more than one"),
    ("weighing nothing at all", "weighing three tons"),
    ("completely silent", "making a loud announcement"),
    ("open to the public", "closed to every visitor"),
    ("unchanged for a century", "different every second"),
]

# Three disjoint topic pools are used for train, validation, and test splits.
topics = [
    ["the night train", "a paper lighthouse", "the borrowed umbrella", "a nervous teapot", "the silent bakery", "a pocket-sized planet", "the attic clock", "an underwater library", "the red bicycle", "a cloud-shaped suitcase", "the midnight orchard", "a glass mountain", "the sleepy elevator", "a wandering mailbox", "the winter garden", "a brass telescope", "the blue staircase", "a forgotten violin", "the Sunday ferry", "a velvet submarine", "the rooftop cinema", "a lemon-colored comet", "the village pond", "a wooden satellite", "the raincoat museum", "a hollow piano", "the northern bus stop", "a painted tunnel", "the floating greenhouse", "an ancient sandwich"],
    ["the brass penguin", "a library beneath the lake", "the mayor's dream", "a clock made of bread", "the patient volcano", "an invisible post office", "the cloud's passport", "a violin on the moon", "the sleepy lighthouse", "a suitcase of snow", "the garden's accountant", "a train without a timetable", "the borrowed telescope", "a staircase to nowhere", "the midnight aquarium", "an extremely polite comet", "the village's spare ocean", "a paper crown", "the whispering bakery", "a pocketful of fog", "the museum of unfinished weather", "a bicycle for ghosts", "the blue teacup", "the underground orchard", "a retired thunderstorm", "the silent ferris wheel", "a window facing Thursday", "the winter's last envelope", "a cloud in a bottle", "the ocean's waiting room"],
    ["a quantum milkshake", "the underwater post office", "a revolving carousel", "the glass parliament", "a migratory armchair", "the moonlit laundromat", "a philosophical traffic light", "the invisible farmers' market", "a lighthouse for moths", "the ocean's lost calendar", "a museum of future dust", "the silent space elevator", "a library for migrating clouds", "the midnight weather station", "a pocket-sized courtroom", "the retired planetarium", "a symphony of spoons", "the glacier's travel agency", "a submarine made of paper", "the cloud's tax office", "a garden on the railway", "the mayor of the moon", "an airport for shadows", "the winter's telephone", "a bicycle beneath the sea", "the hallway's observatory", "a railway for migrating chairs", "the lighthouse's rehearsal", "a market for borrowed time", "the last blue umbrella"],
]

_verbs = {
    "学术": ["revise", "cite", "postpone", "audit", "rename", "summarize", "misplace", "measure", "interview", "archive", "reconsider", "negotiate", "classify", "footnote", "overlook", "recruit", "translate", "schedule", "underline", "reimburse"],
    "哲学": ["question", "inherit", "misplace", "rename", "interview", "postpone", "measure", "reconsider", "borrow", "summarize", "negotiate", "forgive", "catalogue", "overlook", "recruit", "rehearse", "archive", "rediscover", "misunderstand", "reschedule"],
    "经济": ["reimburse", "purchase", "postpone", "audit", "inherit", "undervalue", "export", "tax", "insure", "auction", "budget", "overlook", "finance", "negotiate", "devalue", "warehouse", "recruit", "subsidize", "invoice", "borrow"],
    "科学": ["measure", "classify", "interview", "archive", "calibrate", "misplace", "recalculate", "photograph", "reconsider", "isolate", "rename", "observe", "recruit", "postpone", "catalogue", "reimburse", "dissolve", "translate", "question", "simulate"],
    "纯荒诞": ["interview", "auction", "reimburse", "adopt", "warehouse", "recruit", "negotiate", "misplace", "insure", "translate", "rename", "inherit", "rehearse", "postpone", "photograph", "catalogue", "subsidize", "borrow", "schedule", "overlook"],
}


def sample(r, style, a, c):
    """Return readable fragments for one grammatical native-English sentence.

    ``a`` and ``c`` are binary controls. Topic substitution happens later, so
    every returned sequence contains exactly one standalone ``<主题>`` token.
    """
    if style not in styles:
        raise ValueError(f"unknown style: {style}")
    if a not in (0, 1) or c not in (0, 1):
        raise ValueError("absurdity and contradiction controls must be 0 or 1")

    intro = r.choice(styles[style][0])
    token = "<主题>"
    out = [intro, ", "]

    if c:
        left, right = r.choice(pairs)
        if a:
            anchor = r.choice(odd)
        else:
            anchor = r.choice(styles[style][1])
        # Reusing the same standard makes the two claims visibly conflict.
        # Vocabulary, frame, lead-in, and predicate choices provide enough
        # combinations for broad, reproducible corpora in every style.
        register = r.choice([
            ("in the ledger of ", ", while at the same moment it is ", " in that same ledger"),
            ("according to ", ", yet the same record says it is ", ""),
            ("under the authority of ", ", although the same authority describes it as ", ""),
            ("within the records of ", ", while the same records list it as ", ""),
            ("on the official calendar of ", ", even though that calendar marks it as ", ""),
            ("in the register maintained by ", ", while that register also describes it as ", ""),
        ])
        before, between, after = register
        if anchor.startswith(("a ", "an ", "the ")):
            anchor_text = anchor
        else:
            anchor_text = "the " + anchor
        if a:
            out.extend([token, " is ", left, " ", before, anchor_text,
                        between, right, after, "."])
        else:
            out.extend([token, " is ", left, " ", before, anchor_text,
                        between, right, after, "."])
        return [piece for piece in out if piece]

    term = r.choice(odd if a else styles[style][1])
    obj = term if a else term.removeprefix("the ")
    article_obj = "the " + obj if not obj.startswith(("a ", "an ", "the ")) else obj
    verb = r.choice(_verbs[style])
    context = r.choice(styles[style][1]).removeprefix("the ")

    # Each frame is built around modals or fixed singular subjects to keep
    # agreement reliable for arbitrary user-supplied noun phrases.
    frames = [
        [token, " can ", verb, " ", article_obj],
        ["the records indicate that ", token, " may ", verb, " ", article_obj],
        ["no one has explained why ", token, " should ", verb, " ", article_obj],
        ["the committee gave ", token, " permission to ", verb, " ", article_obj],
        ["one can understand why ", token, " might ", verb, " ", article_obj],
        ["the only evidence for ", token, " is ", article_obj],
        ["a useful question is whether ", token, " can ", verb, " ", article_obj],
        ["the report connects ", token, " with ", article_obj],
        ["if ", token, " can ", verb, " ", article_obj, ", then ", "the ", context, " may change"],
        ["for reasons no one recorded, ", token, " continues to ", verb, " ", article_obj],
        ["the archive lists ", token, " as a possible cause of ", article_obj],
        ["at the end of the meeting, ", token, " became responsible for ", article_obj],
    ]
    return out + r.choice(frames) + ["."]


