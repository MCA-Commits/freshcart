# 🥬 FreshCart – User Authentication & Profile Module

MERN stack + a Python (Flask) validation microservice.

| Part | Tech | Port |
|------|------|------|
| `client/` | React 18 + Vite + React Router + Axios | 5173 |
| `server/` | Node, Express, MongoDB (Mongoose), JWT, bcrypt | 5000 |
| `validation-service/` | Python Flask – password strength & address validation | 8000 |

## Features
- Registration & login (bcrypt-hashed passwords, JWT)
- Logout (token is blacklisted server-side until it expires)
- Protected routes on the API (`Authorization: Bearer <token>`) and in React
- Profile view/edit (name, mobile; email is read-only)
- Address book: add, edit, delete, set default (pincode/mobile validated by Python)
- Password management: change password, forgot / reset password, live strength meter (Python)

## Run it (3 terminals, MongoDB must be running locally)

```bash
# 1. Python service
cd validation-service
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py

# 2. API
cd server
npm install
# .env already created from .env.example – change JWT_SECRET
npm run dev

# 3. React app
cd client
npm install
npm run dev
```
Open http://localhost:5173

If the Python service is stopped, the API falls back to simpler built-in checks, so nothing breaks.

## API reference

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| POST | `/api/auth/register` | – | Create account, returns `{token, user}` |
| POST | `/api/auth/login` | – | Log in, returns `{token, user}` |
| POST | `/api/auth/logout` | ✔ | Invalidate current token |
| POST | `/api/auth/password-strength` | – | Strength score from Python |
| POST | `/api/auth/forgot-password` | – | Create reset link (logged in server console; also returned in dev mode) |
| POST | `/api/auth/reset-password/:token` | – | Set new password |
| GET | `/api/users/me` | ✔ | Current user |
| PUT | `/api/users/me` | ✔ | Update name / phone |
| PUT | `/api/users/change-password` | ✔ | Change password, returns fresh token |
| GET | `/api/users/me/addresses` | ✔ | List addresses |
| POST | `/api/users/me/addresses` | ✔ | Add address |
| PUT | `/api/users/me/addresses/:id` | ✔ | Edit address |
| PATCH | `/api/users/me/addresses/:id/default` | ✔ | Set default |
| DELETE | `/api/users/me/addresses/:id` | ✔ | Delete address |

## Folder structure
```
freshcart/
├── client/               React app (pages, AuthContext, protected routes)
├── server/src/
│   ├── models/           User (with embedded addresses), TokenBlacklist
│   ├── routes/           auth.js, user.js, address.js
│   ├── middleware/       auth (JWT check), error handler
│   └── utils/            pyService (calls Python), validators
└── validation-service/   Flask app
```

## Before production
- Use a long random `JWT_SECRET`; set `NODE_ENV=production` (hides the dev reset link).
- Wire the forgot-password flow to a real email provider (Nodemailer, SendGrid, etc.).
- Serve over HTTPS.
