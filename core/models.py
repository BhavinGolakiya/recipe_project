from django.db import models

# Ingredient model to store items used in recipes
class Ingredient(models.Model):
    name = models.CharField(max_length=200, unique=True)   
    description = models.TextField(blank=True)             
    def __str__(self):
        return self.name


# Recipe model that can have multiple ingredients
class Recipe(models.Model):
    title = models.CharField(max_length=255)               
    description = models.TextField(blank=True)             
    ingredients = models.ManyToManyField(                  
        Ingredient,
        related_name="recipes",
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)   

    def __str__(self):
        return self.title
