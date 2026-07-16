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

<<<<<<< HEAD
class Customer(models.Model):
    # Relation 1 à 1 avec l'utilisateur
    user = models.OneToOneField(
        'auth.User',
        on_delete=models.CASCADE,
        related_name="customer_profile"
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True
    )

    address = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )
    image_url = models.URLField(blank=True, help_text="Photo de profil du client (URL externe pour l'instant)")
    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Customer"
        verbose_name_plural = "Customers"

    # @property
    # def image(self):
    #     """
    #     Retourne l'image stockée dans auth_user.image.
    #     """
    #     return self.user.image

    @property
    def full_name(self):
        """
        Retourne 'Prénom Nom' ou le username si le nom est vide.
        """
        return self.user.get_full_name() or self.user.username

    def __str__(self):
        return self.full_name
    
class Booking(models.Model):
    STATUS_CHOICES = [
        ("pending", "En attente"),
        ("confirmed", "Confirmée"),
        ("done", "Terminée"),
        ("cancelled", "Annulée"),
    ]

    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    start_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    price = models.DecimalField(max_digits=8, decimal_places=2, help_text="Prix total de la réservation")
    nb_days = models.PositiveIntegerField(help_text="Nombre de jours de location")

    # class Meta:
    #     ordering = ["-booking_id"]

    def __str__(self):
        return f"Réservation de {self.customer} pour {self.car} du {self.start_date} pour {self.nb_days} jours"
    
=======
class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
>>>>>>> recuperation
