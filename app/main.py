import os
import uuid
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, Request, Form, Depends, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker, Session

BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'portfolio.db'}")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

class Profile(Base):
    __tablename__ = "profile"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), default="Harshitha Vellala")
    headline = Column(String(240), default="B.Tech AI & ML Student | Aspiring Developer")
    about = Column(Text, default="I am a third-year B.Tech student specialising in Artificial Intelligence and Machine Learning. I enjoy learning by building projects, exploring technology and expressing my creativity through editing.")
    email = Column(String(200), default="")
    whatsapp = Column(String(80), default="")
    instagram = Column(String(240), default="")
    location = Column(String(160), default="Proddatur, Andhra Pradesh, India")
    currently_studying = Column(String(200), default="B.Tech — Artificial Intelligence & Machine Learning")
    school = Column(String(200), default="Geethanjali")
    school_year = Column(String(100), default="Completed 10th in 2022")
    intermediate = Column(String(200), default="Narayana Junior College, Proddatur")
    intermediate_year = Column(String(100), default="2022–2024")
    college = Column(String(200), default="B.Tech (AI & ML)")
    college_year = Column(String(100), default="2024–2028 (currently in 3rd year)")
    languages = Column(String(200), default="English, Telugu")
    photo_url = Column(String(300), default="")

class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True)
    category = Column(String(40), nullable=False)  # skill, project, certification
    title = Column(String(180), nullable=False)
    detail = Column(Text, default="")

Base.metadata.create_all(bind=engine)

# Add the photo column to databases created by an earlier version of this app.
from sqlalchemy import inspect, text
if "photo_url" not in [column["name"] for column in inspect(engine).get_columns("profile")]:
    with engine.begin() as connection:
        connection.execute(text("ALTER TABLE profile ADD COLUMN photo_url VARCHAR(300) DEFAULT ''"))

UPLOAD_DIR = BASE_DIR / "static" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

def seed():
    db = SessionLocal()
    if not db.query(Profile).first():
        db.add(Profile())
    if not db.query(Item).first():
        defaults = [
            ("skill", "Python", "Programming fundamentals and practice"),
            ("skill", "Java", "Programming fundamentals"),
            ("skill", "C", "Programming fundamentals"),
            ("skill", "C++", "Basic programming knowledge"),
            ("skill", "SQL", "Currently learning database queries"),
            ("skill", "HTML & CSS", "Frontend fundamentals"),
            ("skill", "FastAPI", "Backend development — currently learning"),
            ("skill", "Machine Learning", "Academic learning and project work"),
            ("project", "CareBridge / Health Buddy", "A health awareness and prediction project concept using health-related inputs."),
            ("project", "Personal Portfolio", "This portfolio, built with FastAPI, Jinja2 and SQLite."),
        ]
        db.add_all([Item(category=c, title=t, detail=d) for c,t,d in defaults])
    db.commit()
    db.close()
seed()

app = FastAPI(title="Harshi Portfolio")
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SESSION_SECRET", "replace-this-secret-before-deployment"))
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def admin_required(request: Request):
    if not request.session.get("admin"):
        raise HTTPException(status_code=401, detail="Please log in at /admin/login")

@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    profile = db.query(Profile).first()
    items = db.query(Item).all()
    return templates.TemplateResponse("index.html", {"request": request, "profile": profile, "skills": [x for x in items if x.category=="skill"], "projects": [x for x in items if x.category=="project"], "certifications": [x for x in items if x.category=="certification"]})

@app.get("/admin", response_class=HTMLResponse)
def admin(request: Request, db: Session = Depends(get_db)):
    if not request.session.get("admin"):
        return RedirectResponse("/admin/login", status_code=303)
    return templates.TemplateResponse("admin.html", {"request": request, "profile": db.query(Profile).first(), "items": db.query(Item).order_by(Item.category, Item.id).all()})

@app.get("/admin/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": ""})

