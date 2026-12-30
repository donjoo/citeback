from django.core.management.base import BaseCommand
from kb.search import vector_search

class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument("question")

    def handle(self, *args, **options):
        for c in vector_search(options["question"]):
            self.stdout.write(f"{c.distance:.3f}  {c.document.path}  {c.heading or '(intro)'}")