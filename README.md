# 🏪 Product Hub — Secure Enterprise Product Management System

A full-stack application featuring a **FastAPI backend** with JWT + RBAC, **MongoDB** with optimized indexing, and a **Flutter mobile app** with secure token storage.

---

## 📁 Project Structure

```
product_hub/
├── backend/                  # FastAPI Python backend
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py     # Environment settings
│   │   │   ├── database.py   # MongoDB connection + indexes
│   │   │   └── security.py   # JWT + password hashing
│   │   ├── dependencies/
│   │   │   └── auth.py       # Auth middleware (get_current_user, require_admin)
│   │   ├── routers/
│   │   │   ├── auth.py       # /api/auth/* endpoints
│   │   │   └── products.py   # /api/products/* endpoints
│   │   ├── schemas/
│   │   │   ├── auth.py       # Pydantic models for auth
│   │   │   └── product.py    # Pydantic models for products
│   │   └── main.py           # FastAPI app entry point
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── flutter_app/              # Flutter mobile application
│   ├── lib/
│   │   ├── main.dart         # App entry point
│   │   ├── models/           # Data models
│   │   ├── providers/        # State management (Provider)
│   │   ├── screens/          # UI screens
│   │   ├── services/         # API + secure storage services
│   │   ├── utils/            # Constants, router
│   │   └── widgets/          # Reusable UI components
│   └── pubspec.yaml
├── docker-compose.yml        # One-command local setup
└── README.md
```

---

## ⚡ Quick Start (Docker — Recommended)

### Prerequisites
- Docker & Docker Compose installed

```bash
# 1. Clone / extract the project
cd product_hub

# 2. Start everything (MongoDB + Backend)
docker-compose up -d

# 3. Backend is live at:
#    http://localhost:8000
#    API docs: http://localhost:8000/docs
```

---

## 🐍 Backend Manual Setup

### Prerequisites
- Python 3.11+
- MongoDB running locally or a MongoDB Atlas URI

```bash
cd backend

# 1. Create virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env — set MONGODB_URL, SECRET_KEY, etc.

# 4. Run the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The server starts at `http://localhost:8000`  
Interactive API docs: `http://localhost:8000/docs`

---

## 📱 Flutter App Setup

### Prerequisites
- Flutter SDK 3.19+ installed
- Android Studio / Xcode for emulator

```bash
cd flutter_app

# 1. Get dependencies
flutter pub get

# 2. Configure API URL
# Edit lib/utils/constants.dart
# Change baseUrl:
#   Android emulator → http://10.0.2.2:8000  (already set)
#   iOS simulator   → http://localhost:8000
#   Real device     → http://<your-machine-ip>:8000

# 3. Run on emulator or device
flutter run
```

---

## 🔑 Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MONGODB_URL` | `mongodb://localhost:27017` | MongoDB connection string |
| `DB_NAME` | `product_hub` | Database name |
| `SECRET_KEY` | (required) | JWT signing secret — **change in production!** |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Token expiry in minutes |
| `UPLOAD_DIR` | `uploads` | Directory for uploaded images |
| `MAX_UPLOAD_SIZE_MB` | `5` | Max image upload size |

---

## 🗄️ MongoDB Index Definitions

```javascript
// Text search on product name
db.products.createIndex({ "name": "text" }, { name: "name_text_index" })

// Category filter index
db.products.createIndex({ "category": 1 }, { name: "category_index" })

// Compound index: name + category
db.products.createIndex(
  { "name": 1, "category": 1 },
  { name: "name_category_compound_index" }
)

// Sort by creation date
db.products.createIndex({ "createdAt": 1 }, { name: "created_at_index" })

// Unique email index for users
db.users.createIndex({ "email": 1 }, { unique: true, name: "email_unique_index" })
```

> All indexes are auto-created on startup via `app/core/database.py`

---

## 📡 API Documentation

### Authentication

| Method | Endpoint | Role | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/register` | Public | Register new user |
| POST | `/api/auth/login` | Public | Login and get JWT token |
| GET | `/api/auth/me` | Protected | Get current user info |
| POST | `/api/auth/logout` | Protected | Logout (clear client token) |

### Products

| Method | Endpoint | Role | Description |
|--------|----------|------|-------------|
| GET | `/api/products` | User, Admin | List products (paginated + filtered) |
| POST | `/api/products` | Admin only | Create product |
| GET | `/api/products/:id` | User, Admin | Get product by ID |
| PUT | `/api/products/:id` | Admin only | Update product |
| DELETE | `/api/products/:id` | Admin only | Delete product |
| POST | `/api/products/:id/image` | Admin only | Upload product image |

### Query Parameters for GET /api/products

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | int | 1 | Page number |
| `limit` | int | 10 | Items per page (max 100) |
| `search` | string | - | Full-text search by name |
| `category` | string | - | Filter by category |

---

## 🧪 Test Users

Register these via the app or API:

```json
// Admin user
{
  "name": "Admin User",
  "email": "admin@example.com",
  "password": "Admin123",
  "role": "admin"
}

// Regular user
{
  "name": "Regular User",
  "email": "user@example.com",
  "password": "User1234",
  "role": "user"
}
```

---

## 🔒 Security Features

- **JWT Authentication** — HS256 signed tokens with configurable expiry
- **RBAC** — Admin/User roles enforced on every protected route
- **Secure Token Storage** — Flutter uses `flutter_secure_storage` (Android Keystore / iOS Keychain)
- **Password Hashing** — bcrypt via `passlib`
- **Input Validation** — Pydantic v2 validators on all requests
- **CORS** — Configurable CORS middleware
- **Image Validation** — File type and size checks on upload

---

## 📱 Mobile Features

- ✅ Auto-login with stored JWT token
- ✅ Secure logout (clears keychain/keystore)
- ✅ Role-based UI (Admin sees Add/Edit/Delete; User sees read-only)
- ✅ Infinite scroll pagination
- ✅ Pull-to-refresh
- ✅ Debounced search
- ✅ Category filter chips
- ✅ Image picker + upload
- ✅ Product detail screen
- ✅ Dark theme UI

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Mobile | Flutter 3.x (Dart) |
| State Management | Provider + ChangeNotifier |
| HTTP Client | Dio |
| Secure Storage | flutter_secure_storage |
| Navigation | go_router |
| Backend | FastAPI (Python 3.12) |
| Database | MongoDB (Motor async driver) |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| Containerization | Docker + Docker Compose |
