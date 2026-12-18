# Banana Leaf Catering (Django)
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations catering   # skip if migrations folder exists
python manage.py migrate
python manage.py seed                      # sample menu + packages
python manage.py createsuperuser           # admin login
python manage.py runserver
Site: http://127.0.0.1:8000/   Admin: http://127.0.0.1:8000/admin/
