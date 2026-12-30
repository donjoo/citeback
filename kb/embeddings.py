from functools import lru_cache
from fastembed import TextEmbedding

MODEL_NAME = "BAAI/bge-small-en-v1.5"
QUESTION_PREFIX = "Represent this sentence for searching relevant passages: "

@lru_cache
def get_model():
    return TextEmbedding(MODEL_NAME)  # slow to load, so keep one copy

def embed_texts(texts):
    return list(get_model().embed(texts))

def embed_question(question):
    return embed_texts([QUESTION_PREFIX + question])[0]