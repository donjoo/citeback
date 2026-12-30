from django.db import models
from pgvector.django import VectorField


class Document(models.Model):
    path = models.CharField(max_length=300, unique=True)
    title = models.CharField(max_length=300)
    content_hash = models.CharField(max_length=64)
    updated_at = models.DateTimeField(auto_now=True)

class Chunk(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="chunks")
    position = models.PositiveIntegerField()
    heading = models.TextField(blank=True)
    text = models.TextField()
    embedding = VectorField(dimensions=384, null=True)


    