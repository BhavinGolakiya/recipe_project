from django.contrib import admin
from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from graphene_django.views import GraphQLView
from core import schema as core_schema
from core import views as core_views

urlpatterns = [
    path("admin/", admin.site.urls),
    # REST endpoint to obtain token
    path("api/token/", core_views.obtain_auth_token_view, name="api-token"),
    # GraphQL endpoint (CSRF exempt for API clients)
    path("graphql/", csrf_exempt(GraphQLView.as_view(graphiql=True))),
]
