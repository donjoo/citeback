import hashlib
import re

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from chunker import DOCS, clean, split_by_heading
from kb.models import Chunk, Document


def get_title(raw, fallback):
    match = re.search(r"^title:\s*(.+)$", raw, re.MULTILINE)
    return match.group(1).strip().strip("\"'") if match else fallback


class Command(BaseCommand):
    help = "Load the Plausible help pages into Postgres"

    def handle(self, *args, **options):
        files = sorted(DOCS.rglob("*.md"))
        if not files:  # safety: never delete everything because a folder is missing
            raise CommandError(f"No .md files found in {DOCS}")

        added = updated = skipped = 0
        seen = set()

        for path in files:
            name = path.relative_to(DOCS).as_posix()
            raw = path.read_text(encoding="utf-8")
            new_hash = hashlib.sha256(raw.encode()).hexdigest()
            title = get_title(raw, fallback=name)
            chunks = split_by_heading(clean(raw))
            seen.add(name)
            doc = Document.objects.filter(path=name).first()  # None if new

            # 1. Nothing changed since last time: go to the next file
            if doc and doc.content_hash == new_hash:
                skipped += 1
                continue

            # 2. New or changed page: save everything, or nothing if an error happens
            with transaction.atomic():
                if doc is None:
                    doc = Document.objects.create(
                        path=name, title=title, content_hash=new_hash
                    )
                    added += 1
                else:
                    doc.title = title
                    doc.content_hash = new_hash
                    doc.save()
                    doc.chunks.all().delete()  # old chunks are out of date
                    updated += 1

                Chunk.objects.bulk_create(
                    [
                        Chunk(
                            document=doc,
                            position=i,
                            heading=chunk["heading"],
                            text=chunk["text"],
                        )
                        for i, chunk in enumerate(chunks)
                    ]
                )

        # 3. Pages that are in the database but no longer in the folder
        gone = Document.objects.exclude(path__in=seen)
        deleted = gone.count()
        gone.delete()  # CASCADE also deletes their chunks

        self.stdout.write(
            f"added={added} updated={updated} skipped={skipped} deleted={deleted}"
        )
        self.stdout.write(
            f"documents={Document.objects.count()} chunks={Chunk.objects.count()}"
        )