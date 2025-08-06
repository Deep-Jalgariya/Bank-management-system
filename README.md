# 🏦 Bank Django Project

![Django](https://img.shields.io/badge/Django-3.2-green?style=for-the-badge&logo=django)
![Python](https://img.shields.io/badge/Python-3.9-blue?style=for-the-badge&logo=python)
![SQLite](https://img.shields.io/badge/SQLite-Database-orange?style=for-the-badge&logo=sqlite)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

A **simple Django banking management system** to manage accounts, perform deposits, withdrawals, and transfers with an integrated SQLite database.

---

## ✨ Features

- Manage bank accounts  
- Deposit and withdraw funds  
- Transfer money between accounts  
- SQLite database support  
- Admin panel for easy management  

---

## 📂 Project Structure

```
Bank django/
└── bank_project/
    ├── bank_app/          # Core Django banking app
    ├── bank_project/      # Django settings and URLs
    ├── db.sqlite3         # Local SQLite database
    └── manage.py          # Django management commands
```

---

## ⚡ Quick Setup

```bash
# 1️⃣ Clone the repository
git clone https://github.com/Deep-Jalgariya/Bank-management-system
cd Bank-django

# 2️⃣ Create virtual environment (Optional but recommended)
python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate # Mac/Linux

# 3️⃣ Install Django
pip install django

# 4️⃣ Apply migrations & create superuser
python manage.py migrate
python manage.py createsuperuser

# 5️⃣ Run server
python manage.py runserver
```

Access the app at **http://127.0.0.1:8000/** 🚀

---

## 🎯 Usage

- Login to **Django Admin**: `http://127.0.0.1:8000/admin/`  
- Create accounts and perform transactions  

---

## 📜 License

MIT License © 2025
