from pgvector.django import CosineDistance
from kb.embeddings import embed_question
from kb.models import Chunk

def vector_search(question, k=5):
    question_vector = embed_question(question)
    return list(
        Chunk.objects.filter(embedding__isnull=False)
        .select_related("document")
        .annotate(distance=CosineDistance("embedding", question_vector))
        .order_by("distance")[:k]
    )
