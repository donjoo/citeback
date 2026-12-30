from types import SimpleNamespace as Chunk
from kb.fusion import reciprocal_rank_fusion

ip = Chunk(id=1, name="IP address")
country = Chunk(id=2, name="Country")
own_visits = Chunk(id=3, name="Your own visits")
time_spent = Chunk(id=4, name="Time spent")

result = reciprocal_rank_fusion([[ip, country, own_visits], [time_spent, own_visits]])
print([c.name for c in result])
assert result[0] is own_visits, "the chunk found by both searches should win"
assert len(result) == 4, "each chunk should appear only once"
print("PASSED")