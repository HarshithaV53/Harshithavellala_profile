# Harshi's FastAPI Portfolio

A responsive Midnight Lavender portfolio with a protected admin dashboard and SQLite storage.

## Requirements
- Python 3.10+
- pip

## Run on Windows
Open Command Prompt or the VS Code terminal in this project folder:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and change the admin password and session secret. Then load the variables into your terminal before running, or set them directly in your environment. For a quick local first run, the default login is:
- URL: `http://127.0.0.1:8000/admin`
- Username: `admin`
- Password: `change-this-password`

Run the server:

```bash
uvicorn app.main:app --reload
```

Open:
- Portfolio: http://127.0.0.1:8000
- Admin: http://127.0.0.1:8000/admin

## Run on macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Admin usage
1. Visit `/admin` and sign in.
2. Edit profile, education and contact details, then click **Save profile**.
3. Add skills, projects and certifications using the content form.
4. Upload or remove your profile photo in the Profile Image section (JPG, PNG, WEBP or GIF, max 5 MB).
5. Delete an item using its Delete button.

The SQLite database (`app/portfolio.db`) is created automatically on first run.

## Before publishing
- Change the default admin password and `SESSION_SECRET`.
- Add your actual email, WhatsApp number and Instagram handle in the admin.
- Do not publish private credentials.
- Add only projects and skills you can confidently explain.
- The starter project entries are editable examples based on information shared so far.
- Configure HTTPS and secure cookie settings when deploying publicly.

## Notes
The portfolio intentionally does not invent an email address, phone number, Instagram handle, completed certifications, or unconfirmed college name. Add the missing details from `/admin`.
