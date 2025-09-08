
@echo off
pushd %~dp0
cd backend
IF NOT EXIST .venv (
  py -3 -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
cd ..\frontend
IF NOT EXIST node_modules (
  npm install
)
npm run build
cd ..\backend
python manage.py makemigrations api --noinput || echo makemigrations failed
python manage.py migrate --noinput
python manage.py seed_data
python manage.py collectstatic --noinput
echo Starting Django at http://127.0.0.1:8000
python manage.py runserver 127.0.0.1:8000
popd
