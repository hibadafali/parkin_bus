# Bus Parking Management System - Backend

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.8+
- MySQL (XAMPP recommended)
- Tesseract OCR installed

### 2. Installation

```bash
# Install Python dependencies
pip install -r requirements.txt
```

### 3. Database Setup

**A. Create MySQL Database (XAMPP)**
1. Start XAMPP (Apache + MySQL)
2. Open phpMyAdmin: http://localhost/phpmyadmin
3. Create database: `bus_parking`

**B. Initialize Tables**
```bash
python init_db.py
```

**C. Seed Test Users**
```bash
python seed_users.py
```

### 4. Run the Server

```bash
python run.py
```

Server will start on: http://localhost:5000

## 📡 API Endpoints

### Authentication
- `POST /api/v1/auth/login` - Login (returns JWT token)
- `GET /api/v1/me` - Get current user profile

### Parking Management
- `POST /api/v1/detect` - Detect license plate from image
- `GET /api/v1/slots` - Get all parking slots status
- `POST /api/v1/entry` - Register bus entry
- `POST /api/v1/exit` - Register bus exit (calculates fee)

### Driver Accounting
- `GET /api/v1/driver/accounting?plate=XXX` - Get accounting for a bus

## 🔐 Test Credentials

| Role     | Username   | Password    |
|----------|------------|-------------|
| Admin    | admin      | admin123    |
| Driver   | driver1    | driver123   |
| Operator | operator1  | operator123 |

## 💰 Pricing Policy

- **Base Rate**: 10 MAD/hour
- **Surcharge**: +50 MAD if parking duration > 2 hours

## 🗂️ Project Structure

```
backend/
├── app/
│   ├── __init__.py          # App factory
│   ├── config.py            # Configuration
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py        # API endpoints
│   ├── models/
│   │   └── models.py        # Database models
│   ├── services/
│   │   └── alpr_service.py  # YOLO + OCR logic
│   └── utils/
│       └── auth.py          # JWT authentication
├── run.py                   # Entry point
├── init_db.py              # Database initialization
├── seed_users.py           # Create test users
└── requirements.txt
```

## 🛠️ Environment Variables

Copy `.env.example` to `.env` and configure:

```env
SECRET_KEY=your-secret-key
DATABASE_URL=mysql+pymysql://root:@localhost:3306/bus_parking
```
