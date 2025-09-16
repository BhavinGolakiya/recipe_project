# Recipe Project (Django + GraphQL)

1. Create venv and install:
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt

2. Run migrations:
   python manage.py migrate

3. Create superuser:
   python manage.py createsuperuser

4. Start server:
   python manage.py runserver

## Get token (REST)
POST /api/token/ with JSON:
{
  "username": "admin",
  "password": "admin@123"
}
Response: { "token": "..." }

Send that token to GraphQL endpoint:
Header: Authorization: Token <token>

## GraphQL endpoint
POST or use GraphiQL:
http://127.0.0.1:8000/graphql/

All GraphQL queries/mutations require authentication (token).

To make testing easier, I’ve added a Postman collection in this repository name is Recipe Management API.postman_collection.json