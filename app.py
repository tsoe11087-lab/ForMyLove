from datetime import date, datetime

from flask import Flask, render_template, request, redirect, session
from werkzeug.utils import secure_filename
from pathlib import Path
import os
import secrets
import uuid

from database.database import (
    create_tables,
    add_memory_with_photo,
    get_all_memories,
    search_memories,
    add_special_day,
    get_all_special_days,
    update_special_day,
    delete_special_day
)

app = Flask(__name__)
app.secret_key = os.environ.get(
    "FORMYLOVE_SECRET_KEY", secrets.token_hex(32)
)

APP_PIN = os.environ.get("FORMYLOVE_PIN")
if not APP_PIN:
    raise RuntimeError("FORMYLOVE_PIN environment variable is required.")

UPLOAD_FOLDER = Path(app.root_path) / "static" / "images"
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/", methods=["GET", "POST"])
def login():
    error = ""

    if request.method == "POST":
        pin = request.form.get("pin", "")

        if pin == APP_PIN:
            session["logged_in"] = True
            return redirect("/home")
        else:
            error = "PIN မွားနေပါတယ်။ ပြန်စမ်းကြည့်ပါ။"

    return render_template("login.html", error=error)


@app.route("/home")
def home():
    if not session.get("logged_in"):
        return redirect("/")

    return render_template("home.html")


@app.route("/memories", methods=["GET", "POST"])
def memories():
    if not session.get("logged_in"):
        return redirect("/")

    error = ""
    success = ""

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        memory_date = request.form.get("memory_date", "").strip()
        description = request.form.get("description", "").strip()

        photo = request.files.get("photo")
        image_path = None

        if not title or not memory_date:
            error = "ခေါင်းစဉ်နဲ့ ရက်စွဲ ဖြည့်ပေးပါ။"

        elif photo and photo.filename:
            if not allowed_file(photo.filename):
                error = "JPG, JPEG, PNG, WEBP ပုံများသာ ရွေးပါ။"
            else:
                extension = photo.filename.rsplit(".", 1)[1].lower()
                filename = secure_filename(
                    f"{uuid.uuid4().hex}.{extension}"
                )

                save_path = UPLOAD_FOLDER / filename
                photo.save(save_path)
                image_path = f"images/{filename}"

        if not error:
            try:
                add_memory_with_photo(
                    title,
                    memory_date,
                    description,
                    image_path
                )
                success = "အမှတ်တရ သိမ်းဆည်းပြီးပါပြီ ❤️"
            except Exception:
                if image_path:
                    saved_file = UPLOAD_FOLDER / Path(image_path).name
                    saved_file.unlink(missing_ok=True)

                error = "သိမ်းဆည်းရာတွင် အမှားဖြစ်နေပါတယ်။"

    return render_template(
        "memories.html",
        error=error,
        success=success
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.errorhandler(413)
def file_too_large(error):
    return "ဓာတ်ပုံအရွယ်အစား 5 MB ထက် မကျော်ရပါ။", 413


@app.route("/memories/gallery")
def memory_gallery():
    if not session.get("logged_in"):
        return redirect("/")

    memories = get_all_memories()

    return render_template(
        "memory_gallery.html",
        memories=memories
    )
@app.route("/search", methods=["GET", "POST"])
def search():
    if not session.get("logged_in"):
        return redirect("/")

    results = []
    keyword = ""

    if request.method == "POST":
        keyword = request.form.get("keyword", "").strip()

        if keyword:
            results = search_memories(keyword)

    return render_template(
        "search.html",
        results=results,
        keyword=keyword
    )


def calculate_next_event(event_date):
    today = date.today()
    target = datetime.strptime(event_date, "%Y-%m-%d").date()

    year = today.year

    while True:
        try:
            next_event = target.replace(year=year)
        except ValueError:
            next_event = date(year, 2, 28)

        if next_event >= today:
            return next_event

        year += 1


def calculate_countdown(event_date):
    return (calculate_next_event(event_date) - date.today()).days


@app.route("/special-days", methods=["GET", "POST"])
def special_days():
    if not session.get("logged_in"):
        return redirect("/")

    error = ""
    success = ""

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        event_date = request.form.get("event_date", "").strip()
        event_type = request.form.get("event_type", "").strip()

        if not title or not event_date or event_type not in ["Birthday", "Anniversary"]:
            error = "အချက်အလက်အားလုံး မှန်ကန်စွာ ဖြည့်ပါ။"
        else:
            add_special_day(title, event_date, event_type)
            success = "အရေးကြီးတဲ့နေ့ကို သိမ်းဆည်းပြီးပါပြီ ❤️"

    days = get_all_special_days()

    countdown_days = []
    for item in days:
        countdown_days.append({
            "id": item[0],
            "title": item[1],
            "event_date": item[2],
            "event_type": item[3],
            "remaining_days": calculate_countdown(item[2]),
            "next_event": calculate_next_event(item[2]).isoformat()
        })

    return render_template(
        "special_days.html",
        days=countdown_days,
        error=error,
        success=success
    )


@app.route("/special-days/edit/<int:day_id>", methods=["GET", "POST"])
def edit_special_day(day_id):
    if not session.get("logged_in"):
        return redirect("/")

    days = get_all_special_days()
    day = next((item for item in days if item[0] == day_id), None)

    if day is None:
        return "Special day not found", 404

    error = ""

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        event_date = request.form.get("event_date", "").strip()
        event_type = request.form.get("event_type", "").strip()

        try:
            datetime.strptime(event_date, "%Y-%m-%d")
            valid_date = True
        except ValueError:
            valid_date = False

        if not title or not valid_date or event_type not in ["Birthday", "Anniversary"]:
            error = "အချက်အလက်အားလုံး မှန်ကန်စွာ ဖြည့်ပါ။"
        else:
            update_special_day(day_id, title, event_date, event_type)
            return redirect("/special-days")

    return render_template(
        "edit_special_day.html",
        day=day,
        error=error
    )


@app.route("/special-days/delete/<int:day_id>", methods=["POST"])
def remove_special_day(day_id):
    if not session.get("logged_in"):
        return redirect("/")

    days = get_all_special_days()
    if not any(item[0] == day_id for item in days):
        return "Special day not found", 404

    delete_special_day(day_id)
    return redirect("/special-days")


if __name__ == "__main__":
    create_tables()
    app.run(host="127.0.0.1", port=5000, debug=False)
