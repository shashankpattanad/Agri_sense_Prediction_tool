# AGRISENSE

AGRISENSE is now a Django-based crop planning and yield prediction project built from the workflow and synopsis documents in this repository. The current version includes:

- Farmer assessment intake
- Weather trend analysis using seeded historical data
- Crop suitability recommendations
- Fertilizer planning
- Pest risk assessment
- Yield prediction with a trainable scikit-learn model
- Harvest planning
- Performance reporting

## Stack

- Python 3.12
- Django
- SQLite
- pandas
- scikit-learn
- HTML, CSS, and JavaScript

## Quick Start

1. Install the libraries from `requirements.txt`.
2. Run Django migrations.
3. Seed the demo data.
4. Train the yield model.
5. Start the Django server.

## Commands

```powershell
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo --reset
python manage.py train_yield_model
python manage.py runserver
```

## Migration Maintenance

If you change the Django models later, run:

```powershell
python manage.py makemigrations agrisense
python manage.py migrate
```

## Demo Routes

- `/` dashboard
- `/assessment/new` new AGRISENSE analysis
- `/reports` report and comparison view
