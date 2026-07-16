from django.db import models


class Car(models.Model):
    STATUS_CHOICES = [
        ("available", "Disponible"),
        ("rented", "Louée"),
        ("maintenance", "En maintenance"),
    ]

    name = models.CharField(max_length=100, help_text="Ex: Peugeot 208")
    brand = models.CharField(max_length=50)
    category = models.CharField(max_length=50, blank=True)
    price_per_day = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="available")
    image_url = models.URLField(blank=True, help_text="Photo de la voiture (URL externe pour l'instant)")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.brand} {self.name}"

class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name