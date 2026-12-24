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


def theme_rules(mood):
    if mood == DEFAULT:
        return ""
    bg, panel, field, accent, shadow = PALETTES[mood]
    return f"""
    .stApp:has(.letters[data-mood="{mood}"]) {{
        --night:{bg}; --panel:{panel}; --field:{field}; --ice:{accent};
        --shadow:{shadow}; --scene:url({mood}.webp); --sleeper:url(cat-{mood}.webp);
    }}
    """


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
    return f"""
        <div class="night" aria-hidden="true">
            <div class="landscape"></div>
            <div class="morning">
                <div class="sunlight"></div><div class="fog"></div>
                <div class="gulls"><i></i><i></i><i></i></div>
                <div class="lake">{glints}</div><div class="rowboat"></div>
                <div class="daisies"><i></i><i></i><i></i><i></i></div>
            </div>
            <div class="window"></div>
            <div class="garden"><b></b><b></b><b></b><b></b></div>
            <div class="breeze">{particles}</div>
            <div class="steam"><i></i><i></i><i></i></div>
            <div class="cat"></div>
        </div>"""
