# College Event Management System (Django + PostgreSQL prototype)

A working prototype for a B.Tech CSE minor project. Students browse and register for
college events; admins create events and manage registrations.

**Stack:** Python, Django, PostgreSQL, HTML, CSS, JavaScript, Bootstrap 5 (VS Code for editing).

---------------------------------------------------------------------
## How to run it (Windows / Mac / Linux)

### Step 0: Install once
1. **Python 3.10+** (tick "Add Python to PATH" on Windows): https://www.python.org
2. **PostgreSQL** (remember the password you set for user `postgres`): https://www.postgresql.org/download/
3. **VS Code**

### Step 1: Create the database
Open **pgAdmin** (installed with PostgreSQL) -> right-click *Databases* -> *Create* -> name it
`college_event_management`.
Or in a terminal:  `psql -U postgres -c "CREATE DATABASE college_event_management;"`

### Step 2: Open the project in VS Code
Open the folder `college-event-management`, then open the terminal (Ctrl + `).

### Step 3: Create a virtual environment and install packages
```
python -m venv venv
venv\Scripts\activate          (Windows)
source venv/bin/activate       (Mac / Linux)
pip install -r requirements.txt
```

### Step 4: Put your PostgreSQL password in settings
Open `config/settings.py`, find `DATABASES`, and change the `PASSWORD` default
(or set the environment variable `DB_PASSWORD`).
If your user is not `postgres`, change `USER` as well.

### Step 5: Create tables and demo data
```
python manage.py migrate
python manage.py seed_data
```

### Step 6: Start the server
```
python manage.py runserver
```
Open **http://127.0.0.1:8000/**

### Demo logins
| Role    | Username | Password     |
|---------|----------|--------------|
| Admin   | admin    | Admin@123    |
| Student | rahul    | Student@123  |

Students can also create their own account from the Register page.
Note: Bootstrap, icons and fonts load from a CDN, so you need internet for the styling.

---------------------------------------------------------------------
## Project structure
```
college-event-management/
├── manage.py                    # Django command tool
├── requirements.txt
├── config/                      # project settings (database, apps, templates)
│   ├── settings.py
│   └── urls.py
├── events/                      # the main app
│   ├── models.py                # tables: User, Event, Registration, ContactMessage
│   ├── forms.py                 # forms + validation rules
│   ├── views.py                 # page logic (public, login, student, admin)
│   ├── urls.py                  # address -> view mapping
│   ├── decorators.py            # admin_required / student_required guards
│   └── management/commands/seed_data.py   # demo data
├── templates/                   # HTML pages
│   ├── base.html, index.html, events.html, event_details.html
│   ├── login.html, register.html, contact.html
│   ├── student/                 # student dashboard + my registrations
│   ├── admin_panel/             # admin dashboard, events, registrations, messages
│   └── includes/                # reusable pieces (event card, form field ...)
├── static/css, static/js, static/images
├── media/                       # uploaded event images (created automatically)
└── database/college_event_management.sql   # reference schema for your report
```

## Pages and URLs
| URL | Who | What |
|-----|-----|------|
| `/` | everyone | Home: hero, upcoming, featured, about, contact |
| `/events/` | everyone | Search (`?q=`) and category filter (`?category=`) |
| `/events/<id>/` | everyone | Details; register / cancel button for students |
| `/register/`, `/login/`, `/logout/` | everyone | Authentication |
| `/student/dashboard/`, `/student/registrations/` | student | Stats, status, cancel |
| `/manage/` | admin | Dashboard statistics |
| `/manage/events/` (+ add, edit, delete) | admin | Event CRUD |
| `/manage/events/<id>/registrations/` | admin | Students registered for one event |
| `/manage/registrations/` | admin | Approve / reject / remove, filter by status |
| `/manage/messages/` | admin | Contact messages |
| `/django-admin/` | admin | Django's built-in admin (bonus) |

---------------------------------------------------------------------
## Viva cheat-sheet

**Why Django + PostgreSQL?** Django is a Python web framework that follows the MVT pattern
(Model-View-Template). PostgreSQL is a reliable open-source relational database.

**MVT in this project**
- *Model* = `events/models.py` (tables)
- *View* = `events/views.py` (logic for each page)
- *Template* = `templates/*.html` (what the user sees)

**Security (and where it is in the code)**
| Requirement | How it is done |
|---|---|
| Sessions | Django sessions: `login(request, user)` in `views.py` |
| Password hashing | Django hashes with PBKDF2 + salt automatically (like `password_hash()`); `form.get_user()` checks it (like `password_verify()`) |
| SQL injection | Django ORM uses parameterised queries; no raw SQL anywhere |
| Input validation | `forms.py` (phone, unique email, deadline <= event date, capacity >= 1) |
| Admin protection | `@admin_required` decorator on every admin view |
| CSRF | `{% csrf_token %}` in every form + CSRF middleware |
| Duplicate registration | `UniqueConstraint(user, event)` in the database + a check in `register_for_event` |
| Overbooking | `transaction.atomic()` + `select_for_update()` so two students cannot take the last seat |

**Registration status flow:** Pending -> Approved / Rejected (by admin). A student can
Cancel (Pending/Approved -> Cancelled) and register again later, unless rejected.
Pending and Approved registrations both take a seat.

**Database relationships:** `User 1---* Registration *---1 Event`. Deleting an event deletes
its registrations (`ON DELETE CASCADE`).

## Ideas for improvement (mention in viva)
Email notifications, QR-code tickets, attendance marking, payment for paid events, CSV export of participants.
