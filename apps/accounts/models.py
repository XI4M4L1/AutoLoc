from django.db import models

class Message(models.Model):
    email = models.EmailField()
    contenu = models.TextField()
    date_envoi = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message de {self.email}"
