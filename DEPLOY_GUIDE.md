# EdTech.app — Deploy Guide (Render.com)

## 0. Pehle local mein verify karo

```bash
cd EdTech.app
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

export DEBUG=True SECRET_KEY=local-dev ALLOWED_HOSTS=localhost,127.0.0.1
python manage.py migrate
python manage.py test          # 10/10 pass hone chahiye
python manage.py createsuperuser
python manage.py runserver
```

## 1. GitHub par push karo

```bash
git init
git add .
git commit -m "Production-ready: fixed migrations, auth, security, CI"
git branch -M main
git remote add origin https://github.com/Rajeevswami/EdTech.app.git
git push -u origin main --force
```
`.gitignore` already laga hai — `venv/`, `db.sqlite3`, `.env`, `__pycache__` kabhi commit nahi honge.

## 2. Render par PostgreSQL banao

1. render.com → New → PostgreSQL → free tier → region same rakho jo web service ka hoga.
2. Banne ke baad **Internal Database URL** copy kar lo (web service usi region mein hone se internal URL use hoga, latency kam).

## 3. Render par Redis banao (Celery + Channels ke liye)

1. New → Redis → free tier.
2. Internal Redis URL copy karo.

## 4. Web Service banao

1. New → Web Service → apna GitHub repo connect karo.
2. Runtime: Docker (Dockerfile already root mein hai, Render auto-detect karega).
3. Health Check Path: `/healthz/`
4. Environment variables (Render dashboard → Environment):

```
DEBUG=False
SECRET_KEY=<naya random value — neeche command>
ALLOWED_HOSTS=your-app.onrender.com
DB_ENGINE=django.db.backends.postgresql
DB_NAME=<from postgres dashboard>
DB_USER=<from postgres dashboard>
DB_PASSWORD=<from postgres dashboard>
DB_HOST=<internal postgres host>
DB_PORT=5432
REDIS_URL=<internal redis url>
CORS_ALLOWED_ORIGINS=https://your-frontend-domain.com
CSRF_TRUSTED_ORIGINS=https://your-app.onrender.com
RAZORPAY_KEY_ID=<live key>
RAZORPAY_KEY_SECRET=<live secret>
AWS_ACCESS_KEY_ID=<s3 key>
AWS_SECRET_ACCESS_KEY=<s3 secret>
AWS_STORAGE_BUCKET_NAME=<bucket name>
AWS_S3_REGION_NAME=ap-south-1
EMAIL_HOST_USER=<gmail or smtp user>
EMAIL_HOST_PASSWORD=<app password>
SENTRY_DSN=<optional but recommended>
```

`SECRET_KEY` generate karne ke liye:
```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

5. **Start Command** override karo (Dockerfile ka default CMD already daphne run karta hai, but migrate bhi chalana hai deploy ke time):
```
sh -c "python manage.py migrate --noinput && daphne -b 0.0.0.0 -p 8000 config.asgi:application"
```

## 5. Celery worker — alag Background Worker service

Render par ek **Background Worker** (web service nahi) banao, same repo, same env vars:
```
celery -A config worker -l info --concurrency=2
```

## 6. Celery beat — doosra Background Worker

```
celery -A config beat -l info
```
(`django_celery_beat` install nahi hai — schedule `config/celery.py` mein static hai, isliye plain `celery beat` hi chalega, extra flag mat lagana.)

## 7. Static & media files

- Static files: Whitenoise already configured hai, Dockerfile build ke time `collectstatic` chala deta hai — extra setup nahi chahiye.
- Media (course videos, thumbnails, avatars): production mein `USE_S3 = not DEBUG` hai, isliye `DEBUG=False` set karte hi sab AWS S3 mein chala jayega. S3 bucket pehle se bana hona chahiye with public-read ya signed-URL policy as per tumhara use case.

## 8. Deploy ke baad verify

```bash
curl https://your-app.onrender.com/healthz/
# {"status": "ok"}

curl -X POST https://your-app.onrender.com/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@test.com","password":"TestPass123!"}'
```

## 9. Monitoring

- Sentry DSN env var already wired in settings.py — bas dashboard se DSN le ke daal do, errors auto-capture honge.
- Render dashboard → Logs tab se stdout logs live dikhte hain (file-logging hata di hai isliye yahi source of truth hai).

## Production checklist (sab fix ho chuka hai is package mein)
- [x] `.gitignore` — secrets/pycache kabhi commit nahi honge
- [x] Migrations generated for all 6 apps
- [x] `ROOT_URLCONF` missing tha — fixed (without this nothing routed)
- [x] `TokenAuthentication` missing tha REST_FRAMEWORK mein — fixed (without this login tokens kaam nahi karte the)
- [x] `rest_framework.authtoken` app missing tha INSTALLED_APPS mein — fixed
- [x] `django-redis` requirements.txt mein missing tha — fixed
- [x] EMAIL_* settings missing the despite code using them — fixed
- [x] `/healthz/` lightweight endpoint add kiya for platform health checks
- [x] CORS + CSRF_TRUSTED_ORIGINS env-driven
- [x] File-logging hata ke stdout-first kiya (ephemeral filesystems ke liye)
- [x] `celery beat` ka broken `DatabaseScheduler` flag fix kiya
- [x] 10 tests added (auth flow + course visibility + health check), sab pass
- [x] GitHub Actions CI — har push/PR par test + migration-check chalega
- [x] `python manage.py check --deploy` → zero warnings in prod mode
