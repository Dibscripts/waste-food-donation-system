# 🥗 SaveBite — Food Waste Donation Platform

> **Connecting food donors with those in need — reducing waste, one meal at a time.**

SaveBite is a full-stack Django web application that bridges the gap between food donors (restaurants, households, events) and recipients (NGOs, individuals in need), with volunteers facilitating the physical delivery. The platform features role-based access control, real-time email notifications, geo-aware NGO matching, a gamified donor badge system, and a downloadable PDF impact certificate.

---

## ✨ Features

### 🔐 Role-Based Access Control (RBAC)
The platform supports **5 distinct user roles**, each with tailored permissions and dashboards:

| Role | Permissions |
|------|-------------|
| **Donor** | List food donations, approve requests, download certificate |
| **NGO** | Browse & request donations, view request history |
| **Individual** | Browse & request donations, view request history |
| **Volunteer** | Claim deliveries, update delivery status, cancel deliveries |
| **Admin** | Full platform oversight, user/donation management |

### 🍱 Donation Lifecycle
```
Pending → Matched → In Transit → Delivered
                              ↘ Expired
```

### 📦 Core Modules
- **Donor Dashboard** — Track active/completed donations, view badge tier
- **Recipient Dashboard** — Browse live donations, manage requests
- **Volunteer Dashboard** — Claim matched donations for delivery, update status
- **Admin Panel** — Platform-wide stats, filter donations, view all requests
- **Browse Donations** — Filter by food category and minimum quantity
- **Email Notifications** — Auto-alerts on donation listing, request approval, and delivery completion
- **Geo-aware NGO Alerts** — Notifies NGOs within 10 km of a new donation
- **Donor Badge System** — Gamified tiers: Newcomer → Starter → Saver → Hero → Legend
- **PDF Certificate** — Downloadable impact certificate based on total food donated
- **Alert Subscriptions** — Users subscribe to food categories for instant alerts

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Django 4.2, Python 3.13 |
| **Database** | SQLite (dev) / MySQL (production) |
| **Frontend** | HTML5, CSS3, Bootstrap 5, Vanilla JS |
| **Forms** | django-crispy-forms + crispy-bootstrap5 |
| **ML/Analytics** | scikit-learn, pandas, numpy |
| **Email** | Django SMTP (Gmail) |
| **PDF Generation** | ReportLab |
| **Media Handling** | Pillow |
| **Environment** | python-dotenv |
| **Production Server** | Gunicorn |

---

## 📁 Project Structure

```
savebite/
│
├── accounts/                  # Custom user model, auth views, decorators
│   ├── models.py              # User model with role field
│   ├── decorators.py          # RBAC decorators (donor_required, admin_required, etc.)
│   ├── views.py               # Register, login, profile
│   └── templates/accounts/
│
├── donations/                 # Core donation logic
│   ├── models.py              # Donation, DonationRequest, NGO, DonorBadge, etc.
│   ├── views.py               # All views with RBAC enforcement
│   ├── forms.py               # DonationForm
│   ├── ml_predictor.py        # ML-based features
│   ├── management/commands/   # seed_data.py — populate demo data
│   └── templates/donations/
│       ├── home.html
│       ├── dashboard.html
│       ├── browse.html
│       ├── detail.html
│       ├── donate.html
│       └── admin_panel.html
│
├── savebite/                  # Project config
│   └── settings.py
│
├── static/                    # CSS & JS assets
├── templates/                 # Base template
├── .env.example               # Environment variable template
├── requirements.txt
└── manage.py
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- pip
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/Dibscripts/waste-food-donation-system.git
cd waste-food-donation-system
```

### 2. Create a Virtual Environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
```bash
# Copy the example file and fill in your values
copy .env.example .env     # Windows
cp .env.example .env       # macOS/Linux
```

Edit `.env` with your credentials:
```env
SECRET_KEY=your-django-secret-key-here
DEBUG=True
EMAIL_USER=your-email@gmail.com
EMAIL_PASS=your-gmail-app-password
```

> **Gmail App Password**: Go to [myaccount.google.com](https://myaccount.google.com) → Security → 2-Step Verification → App Passwords

### 5. Apply Migrations
```bash
python manage.py migrate
```

### 6. (Optional) Seed Demo Data
```bash
python manage.py seed_data
```

### 7. Create a Superuser (Admin)
```bash
python manage.py createsuperuser
```

### 8. Run the Development Server
```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000/**

---

## 🔑 Default Demo Accounts (after seeding)

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | *(your superuser password)* |
| Donor | `donor1` | `demo1234` |
| NGO | `ngo1` | `demo1234` |
| Individual | `individual1` | `demo1234` |
| Volunteer | `volunteer1` | `demo1234` |

---

## 🌍 Environment Variables Reference

| Variable | Description | Required |
|----------|-------------|----------|
| `SECRET_KEY` | Django secret key | ✅ |
| `DEBUG` | `True` for dev, `False` for prod | ✅ |
| `DB_NAME` | MySQL database name (production) | Production only |
| `DB_USER` | MySQL username (production) | Production only |
| `DB_PASSWORD` | MySQL password (production) | Production only |
| `DB_HOST` | MySQL host (production) | Production only |
| `DB_PORT` | MySQL port, default `3306` | Production only |
| `EMAIL_USER` | Gmail address for sending emails | ✅ |
| `EMAIL_PASS` | Gmail app password | ✅ |

---

## 🗄️ Database Configuration

- **Development**: Uses SQLite automatically (no extra setup needed)
- **Production**: Uses MySQL — set `DEBUG=False` and provide `DB_*` variables in `.env`

---

## 📧 Email Notifications

The following actions trigger automatic email alerts:
- ✅ New donation listed → nearby NGOs & subscribers notified
- ✅ Donation request submitted → donor notified
- ✅ Request approved → recipient notified
- ✅ Volunteer claims delivery → donor & recipient notified
- ✅ Delivery marked complete → donor & recipient notified

---

## 🏅 Donor Badge Tiers

| Tier | Food Donated |
|------|-------------|
| 🌱 Newcomer | 0 kg |
| ⭐ Starter | 1+ kg |
| 💚 Saver | 50+ kg |
| 🦸 Hero | 200+ kg |
| 🌟 Legend | 1000+ kg |

Donors can download a **PDF Certificate of Impact** once they have at least one completed delivery.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit your changes: `git commit -m "Add: your feature description"`
4. Push to the branch: `git push origin feature/your-feature-name`
5. Open a Pull Request

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).

---

## 👨‍💻 Author

**Dibscripts**  
GitHub: [@Dibscripts](https://github.com/Dibscripts)

---

> *"Every meal saved is a life changed."* 🌍
