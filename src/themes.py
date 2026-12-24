"""Visual themes only. Predictions and song selection remain independent."""
from statistics import mean

DEFAULT = "sadness"
# Background, panel, form, accent, shadow
PALETTES = {
    "love": ("#300718", "#420b24", "#531831", "#ffaacb", "#932f59"),
    "joy": ("#003331", "#064444", "#07524d", "#ffe478", "#ac7c29"),
    "anger": ("#27060e", "#410914", "#501321", "#ff997c", "#9e372d"),
    "fear": ("#160923", "#271036", "#351847", "#e5b5ff", "#83519c"),
    "neutral": ("#032619", "#083526", "#10402d", "#b9f4bc", "#48855c"),
}


def dominant_mood(results):
    """Average raw scores in full precision, using only active predicted moods."""
    rankings = [dict(ranked) for _, ranked, *_ in results if ranked]
    selected = {label for _, _, labels, *_ in results for label in labels}
    candidates = [label for label in (DEFAULT, *PALETTES)
                  if label in selected and any(label in scores for scores in rankings)]
    return max(candidates, default=DEFAULT, key=lambda label: mean(
        float(scores[label]) for scores in rankings if label in scores
    ))


SCENES = ("morning", DEFAULT, *PALETTES)


def theme_rules(mood):
    """Keep every background mounted so the browser can blend the views."""
    scene = "midnight" if mood == DEFAULT else mood
    cat = {DEFAULT: "sleeper", "morning": "cat-neutral"}.get(mood, f"cat-{mood}")
    colors = ""
    if mood in PALETTES:
        bg, panel, field, accent, shadow = PALETTES[mood]
        colors = (f"--night:{bg}; --panel:{panel}; --field:{field};"
                  f"--ice:{accent}; --shadow:{shadow};")
    return f"""
    .scene-{mood} {{background-image:url({scene}.webp); --sleeper:url({cat}.webp)}}
    .stApp:has(.room-state[data-scene="{mood}"]) {{
        {colors}
        .scene-{mood} {{
            z-index:2; opacity:1; visibility:visible;
            transition:opacity var(--fade) ease-in-out;
        }}
    }}
    """


def room_state(mood):
    if mood not in SCENES:
        raise ValueError("Unknown room")
    return f'<div class="room-state" data-scene="{mood}" aria-hidden="true"></div>'


def scenery():
    # Different initial phases avoid a single synchronised wave.
    particles = "".join(
        f'<i style="--x:{(i * 37) % 96}%;--y:{10 + i * 29 % 71}%;'
        f'--delay:-{i * .83 + .5:.2f}s;--period:{5 + i % 6}s"></i>'
        for i in range(20)
    )
    glints = "".join(
        f'<i style="left:{(j * 37) % 94}%;top:{(j * 17) % 97}%;'
        f'animation-delay:-{j * .47:.2f}s"></i>' for j in range(16)
    )
    morning = f"""
            <div class="morning">
                <div class="sunlight"></div><div class="fog"></div>
                <div class="gulls"><i></i><i></i><i></i></div>
                <div class="lake">{glints}</div><div class="rowboat"></div>
                <div class="daisies"><i></i><i></i><i></i><i></i></div>
            </div>
    """
    layers = []
    for mood in SCENES:
        if mood == "morning":
            effects = morning
        elif mood == DEFAULT:
            effects = '<div class="window"></div>'
        else:
            effects = ('<div class="garden"><b></b><b></b><b></b><b></b></div>'
                       f'<div class="breeze">{particles}</div>')
        layers.append(f'<div class="scene scene-{mood}">{effects}<div class="cat"></div></div>')
    return ('<div class="night" aria-hidden="true">' + "".join(layers)
            + '<div class="steam"><i></i><i></i><i></i></div></div>')
