# DRF + PostgreSQL + JWT + Elasticsearch (Products)
Clean Django REST API featuring:
- DRF CRUD for Category & Product
- PostgreSQL database
- JWT auth (djangorestframework-simplejwt)
- Elasticsearch indexing + search for Product
- Docker Compose for easy local run

## Run
```bash
cp .env.example .env
```
```bash
docker compose up --build
```
or
```bash
make run
```

Then in a shell:
```bash
docker compose exec web bash
python manage.py migrate
python manage.py createsuperuser
```
### JWT
- Get tokens: POST /api/token/  (username, password)
- Refresh: POST /api/token/refresh/
### CRUD
- Categories: /api/categories/
- Products: /api/products/
### Search
- /api/search/?q=phone&page=1&page_size=10
Signals sync ES on product create/update/delete. Images saved in /media.

> All in-code comments are in English.
