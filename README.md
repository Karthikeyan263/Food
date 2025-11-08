# Hotel Management

A basic Django project for managing hotels and bookings. It includes a `hotels` app where you can expand models, views, and APIs for hotel-related features.

## Requirements

- Python 3.11 (or compatible)
- Django 4.x

## Getting Started

1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate  # Windows
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the project root and adjust the values. A minimal example is shown below.
   ```bash
   type nul > .env  # Windows
   ```
4. Run database migrations:
   ```bash
   python manage.py migrate
   ```
5. Start the development server:
   ```bash
   python manage.py runserver
   ```

## Environment Variables

The project expects its configuration to come from a `.env` file in the project root. A starting point:
```
DJANGO_DEBUG=True
DJANGO_SECRET_KEY=replace-me-with-a-secure-value
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

## Managing Static Files

Collect static files before deploying:
```bash
python manage.py collectstatic
```

## Running Tests

```bash
python manage.py test
```

## Linting

If you use `flake8` or another linter, configure it in `pyproject.toml` or `setup.cfg` and install the corresponding packages in your virtual environment.

