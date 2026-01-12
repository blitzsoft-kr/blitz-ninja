# Blitzninja

A minimal, clean Django template with **Django-Ninja** (API) and **Unfold** (Admin).

## Features

- **Django-Ninja** - Fast async-ready API with OpenAPI docs
- **Unfold Admin** - Modern Django admin theme
- **Dual Admin** - `/admin` for business, `/superadmin` for devs
- **Custom User** - Email-based auth with nickname
- **JWT + OAuth** - Password and Google authentication (warning: OAuth untested)
- **Celery** - Async tasks with Redis
- **S3/MinIO** - Direct upload with presigned URLs
- **Image Processing** - Async WebP conversion (pyvips)
- **FCM Push** - Without `firebase_admin` SDK (warning: untested)
- **Cursor Pagination** - Keyset pagination via query-pager

## Tech Stack

| Component | Technology |
|-----------|------------|
| Framework | Django 6.x + Django-Ninja |
| Admin | Unfold |
| Database | MySQL 8.0+ |
| Cache/Broker | Redis |
| Task Queue | Celery |
| Storage | S3 / MinIO |
| Auth | django-allauth + ninja-jwt |

## Quick Start

```bash
# Clone and enter directory
git clone <repo-url> blitzninja && cd blitzninja

# Copy environment file
cp .env.example .env.local

# Start services
docker compose -f docker-compose.local.yml up -d

# Run migrations and create superuser
docker compose -f docker-compose.local.yml exec app python src/manage.py migrate
docker compose -f docker-compose.local.yml exec app python src/manage.py createsuperuser
```

**Access points:**
- API Docs: http://localhost:8000/api/docs
- Admin: http://localhost:8000/admin/
- MinIO Console: http://localhost:9001/

## Project Structure

```
blitzninja/
├── src/
│   ├── config/                 # Django configuration
│   │   ├── settings/           # base.py, local.py, prod.py
│   │   ├── admin.py            # Dual admin sites
│   │   ├── api.py              # NinjaAPI setup
│   │   ├── secrets.py          # AWS Parameter Store + .env loader
│   │   └── celery.py
│   ├── core/                   # Shared utilities
│   │   ├── models.py           # TimestampedModel, MediaAsset, DeviceToken
│   │   ├── storage.py          # S3Client
│   │   ├── fcm.py              # FCM HTTP v1 client
│   │   └── tasks.py            # Celery tasks
│   ├── user/                   # User management
│   ├── post/                   # Example: Post with multiple images
│   └── notice/                 # Example: Notice with rich editor
├── docker-compose.local.yml
├── nginx.local.conf            # Nginx config for local dev
├── Dockerfile                  # Web server (multi-stage)
└── Dockerfile.celery           # Celery worker
```

## Models

```
User (email, nickname)
├── posts → Post
├── notices → Notice
├── media_assets → MediaAsset
└── device_tokens → DeviceToken

Post (title, content, is_published)
└── images → PostImage → MediaAsset

Notice (title, content, thumbnail → MediaAsset)

MediaAsset (original_key, converted_key, conversion_status)
DeviceToken (token, device_type, is_active)
```

## API Endpoints

Full documentation at `/api/docs`. Key routes:

| Prefix | Description | Auth |
|--------|-------------|------|
| `/api/token/` | JWT (pair, refresh, verify) | - |
| `/api/user/` | Profile, device tokens | JWT |
| `/api/post/` | CRUD, cursor-paginated | JWT (write) |
| `/api/notice/` | CRUD, cursor-paginated | JWT (write) |
| `/api/media/` | Presigned upload URLs | JWT |

### Authentication

Stateless JWT via django-ninja-jwt. Tokens are not stored in database - validated by signature and expiration only. Access token expires in 60 minutes, refresh token in 7 days (configurable via env).

```
POST /api/token/pair    → {access, refresh}   # Login
POST /api/token/refresh → {access}            # Refresh access token
POST /api/token/verify  → 200 OK              # Validate token
```

## Admin Routes

| Route | Type | Purpose |
|-------|------|---------|
| `/admin/` | Unfold | Business admin (User, Post, Notice) |
| `/superadmin/` | Django default | Developer admin (all models) |

## Image Upload Flow

```
1. POST /api/media/presign/ → {upload_url, asset_id}
2. PUT directly to S3/MinIO
3. POST /api/media/upload-complete/{asset_id}/ → triggers WebP conversion
4. POST /api/post/ with image_ids: [asset_id]
```

## Configuration

### Environment Variables

Copy `.env.example` to `.env.local`. Key variables:

| Variable | Description |
|----------|-------------|
| `DJANGO_ENV` | `local` or `prod` |
| `SECRET_KEY` | Django secret key |
| `DB_HOST` | MySQL host (`db` for Docker) |
| `S3_ENDPOINT_URL` | MinIO/S3 endpoint |
| `FCM_PROJECT_ID` | Firebase project ID (optional) |
| `GOOGLE_CLIENT_ID` | Google OAuth (optional) |

### Settings Structure

```
DJANGO_ENV=local  → config/settings/local.py
DJANGO_ENV=prod   → config/settings/prod.py
```

## Docker

### Local Development

```bash
docker compose -f docker-compose.local.yml up -d        # Start
docker compose -f docker-compose.local.yml logs -f app  # Logs
docker compose -f docker-compose.local.yml exec app bash # Shell
docker compose -f docker-compose.local.yml down -v      # Stop + cleanup
```

### Production

Build production images:

```bash
docker build --target prod -t blitzninja:prod .
docker build -f Dockerfile.celery --target prod -t blitzninja-celery:prod .
```

Recommended services:

| Component | Options |
|-----------|---------|
| Container | AWS ECS, GCP Cloud Run, Kubernetes |
| Database | AWS RDS, GCP Cloud SQL, PlanetScale |
| Redis | AWS ElastiCache, Upstash |
| Storage | AWS S3, Cloudflare R2 |
| Secrets | AWS Parameter Store (built-in support) |

## Customization

### Rename Project

```bash
# Replace "blitzninja" with your project name
find . -type f \( -name "*.py" -o -name "*.yml" -o -name "*.toml" -o -name "*.md" -o -name "*.example" -o -name "Dockerfile*" \) \
  -not -path "./.venv/*" \
  -exec sed -i 's/blitzninja/myapp/g; s/Blitzninja/Myapp/g' {} \;
```

### Remove Example Apps

```bash
rm -rf src/post src/notice
# Then remove from INSTALLED_APPS and config/api.py
```

### Add OAuth Providers

```python
# config/settings/base.py
SOCIALACCOUNT_PROVIDERS = {
    "google": {...},  # Already configured
    "github": {
        "APP": {
            "client_id": secrets("GITHUB_CLIENT_ID"),
            "secret": secrets("GITHUB_CLIENT_SECRET"),
        }
    },
}

# Add to INSTALLED_APPS
"allauth.socialaccount.providers.github",
```

## Development

```bash
# Pre-commit hooks
uv run pre-commit install
uv run pre-commit run --all-files

# Tests
uv run pytest
```

## License

MIT
