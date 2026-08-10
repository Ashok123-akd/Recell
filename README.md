# 📱 Second-Hand Mobile Buy/Sell Platform

A Django marketplace where users list, browse, search, and buy/sell used phones.

Team:
- **Abinash** — Backend & Database (models, auth, admin)
- **Rounak** — Content & Design (templates polish, CSS, branding, copy)
- **Ashok** — Marketplace & Integration (listings, search/filter, wishlist, testing) ← this repo's `marketplace` app

---

## 1. What's in this folder

```
secondhand_mobile/
├── manage.py
├── requirements.txt
├── config/            # settings.py, urls.py (project-wide)
├── accounts/          # PLACEHOLDER — swap with Abinash's real auth app
├── mobiles/           # PLACEHOLDER — swap with Abinash's real Mobile/Brand/Category models
├── marketplace/        # ★ Ashok's real work — listings, search, filter, wishlist
├── templates/          # every page's HTML (base layout + all pages)
├── static/css/style.css  # site-wide CSS
├── static/js/main.js
└── media/               # uploaded phone photos land here
```

> **Important — merging with Abinash's branch:**
> `accounts/models.py` and `mobiles/models.py` here are placeholders that match the field
> names your team already agreed on (`Mobile.brand`, `Mobile.model_name`, `Mobile.price`,
> `Mobile.condition`, `Mobile.ram`, `Mobile.storage`, `Mobile.color`, `Mobile.purchase_year`,
> `Mobile.battery_health`, `Mobile.description`, `Mobile.location`, `Mobile.image`,
> `Mobile.seller`, `Mobile.is_sold`). Once you `git pull` his real backend branch:
> 1. Replace `accounts/models.py` and `mobiles/models.py` with his files.
> 2. If any field names differ, either rename them to match what's above, or update the
>    references in `marketplace/views.py` and `marketplace/forms.py` to match his names.
> 3. Delete the old migrations in `accounts/migrations/` and `mobiles/migrations/`
>    (keep `__init__.py`) and run `makemigrations` again.
> 4. Keep the URL names `accounts:login`, `accounts:register`, `accounts:logout`,
>    `accounts:dashboard` the same so nothing else breaks.

---

## 2. Requirements / dependencies

You need **Python 3.10+**. Everything else is in `requirements.txt`:

```
Django>=5.0,<6.0
Pillow>=10.0
```

`Pillow` is required because `Mobile.image` is an `ImageField` — Django needs it to
handle image uploads (phone photos).

---

## 3. Setup — step by step

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create the database tables
python manage.py makemigrations
python manage.py migrate

# 4. Create an admin account (so you can add Brands/Categories from /admin/)
python manage.py createsuperuser

# 5. Run the dev server
python manage.py runserver
```

Visit:
- **http://127.0.0.1:8000/** — the site
- **http://127.0.0.1:8000/admin/** — Django admin (log in with the superuser you made)

### Add some starter data
Before listings look good, log into `/admin/` and add a few **Brands** (Apple, Samsung,
Xiaomi...) and **Categories** — the "sell a phone" form and the filter bar both use these.

---

## 4. What each app does (for your presentation)

| App | Owner | Responsibility |
|---|---|---|
| `accounts` | Abinash | Registration, login, logout, profile |
| `mobiles` | Abinash | `Mobile`, `Brand`, `Category` models + Django admin |
| `marketplace` | **Ashok** | Home feed, browse/search/filter, listing create/edit/delete, mark as sold, wishlist |
| `templates/`, `static/css/` | Rounak (this scaffold covers the basics so you're not blocked) | Visual polish, branding, final copy |

### Ashok's URLs (marketplace app)
| URL | Purpose |
|---|---|
| `/mobiles/` | Browse + search + filter grid |
| `/mobiles/sell/` | Create a listing (login required) |
| `/mobiles/<id>/` | Listing detail page |
| `/mobiles/<id>/edit/` | Edit your own listing |
| `/mobiles/<id>/delete/` | Delete your own listing |
| `/mobiles/<id>/sold/` | Mark your listing as sold |
| `/mobiles/<id>/wishlist-toggle/` | Add/remove from wishlist |
| `/mobiles/wishlist/` | View your saved listings |

---

## 5. Testing checklist (for Ashok's "integration & testing" role)

- [ ] Register a new user, log in, log out
- [ ] Create a listing with an image, confirm it shows on the home page
- [ ] Search by phone name, filter by brand/condition/price/RAM/storage
- [ ] Sort by price low→high and high→low
- [ ] Add/remove a listing from wishlist as a second test user
- [ ] Edit and delete your own listing (and confirm you can't edit someone else's — try
      changing the URL to another user's listing ID while logged in as yourself)
- [ ] Mark a listing as sold and confirm it disappears from the browse grid
- [ ] Resize the browser window / open on a phone to check the responsive layout

---

## 6. Handing this to Rounak

Everything Rounak needs to touch lives in:
- `templates/` (all `.html` files)
- `static/css/style.css`
- `static/images/`

He doesn't need to touch any `.py` file. See the CSS walkthrough at the end of the chat
response this README came with for how the stylesheet is organized.
