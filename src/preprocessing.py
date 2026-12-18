import re
import numpy as np
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences

def clean_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text

def prepare_texts(texts, max_words=30000, max_len=50, tokenizer=None):
    cleaned = [clean_text(t) for t in texts]
    if tokenizer is None:
        tokenizer = Tokenizer(num_words=max_words, oov_token="<OOV>")
        tokenizer.fit_on_texts(cleaned)
    sequences = tokenizer.texts_to_sequences(cleaned)
    sequences = [seq or [tokenizer.word_index["<OOV>"]] for seq in sequences]
    padded = pad_sequences(sequences, maxlen=max_len, padding="post", truncating="post")
    return padded.astype("int32"), tokenizer
