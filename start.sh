
#!/usr/bin/env bash
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
# backend venv
cd backend
if [ ! -d ".venv" ]; then python3 -m venv .venv; fi
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
# frontend deps
cd ../frontend
# if [ ! -d "node_modules" ]; then npm install; fi
npm install
npm run build
cd ../backend
# migrations + seed
python manage.py makemigrations api
python manage.py migrate
python manage.py seed_data
python manage.py collectstatic --noinput
echo "Starting Django at http://127.0.0.1:8000"
python manage.py runserver 127.0.0.1:8000
