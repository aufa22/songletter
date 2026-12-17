"""Small illustrative emotion-to-music mapping; replace with a licensed music catalogue/API."""
MUSIC = {
    "joy": [
        {"title": "Walking on Sunshine", "artist": "Katrina and the Waves", "mood": "upbeat"},
        {"title": "Good as Hell", "artist": "Lizzo", "mood": "confidence"}
    ],
    "sadness": [
        {"title": "Fix You", "artist": "Coldplay", "mood": "comfort"},
        {"title": "The Night We Met", "artist": "Lord Huron", "mood": "reflective"}
    ],
    "anger": [
        {"title": "Breathe", "artist": "The Prodigy", "mood": "intense"},
        {"title": "Stronger", "artist": "Kanye West", "mood": "energizing"}
    ],
    "fear": [
        {"title": "Weightless", "artist": "Marconi Union", "mood": "calm"},
        {"title": "Bloom", "artist": "The Paper Kites", "mood": "gentle"}
    ],
    "love": [
        {"title": "Best Part", "artist": "Daniel Caesar feat. H.E.R.", "mood": "warm"},
        {"title": "Lover", "artist": "Taylor Swift", "mood": "romantic"}
    ],
    "gratitude": [
        {"title": "Lovely Day", "artist": "Bill Withers", "mood": "positive"},
        {"title": "Three Little Birds", "artist": "Bob Marley & The Wailers", "mood": "reassuring"}
    ],
    "neutral": [
        {"title": "Sunset Lover", "artist": "Petit Biscuit", "mood": "chill"},
        {"title": "Tadow", "artist": "Masego & FKJ", "mood": "laid-back"}
    ]
}

FALLBACK = [
    {"title": "Sunset Lover", "artist": "Petit Biscuit", "mood": "chill"},
    {"title": "Lovely Day", "artist": "Bill Withers", "mood": "positive"}
]

def recommend(emotions, limit=5):
    results, seen = [], set()
    for emotion in emotions:
        for song in MUSIC.get(emotion, []):
            key = (song["title"], song["artist"])
            if key not in seen:
                results.append({**song, "matched_emotion": emotion})
                seen.add(key)
    if not results:
        results = [{**s, "matched_emotion": "general"} for s in FALLBACK]
    return results[:limit]
