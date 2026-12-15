"""Library Management System: Flask application with JSON file storage."""
import json, os, re, secrets
from datetime import date, timedelta
from pathlib import Path
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

BASE = Path(__file__).parent
DATA = BASE / "data"
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(16)

BOOK_FIELDS = ["title", "author", "isbn", "category", "publisher", "year", "total"]
MEMBER_FIELDS = ["name", "email", "phone", "address"]


# ---------- JSON storage ----------
def load(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def save(name, rows):
    """Write to a temporary file first so a crash cannot leave half a file."""
    tmp = DATA / f"{name}.tmp"
    tmp.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    os.replace(tmp, DATA / f"{name}.json")


def next_id(rows, prefix):
    return f"{prefix}{max((int(r['id'][1:]) for r in rows), default=0) + 1:03d}"


def find(rows, item_id):
    return next((r for r in rows if r["id"] == item_id), None) or abort(404)


def init_data():
    """Create missing JSON files, with sample records on first run."""
    DATA.mkdir(exist_ok=True)
    books = [
        ("Clean Code", "Robert C. Martin", "9780132350884", "Programming", "Prentice Hall", 2008, 4, 3),
        ("Introduction to Algorithms", "Thomas H. Cormen", "9780262033848", "Computer Science", "MIT Press", 2009, 3, 2),
        ("Database System Concepts", "Abraham Silberschatz", "9780078022159", "Computer Science", "McGraw-Hill", 2010, 2, 2),
        ("Wings of Fire", "A. P. J. Abdul Kalam", "9788173711466", "Biography", "Universities Press", 1999, 5, 5),
    ]
    members = [("Ananya Sen", "ananya@example.com", "9000000001", "Kolkata"),
               ("Rahul Das", "rahul@example.com", "9000000002", "Naihati")]
    today = date.today()
    samples = {
        "books": [dict(zip(["id"] + BOOK_FIELDS + ["available"], (f"B{i:03d}",) + b)) for i, b in enumerate(books, 1)],
        "members": [dict(zip(["id"] + MEMBER_FIELDS, (f"M{i:03d}",) + m), registered=today.isoformat()) for i, m in enumerate(members, 1)],
        "transactions": [
            {"id": f"T{i:03d}", "book_id": b, "member_id": m, "issued": str(today - timedelta(days=ago)),
             "due": str(today - timedelta(days=ago - 14)), "returned": None}
            for i, (b, m, ago) in enumerate([("B001", "M001", 20), ("B002", "M002", 3)], 1)],
    }
    for name, rows in samples.items():
        if not (DATA / f"{name}.json").exists():
            save(name, rows)


def transactions():
    """Transactions joined with book and member names, plus overdue days."""
    books = {b["id"]: b["title"] for b in load("books")}
    members = {m["id"]: m["name"] for m in load("members")}
    rows = []
    for t in load("transactions"):
        end = date.fromisoformat(t["returned"]) if t["returned"] else date.today()
        rows.append(dict(t, book=books.get(t["book_id"], "Deleted book"),
                         member=members.get(t["member_id"], "Deleted member"),
                         overdue=max(0, (end - date.fromisoformat(t["due"])).days)))
    return rows[::-1]


def matches(row, query):
    return query.lower() in " ".join(str(v) for v in row.values()).lower()


# ---------- Security and errors ----------
@app.before_request
def csrf_protect():
    if request.method == "POST" and (not session.get("token") or request.form.get("token") != session["token"]):
        abort(400)


@app.context_processor
def inject_token():
    session.setdefault("token", secrets.token_hex(16))
    return {"token": session["token"]}


@app.errorhandler(400)
@app.errorhandler(404)
@app.errorhandler(500)
def show_error(error):
    code = getattr(error, "code", 500)
    message = {400: "The form expired. Go back, refresh and try again.",
               404: "That page or record was not found.",
               500: "Something failed. Check that the JSON files in data/ are valid."}[code]
    return f"<h1>Error {code}</h1><p>{message}</p><a href='/'>Go to dashboard</a>", code


# ---------- Dashboard ----------
@app.route("/")
def dashboard():
    books, history = load("books"), transactions()
    categories = {}
    for b in books:
        categories[b["category"]] = categories.get(b["category"], 0) + b["total"]
    stats = {"Total copies": sum(b["total"] for b in books),
             "Available copies": sum(b["available"] for b in books),
             "Issued copies": sum(not t["returned"] for t in history),
             "Members": len(load("members"))}
    return render_template("dashboard.html", stats=stats, recent=history[:5], categories=categories)


# ---------- Books ----------
@app.route("/books")
def books():
    rows = load("books")
    q, category = request.args.get("q", "").strip(), request.args.get("category", "")
    categories = sorted({b["category"] for b in rows})
    # Search only the four fields named in the requirements
    rows = [b for b in rows if matches({k: b[k] for k in ("title", "author", "isbn", "category")}, q)
            and category in ("", b["category"])]
    return render_template("books.html", books=rows, categories=categories, q=q, category=category)


def validate_book(form, rows, book):
    """Return (clean data, list of errors). `book` is None when adding."""
    data = {f: form.get(f, "").strip() for f in BOOK_FIELDS}
    errors = ["All fields are required."] if not all(data.values()) else []
    isbn = re.sub(r"[\s-]", "", data["isbn"]).upper()
    if not re.fullmatch(r"\d{9}[\dX]|\d{13}", isbn):
        errors.append("ISBN must have 10 or 13 characters.")
    if any(r["isbn"] == isbn and r is not book for r in rows):
        errors.append("A book with this ISBN already exists.")
    issued = book["total"] - book["available"] if book else 0
    try:
        data["year"], data["total"] = int(data["year"]), int(data["total"])
        if not 1450 <= data["year"] <= date.today().year:
            errors.append("Enter a valid publication year.")
        if data["total"] < max(issued, 0):
            errors.append(f"Total copies cannot be less than the {issued} issued.")
    except ValueError:
        errors.append("Year and total copies must be whole numbers.")
    if not errors:
        data.update(isbn=isbn, available=data["total"] - issued)
    return data, errors


@app.route("/books/add", methods=["GET", "POST"], endpoint="add_book")
@app.route("/books/<item_id>/edit", methods=["GET", "POST"], endpoint="edit_book")
def book_form(item_id=None):
    rows = load("books")
    book = find(rows, item_id) if item_id else None
    values = book or {}
    if request.method == "POST":
        data, errors = validate_book(request.form, rows, book)
        if not errors:
            if book:
                book.update(data)
            else:
                rows.append({"id": next_id(rows, "B"), **data})
            save("books", rows)
            flash("Book saved.", "success")
            return redirect(url_for("books"))
        for e in errors:
            flash(e, "error")
        values = request.form
    return render_template("edit_book.html" if book else "add_book.html", item=book, v=values)


# ---------- Members ----------
@app.route("/members")
def members():
    q = request.args.get("q", "").strip()
    return render_template("members.html", members=[m for m in load("members") if matches(m, q)], q=q)


@app.route("/members/add", methods=["GET", "POST"], endpoint="add_member")
@app.route("/members/<item_id>/edit", methods=["GET", "POST"], endpoint="edit_member")
def member_form(item_id=None):
    rows = load("members")
    member = find(rows, item_id) if item_id else None
    values = member or {}
    if request.method == "POST":
        data = {f: request.form.get(f, "").strip() for f in MEMBER_FIELDS}
        errors = ["All fields are required."] if not all(data.values()) else []
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data["email"]):
            errors.append("Enter a valid email address.")
        if not re.fullmatch(r"\+?\d{10,13}", data["phone"]):
            errors.append("Phone must have 10 to 13 digits.")
        if any(r["email"].lower() == data["email"].lower() and r is not member for r in rows):
            errors.append("This email is already registered.")
        if not errors:
            if member:
                member.update(data)
            else:
                rows.append({"id": next_id(rows, "M"), **data, "registered": date.today().isoformat()})
            save("members", rows)
            flash("Member saved.", "success")
            return redirect(url_for("members"))
        for e in errors:
            flash(e, "error")
        values = request.form
    return render_template("edit_member.html" if member else "add_member.html", item=member, v=values)


