from rest_framework import serializers
from .models import Ingredient, Recipe

# Serializer for Ingredient (used in GraphQL mutations)
class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = ["id", "name", "description"]


# Serializer for Recipe
class RecipeSerializer(serializers.ModelSerializer):
    # Show ingredient objects when fetching
    ingredients = IngredientSerializer(many=True, read_only=True)

    # Accept ingredient IDs when creating/updating (write-only field)
    ingredient_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )

    class Meta:
        model = Recipe
        fields = [
            "id", "title", "description",
            "ingredients", "ingredient_ids",
            "created_at"
        ]

    # Overriding create to handle ingredient_ids properly
    def create(self, validated_data):
        ids = validated_data.pop("ingredient_ids", [])
        recipe = Recipe.objects.create(**validated_data)
        if ids:
            recipe.ingredients.set(ids)   # Attach ingredients
        return recipe

    # Overriding update for ingredient_ids
    def update(self, instance, validated_data):
        ids = validated_data.pop("ingredient_ids", None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        if ids is not None:
            instance.ingredients.set(ids)
        return instance
