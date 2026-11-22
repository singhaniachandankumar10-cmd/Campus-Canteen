from django.db import models


class Restaurant(models.Model):
    name = models.CharField(max_length=150)
    slug = models.SlugField(unique=True)
    address = models.TextField()
    phone_number = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name