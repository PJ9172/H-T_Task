from django.db import models

# Create your models here.
class EMP(models.Model):
    name = models.CharField(max_length=30)
    number = models.BigIntegerField()
    email = models.EmailField()
    department = models.CharField(max_length=20)
