from tensorflow.keras import Model
from tensorflow.keras.layers import Input, Embedding, Bidirectional, LSTM, GRU, Dense, Dropout, GlobalMaxPooling1D

def build_model(model_type: str, vocab_size: int, num_labels: int, max_len: int = 50,
                embedding_dim: int = 128):
    inputs = Input(shape=(max_len,), name="token_ids")
    x = Embedding(vocab_size, embedding_dim, mask_zero=True)(inputs)

    kind = model_type.lower()
    if kind == "bilstm":
        x = Bidirectional(LSTM(64, return_sequences=True))(x)
    elif kind == "gru":
        x = GRU(128, return_sequences=True)(x)
    else:
        raise ValueError("model_type must be 'bilstm' or 'gru'")

    x = GlobalMaxPooling1D()(x)
    x = Dropout(0.35)(x)
    x = Dense(64, activation="relu")(x)
    x = Dropout(0.25)(x)
    outputs = Dense(num_labels, activation="sigmoid", name="emotion_probabilities")(x)

    model = Model(inputs, outputs)
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=[])
    return model