# ---------- Delete ----------
@app.post("/delete/<kind>/<item_id>")
def delete(kind, item_id):
    if kind not in ("books", "members"):
        abort(404)
    rows = load(kind)
    item = find(rows, item_id)
    key = "book_id" if kind == "books" else "member_id"
    if any(t[key] == item_id and not t["returned"] for t in load("transactions")):
        flash("Cannot delete while a book is still issued.", "error")
    else:
        rows.remove(item)
        save(kind, rows)
        flash("Record deleted.", "success")
    return redirect(url_for(kind))


# ---------- Issue and return ----------
@app.route("/issue", methods=["GET", "POST"])
def issue_book():
    books, members = load("books"), load("members")
    today = date.today()
    if request.method == "POST":
        book = find(books, request.form.get("book_id"))
        member = find(members, request.form.get("member_id"))
        history = load("transactions")
        try:
            issued = date.fromisoformat(request.form.get("issued", ""))
            due = date.fromisoformat(request.form.get("due", ""))
        except ValueError:
            issued = due = None
        if not issued or issued > today or due < issued:
            flash("Issue date cannot be in the future, and due date cannot precede it.", "error")
        elif book["available"] < 1:
            flash("No copies of this book are available.", "error")
        elif any(t["book_id"] == book["id"] and t["member_id"] == member["id"] and not t["returned"] for t in history):
            flash("This member already has this book.", "error")
        else:
            history.append({"id": next_id(history, "T"), "book_id": book["id"], "member_id": member["id"],
                            "issued": str(issued), "due": str(due), "returned": None})
            book["available"] -= 1
            save("transactions", history)
            save("books", books)
            flash("Book issued.", "success")
            return redirect(url_for("issue_book"))
    return render_template("issue_book.html", books=books, members=members, today=today,
                           due=today + timedelta(days=14), rows=[t for t in transactions() if not t["returned"]])


