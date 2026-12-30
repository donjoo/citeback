from pgvector.django import CosineDistance
from kb.embeddings import embed_question
from kb.models import Chunk
import re
from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector

def vector_search(question, k=5):
    question_vector = embed_question(question)
    return list(
        Chunk.objects.filter(embedding__isnull=False)
        .select_related("document")
        .annotate(distance=CosineDistance("embedding", question_vector))
        .order_by("distance")[:k]
    )


def keyword_search(question, k=5):
    words = re.findall(r"\w+", question)
    query = SearchQuery(" or ".join(words), config="english", search_type="websearch")
    vector = SearchVector("document__title", weight="A", config="english") + SearchVector(
        "text", weight="B", config="english"
    )
    return list(
        Chunk.objects.select_related("document")
        .annotate(search=vector, rank=SearchRank(vector, query))
        .filter(search=query)
        .order_by("-rank")[:k]
    )