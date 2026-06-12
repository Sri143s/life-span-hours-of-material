from django.db import models

class Info(models.Model):
    user = models.CharField(max_length=100, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)
    mobile = models.CharField(max_length=15)
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.user