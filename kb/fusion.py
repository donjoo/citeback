def reciprocal_rank_fusion(result_lists, k=60):
    scores = {}  # chunk id -> points
    chunks = {}  # chunk id -> chunk
    for results in result_lists:
        for position, chunk in enumerate(results, start=1):
            scores[chunk.id] = scores.get(chunk.id, 0) + 1 / (k + position)
            chunks[chunk.id] = chunk
    best_ids = sorted(scores, key=scores.get, reverse=True)
    return [chunks[chunk_id] for chunk_id in best_ids]
