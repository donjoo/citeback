from django.core.management.base import BaseCommand
from kb.embeddings import embed_texts
from kb.models import Chunk

BATCH_SIZE = 64

class Command(BaseCommand):
    def handle(self, *args, **options):
        chunks = list(Chunk.objects.filter(embedding__isnull=True).select_related("document"))
        for start in range(0, len(chunks), BATCH_SIZE):
            batch = chunks[start : start + BATCH_SIZE]
            texts = [f"{c.document.title}\n{c.text}" for c in batch]
            for chunk, vector in zip(batch, embed_texts(texts)):
                chunk.embedding = vector
            Chunk.objects.bulk_update(batch, ["embedding"])
            self.stdout.write(f"{start + len(batch)} / {len(chunks)}")



            