@app.post("/admin/login", response_class=HTMLResponse)
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    expected_user = os.getenv("ADMIN_USERNAME", "admin")
    expected_password = os.getenv("ADMIN_PASSWORD", "change-this-password")
    if username == expected_user and password == expected_password:
        request.session["admin"] = True
        return RedirectResponse("/admin", status_code=303)
    return templates.TemplateResponse("login.html", {"request": request, "error": "Incorrect username or password."}, status_code=401)

@app.post("/admin/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)

@app.post("/admin/profile")
def update_profile(request: Request, name: str = Form(...), headline: str = Form(...), about: str = Form(...),
                   email: str = Form(""), whatsapp: str = Form(""), instagram: str = Form(""), location: str = Form(""),
                   currently_studying: str = Form(""), school: str = Form(""), school_year: str = Form(""),
                   intermediate: str = Form(""), intermediate_year: str = Form(""), college: str = Form(""),
                   college_year: str = Form(""), languages: str = Form(""), db: Session = Depends(get_db)):
    if not request.session.get("admin"): return RedirectResponse("/admin/login", status_code=303)
    p = db.query(Profile).first()
    for key, value in locals().copy().items():
        if key in {"name","headline","about","email","whatsapp","instagram","location","currently_studying","school","school_year","intermediate","intermediate_year","college","college_year","languages"}:
            setattr(p, key, value.strip())
    db.commit()
    return RedirectResponse("/admin?saved=profile", status_code=303)

@app.post("/admin/photo")
async def upload_photo(request: Request, photo: UploadFile = File(...), db: Session = Depends(get_db)):
    if not request.session.get("admin"):
        return RedirectResponse("/admin/login", status_code=303)

    allowed_types = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
        "image/gif": ".gif",
    }
    extension = allowed_types.get(photo.content_type or "")
    if not extension:
        raise HTTPException(status_code=400, detail="Please upload a JPG, PNG, WEBP or GIF image.")

    contents = await photo.read()
    if not contents:
        raise HTTPException(status_code=400, detail="The selected image is empty.")
    if len(contents) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image must be 5 MB or smaller.")

    filename = f"{uuid.uuid4().hex}{extension}"
    destination = UPLOAD_DIR / filename
    destination.write_bytes(contents)

    profile = db.query(Profile).first()
    old_photo = profile.photo_url if profile else ""
    if profile:
        profile.photo_url = f"/static/uploads/{filename}"
        db.commit()

    # Remove the previous uploaded profile photo, if it was stored by this app.
    if old_photo and old_photo.startswith("/static/uploads/"):
        old_file = BASE_DIR / "static" / old_photo.removeprefix("/static/")
        if old_file.is_file():
            old_file.unlink()

    return RedirectResponse("/admin?saved=photo", status_code=303)


@app.post("/admin/photo/delete")
def delete_photo(request: Request, db: Session = Depends(get_db)):
    if not request.session.get("admin"):
        return RedirectResponse("/admin/login", status_code=303)
    profile = db.query(Profile).first()
    if profile and profile.photo_url:
        old_photo = profile.photo_url
        profile.photo_url = ""
        db.commit()
        if old_photo.startswith("/static/uploads/"):
            old_file = BASE_DIR / "static" / old_photo.removeprefix("/static/")
            if old_file.is_file():
                old_file.unlink()
    return RedirectResponse("/admin?saved=photo-removed", status_code=303)


@app.post("/admin/items")
def add_item(request: Request, category: str = Form(...), title: str = Form(...), detail: str = Form(""), db: Session = Depends(get_db)):
    if not request.session.get("admin"): return RedirectResponse("/admin/login", status_code=303)
    if category not in {"skill","project","certification"}: raise HTTPException(400, "Invalid category")
    db.add(Item(category=category, title=title.strip(), detail=detail.strip()))
    db.commit()
    return RedirectResponse("/admin?saved=item", status_code=303)

@app.post("/admin/items/{item_id}/delete")
def delete_item(item_id: int, request: Request, db: Session = Depends(get_db)):
    if not request.session.get("admin"): return RedirectResponse("/admin/login", status_code=303)
    item = db.get(Item, item_id)
    if item:
        db.delete(item)
        db.commit()
    return RedirectResponse("/admin?saved=deleted", status_code=303)
