import graphene
from graphene_django import DjangoObjectType
from django.db.models import Q
from .models import Ingredient, Recipe
from .serializers import IngredientSerializer, RecipeSerializer

# GraphQL Types

# IngredientType maps Ingredient model fields
class IngredientType(DjangoObjectType):
    class Meta:
        model = Ingredient
        fields = ("id", "name", "description")

# RecipeType maps Recipe model + adds ingredient_count (calculated field)
class RecipeType(DjangoObjectType):
    ingredient_count = graphene.Int()

    class Meta:
        model = Recipe
        fields = ("id", "title", "description", "ingredients", "created_at", "ingredient_count")

    # resolver for custom field
    def resolve_ingredient_count(self, info):
        return self.ingredients.count()


# Helper: require auth
def require_auth(info):
    user = info.context.user
    if user is None or not user.is_authenticated:
        raise Exception("Authentication credentials were not provided.")


# Queries

# Ingredient list wrapper with pagination support
class IngredientListType(graphene.ObjectType):
    results = graphene.List(IngredientType)  # paginated results
    total_count = graphene.Int()             # total rows available

class Query(graphene.ObjectType):
    # Single ingredient by id
    ingredient = graphene.Field(IngredientType, id=graphene.Int(required=True))

    # Ingredient list with filters
    ingredients = graphene.Field(
        IngredientListType,
        search=graphene.String(),
        limit=graphene.Int(),
        offset=graphene.Int(),
        order_by=graphene.String()
    )

    # Recipe queries
    recipe = graphene.Field(RecipeType, id=graphene.Int(required=True))
    recipes = graphene.List(RecipeType)

    # Query Resolvers
    def resolve_ingredient(self, info, id):
        require_auth(info)
        return Ingredient.objects.filter(pk=id).first()

    def resolve_ingredients(self, info, search=None, limit=10, offset=0, order_by="name"):
        require_auth(info)
        qs = Ingredient.objects.all()

        # Filter by search
        if search:
            qs = qs.filter(Q(name__icontains=search) | Q(description__icontains=search))

        total = qs.count()

        # Apply ordering, pagination
        if order_by:
            qs = qs.order_by(order_by)
        if offset:
            qs = qs[offset:]
        if limit is not None:
            qs = qs[:limit]

        return IngredientListType(results=qs, total_count=total)

    def resolve_recipe(self, info, id):
        require_auth(info)
        return Recipe.objects.filter(pk=id).first()

    def resolve_recipes(self, info):
        require_auth(info)
        return Recipe.objects.all()


# Mutations

# Ingredient CRUD mutations
class CreateIngredient(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)
        description = graphene.String()

    ok = graphene.Boolean()
    ingredient = graphene.Field(IngredientType)

    def mutate(self, info, name, description=None):
        require_auth(info)
        serializer = IngredientSerializer(data={"name": name, "description": description or ""})
        serializer.is_valid(raise_exception=True)
        ingredient = serializer.save()
        return CreateIngredient(ok=True, ingredient=ingredient)


class UpdateIngredient(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)
        name = graphene.String()
        description = graphene.String()

    ok = graphene.Boolean()
    ingredient = graphene.Field(IngredientType)

    def mutate(self, info, id, name=None, description=None):
        require_auth(info)
        ing = Ingredient.objects.get(pk=id)
        serializer = IngredientSerializer(ing, data={"name": name, "description": description}, partial=True)
        serializer.is_valid(raise_exception=True)
        ingredient = serializer.save()
        return UpdateIngredient(ok=True, ingredient=ingredient)


class DeleteIngredient(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)

    ok = graphene.Boolean()
    success_message = graphene.String()

    def mutate(self, info, id):
        require_auth(info)
        ing = Ingredient.objects.get(pk=id)
        ing.delete()
        return DeleteIngredient(ok=True, success_message="Deleted")


# Recipe mutations
class CreateRecipe(graphene.Mutation):
    class Arguments:
        title = graphene.String(required=True)
        description = graphene.String()
        ingredient_ids = graphene.List(graphene.Int)

    ok = graphene.Boolean()
    recipe = graphene.Field(RecipeType)

    def mutate(self, info, title, description=None, ingredient_ids=None):
        require_auth(info)
        serializer = RecipeSerializer(
            data={"title": title, "description": description or "", "ingredient_ids": ingredient_ids or []}
        )
        serializer.is_valid(raise_exception=True)
        recipe = serializer.save()
        return CreateRecipe(ok=True, recipe=recipe)


class UpdateRecipe(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)
        title = graphene.String()
        description = graphene.String()
        ingredient_ids = graphene.List(graphene.Int)

    ok = graphene.Boolean()
    recipe = graphene.Field(RecipeType)

    def mutate(self, info, id, title=None, description=None, ingredient_ids=None):
        require_auth(info)
        recipe = Recipe.objects.get(pk=id)
        data = {"title": title, "description": description, "ingredient_ids": ingredient_ids}
        serializer = RecipeSerializer(recipe, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        recipe = serializer.save()
        return UpdateRecipe(ok=True, recipe=recipe)


# Mutations for adding/removing ingredients from existing recipe
class AddIngredientToRecipe(graphene.Mutation):
    class Arguments:
        recipe_id = graphene.Int(required=True)
        ingredient_id = graphene.Int(required=True)

    ok = graphene.Boolean()
    recipe = graphene.Field(RecipeType)

    def mutate(self, info, recipe_id, ingredient_id):
        require_auth(info)
        recipe = Recipe.objects.get(pk=recipe_id)
        ingredient = Ingredient.objects.get(pk=ingredient_id)
        recipe.ingredients.add(ingredient)
        return AddIngredientToRecipe(ok=True, recipe=recipe)


class RemoveIngredientFromRecipe(graphene.Mutation):
    class Arguments:
        recipe_id = graphene.Int(required=True)
        ingredient_id = graphene.Int(required=True)

    ok = graphene.Boolean()
    recipe = graphene.Field(RecipeType)

    def mutate(self, info, recipe_id, ingredient_id):
        require_auth(info)
        recipe = Recipe.objects.get(pk=recipe_id)
        ingredient = Ingredient.objects.get(pk=ingredient_id)
        recipe.ingredients.remove(ingredient)
        return RemoveIngredientFromRecipe(ok=True, recipe=recipe)


# Register all mutations in the schema
class Mutation(graphene.ObjectType):
    create_ingredient = CreateIngredient.Field()
    update_ingredient = UpdateIngredient.Field()
    delete_ingredient = DeleteIngredient.Field()

    create_recipe = CreateRecipe.Field()
    update_recipe = UpdateRecipe.Field()

    add_ingredient_to_recipe = AddIngredientToRecipe.Field()
    remove_ingredient_from_recipe = RemoveIngredientFromRecipe.Field()


# The final schema exposed to GraphQL endpoint
schema = graphene.Schema(query=Query, mutation=Mutation)
