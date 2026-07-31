# Agentic Skill Intelligence Platform

A full-stack application that uses agentic AI concepts to analyze user skills, recommend career actions, and generate personalized learning pathways.

## 📋 Table of Contents
- [Overview](#overview)
- [Agentic AI Value](#agentic-ai-value)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup](#setup)
- [Backend API Endpoints](#backend-api-endpoints)
- [Environment Variables](#environment-variables)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

The Agentic Skill Intelligence Platform is designed to help users discover skill gaps, receive actionable career guidance, and follow personalized development plans. It combines a React frontend, Node.js/Express backend, and MongoDB to deliver an intelligent career support experience.

This project focuses on agentic AI by enabling the system to behave like a proactive assistant: it interprets user inputs, assesses skill profiles, proposes next steps, and helps users stay on course toward career growth.

---

## 🤖 Agentic AI Value

Agentic AI in this project means the platform:
- Understands user skill strength and weakness patterns
- Generates targeted recommendations for training, upskilling, and career moves
- Maintains an adaptive view of progress over time
- Acts as a supportive agent rather than a passive survey tool

The application is designed to support user decisions with context-aware analysis and to drive meaningful action through tailored learning paths.

---

## 🧠 AI-Driven Career Recommendations

This platform uses agentic AI principles to turn user inputs into practical career guidance. It analyzes a user’s current skill profile, identifies gaps, and produces recommendations such as:
- next learning topics or certifications,
- targeted upskilling actions,
- career transition suggestions,
- progress milestones to stay on track.

The system is built to behave like an intelligent career coach: it does more than present data, it suggests the next steps and helps users move toward their goals.

---

## ✨ Features

### Authentication & Security
- User registration and login flows
- JWT-based authentication for protected routes
- Password recovery with OTP verification
- OAuth sign-in support for Google and GitHub
- Secure session handling with Passport.js

### Skill Analysis & Career Support
- Skill assessment questionnaires covering technical and healthcare skills
- Gap analysis to reveal development opportunities
- Career-focused recommendations and learning path suggestions
- PDF report generation for skill summaries and progress tracking

### User Experience
- Responsive React UI with Tailwind CSS
- Clean dashboards and progress visualizations
- Reusable components for consistency
- Interactive landing pages and modern navigation

---

## 🛠 Tech Stack

### Backend
- Node.js
- Express.js
- MongoDB Atlas
- Passport.js
- JWT
- Nodemailer
- Multer

### Frontend
- React
- Tailwind CSS
- Zustand
- React Router
- Axios
- React Hot Toast
- Three.js / React Three Fiber
- GSAP

---

## 📁 Project Structure

```
Agentic_Skill_Intelligence_Platform/
├── backend/
│   ├── config/                # Passport and authentication setup
│   ├── controllers/           # API business logic
│   ├── models/                # Mongoose schemas
│   ├── routes/                # Express routes
│   ├── server.js              # Backend entry point
│   └── package.json
├── frontend/
│   ├── public/                # Static HTML and assets
│   ├── src/
│   │   ├── api/               # Axios API client
│   │   ├── components/        # Shared UI components
│   │   ├── pages/             # App pages
│   │   ├── store/             # Zustand state
│   │   ├── lib/               # Utilities
│   │   ├── landing/           # Landing page components
│   │   ├── App.js             # App shell
│   │   └── index.js           # React bootstrap
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── package.json
├── model/                     # FastAPI-based skill intelligence service
│   ├── main.py                # Chat endpoint FastAPI app
│   ├── chats.py               # Agentic chat workflow and tools
│   ├── model1/                # Career gap analysis FastAPI app
│   │   ├── main.py
│   │   ├── services.py
│   │   ├── models.py
│   │   └── career_gap_service.py
├── SETUP_GUIDE.md
├── AUTH_SYSTEM_STATUS.md
├── OAUTH_SETUP_GUIDE.md
└── README.md
```

---

## 🚀 Setup

### Prerequisites
- Node.js v14 or higher
- npm or yarn
- Python 3.10+
- MongoDB Atlas account
- Gmail account or SMTP credentials for email notifications
- Optional: Groq and SerpAPI API keys for the FastAPI model services

### 1. Clone the repository
```bash
git clone <repository-url>
cd Agentic_Skill_Intelligence_Platform
```

### 2. Backend setup
```bash
cd backend
npm install
```

Create a `.env` file in the `backend` folder with values for:
```env
PORT=5001
MONGODB_URI=your_mongodb_connection_string
JWT_SECRET=your_jwt_secret
EMAIL_USER=your_email@gmail.com
EMAIL_PASS=your_email_password_or_app_password
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GITHUB_CLIENT_ID=your_github_client_id
GITHUB_CLIENT_SECRET=your_github_client_secret
```

Start the backend server:
```bash
npm start
```

### 3. Frontend setup
```bash
cd ../frontend
npm install
npm start
```

Open the app at:
- `http://localhost:3000`

If the backend is running correctly, the frontend will connect to the API and allow authentication, skill analysis, and report generation.

### 4. FastAPI model service setup
```bash
cd ../model
pip install -r resuirement.txt
```

Run the chat API:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Run the career gap analysis API:
```bash
cd model1
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

Useful endpoints:
- `POST /chat` for the agentic chat assistant
- `POST /analyze-career-gap` for career gap analysis
- `POST /predict` for resume-based skill extraction

---

## 🔌 Backend API Endpoints

### Authentication Routes

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/signup` | Create a new user |
| POST | `/api/auth/login` | Login and receive JWT |
| POST | `/api/auth/forgot-password` | Request OTP for password reset |
| POST | `/api/auth/verify-otp` | Verify OTP code |
| POST | `/api/auth/reset-password` | Reset the user password |
| GET | `/api/auth/profile` | Retrieve current user profile |

### Skill and Analysis Routes

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/analysis` | Submit assessment data |
| GET | `/api/analysis` | Get user analysis history |
| GET | `/api/analysis/:id` | Get a specific analysis record |

### PDF Routes

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/pdf/generate` | Generate a PDF report |

---

## 🌟 Environment Variables

Set these variables in `backend/.env`:
- `PORT`
- `MONGODB_URI`
- `JWT_SECRET`
- `EMAIL_USER`
- `EMAIL_PASS`
- `GOOGLE_CLIENT_ID`
- `GOOGLE_CLIENT_SECRET`
- `GITHUB_CLIENT_ID`
- `GITHUB_CLIENT_SECRET`

---

## ⚠️ Troubleshooting

- If the frontend cannot connect to the API, confirm backend is running at `http://localhost:5001`
- Verify MongoDB URI and credentials if the backend fails to connect
- Check OAuth credentials and redirect URIs if social login does not work
- Use browser DevTools and server logs to inspect network requests

---

## 📌 Notes

This project is built to illustrate how agentic AI can be used in a career development system: the platform is not only informative, but it also helps users take action through guided learning and skill improvement strategies.

### Skill Analysis Routes

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/analysis/create` | Create new analysis |
| GET | `/api/analysis` | Get user analyses (Protected) |
| GET | `/api/analysis/:id` | Get analysis details (Protected) |
| PUT | `/api/analysis/:id` | Update analysis (Protected) |
| DELETE | `/api/analysis/:id` | Delete analysis (Protected) |

### PDF Routes

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/pdf/generate` | Generate analysis PDF report (Protected) |

---

## 🔐 Environment Variables

### Backend (.env)

```env
# Server Configuration
PORT=5001

# Database
MONGODB_URI=mongodb+srv://user:password@cluster.mongodb.net/dbname

# Authentication
JWT_SECRET=your_secret_key_here

# Email Configuration (Gmail)
EMAIL_USER=your_email@gmail.com
EMAIL_PASS=your_app_password

# OAuth Configuration (Optional)
GOOGLE_CLIENT_ID=your_client_id
GOOGLE_CLIENT_SECRET=your_client_secret
GITHUB_CLIENT_ID=your_client_id
GITHUB_CLIENT_SECRET=your_client_secret
```

**Gmail App Password Setup:**
1. Enable 2-Factor Authentication on your Gmail account
2. Visit [Google App Passwords](https://myaccount.google.com/apppasswords)
3. Select "Mail" and "Windows Computer"
4. Copy the generated password and use it as `EMAIL_PASS`

---

## 🔧 Available Scripts

### Backend
```bash
npm start      # Run production server
npm run dev    # Run with nodemon for development
```

### Frontend
```bash
npm start      # Start development server
npm run build  # Create production build
npm test       # Run tests
```

---

## 🐛 Troubleshooting

### MongoDB Connection Issues
- Verify MongoDB Atlas connection string is correct
- Ensure your IP address is whitelisted in MongoDB Atlas
- Check that credentials are valid

### Email Not Sending
- Verify Gmail app password is correct (not your main password)
- Check that 2FA is enabled on Gmail account
- Ensure `EMAIL_USER` and `EMAIL_PASS` are set in `.env`

### Authentication Failures
- Clear browser cookies and local storage
- Restart the backend server
- Check JWT_SECRET consistency between frontend and backend

### OAuth Issues
- Verify OAuth credentials in `.env`
- Ensure redirect URLs match in OAuth provider settings
- Check browser console for specific error messages

---

## 📚 Additional Resources

- [Setup Guide](SETUP_GUIDE.md) - Detailed setup instructions
- [Authentication System Status](AUTH_SYSTEM_STATUS.md) - Auth implementation details
- [OAuth Setup Guide](OAUTH_SETUP_GUIDE.md) - OAuth configuration
- [Authentication Debug Guide](AUTHENTICATION_DEBUG_GUIDE.md) - Debugging authentication issues

---

## 📝 License

This project is private and confidential.

---

## 👥 Support

For issues, questions, or contributions, please refer to the documentation files or contact the development team.