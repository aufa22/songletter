from tensorflow.keras import Model, ops
from tensorflow.keras.layers import Input, Embedding, Bidirectional, LSTM, GRU, Dense, Dropout, Softmax, Flatten

def build_model(model_type: str, vocab_size: int, num_labels: int, max_len: int = 50,
                embedding_dim: int = 128):
    inputs = Input(shape=(max_len,), name="token_ids")
    x = Embedding(vocab_size, embedding_dim, mask_zero=False)(inputs)
    valid_tokens = ops.not_equal(inputs, 0)

    kind = model_type.lower()
    if kind == "bilstm":
        x = Bidirectional(LSTM(32, return_sequences=True))(x, mask=valid_tokens)
    elif kind == "gru":
        x = GRU(64, return_sequences=True)(x, mask=valid_tokens)
    else:
        raise ValueError("model_type must be 'bilstm' or 'gru'")

    # Four independent additive attention heads pool the sequence across valid words.
    features = Dense(32, activation="tanh", name="attention_features")(x)
    logits = Dense(4, use_bias=False, name="attention_logits")(features)
    masked = ops.where(ops.expand_dims(valid_tokens, -1), logits, -1e9)
    attention = Softmax(axis=1, name="attention_weights")(masked)
    contexts = ops.matmul(ops.transpose(attention, (0, 2, 1)), x)
    x = Flatten()(contexts)
    x = Dropout(0.35)(x)
    x = Dense(64, activation="relu")(x)
    x = Dropout(0.25)(x)
    outputs = Dense(num_labels, activation="sigmoid", name="emotion_probabilities")(x)

    model = Model(inputs, outputs)
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=[])
    return model