@app.route("/return", methods=["GET", "POST"])
def return_book():
    if request.method == "POST":
        history, books = load("transactions"), load("books")
        book_id, member_id = request.form.get("book_id"), request.form.get("member_id")
        loan = next((t for t in history if t["book_id"] == book_id and t["member_id"] == member_id
                     and not t["returned"]), None)
        if not loan:
            flash("That book is not currently issued to this member.", "error")
        else:
            loan["returned"] = date.today().isoformat()
            book = find(books, book_id)
            book["available"] = min(book["total"], book["available"] + 1)
            save("transactions", history)
            save("books", books)
            flash("Book returned.", "success")
        return redirect(url_for("return_book"))
    rows = transactions()
    return render_template("return_book.html", books=load("books"), members=load("members"),
                           pending=[t for t in rows if not t["returned"]],
                           returned=[t for t in rows if t["returned"]])


# ---------- History, reports, about ----------
@app.route("/transactions", endpoint="transactions")
def history_page():
    return render_template("transactions.html", rows=transactions())


@app.route("/reports")
def reports():
    rows = transactions()
    return render_template("reports.html", sections={
        "Issued books": [t for t in rows if not t["returned"]],
        "Returned books": [t for t in rows if t["returned"]],
        "Overdue books": [t for t in rows if t["overdue"] and not t["returned"]]})


@app.route("/about")
def about():
    return render_template("about.html")


init_data()

if __name__ == "__main__":
    # One request at a time, so two writes never overlap on the JSON files
    app.run(debug=False, threaded=False)
