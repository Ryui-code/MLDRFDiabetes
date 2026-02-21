from django.contrib.auth.models import AbstractUser
from django.db import models

class UserProfile(AbstractUser):
    registered_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f'{self.username} - {self.registered_date}'

class Diabetes(models.Model):
    Pregnancies = models.IntegerField()
    Glucose = models.IntegerField()
    BloodPressure = models.IntegerField()
    SkinThickness = models.IntegerField()
    Insulin = models.IntegerField()
    BMI = models.FloatField()
    DiabetesPedigreeFunction = models.FloatField()
    Age = models.IntegerField()
    predict = models.BooleanField(null=True, blank=True)
    probability = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f'{self.predict}%'