# AI Mock Interview Platform

An advanced AI-powered mock interview platform designed to conduct technical interviews, generate dynamic questions, evaluate candidate responses, and provide detailed analytical feedback. Built with a scalable multi-tenant architecture.

## 🚀 Features

### For Candidates
* **AI-Driven Interviews**: Real-time adaptive interviewing powered by Gemini AI.
* **Audio & Video Support**: Candidates can speak their answers directly.
* **Proctoring**: Window blur detection and active tab monitoring to ensure interview integrity.
* **Instant Feedback**: Immediate scoring and suggestions upon interview completion.

### For Company Admins (Tenants)
* **Custom Interview Creation**: Create interviews tailored to specific job roles and experience levels.
* **Candidate Management**: Track qualified, rejected, and deactivated candidates.
* **Analytics Dashboard**: View aggregate completion metrics and live sessions.
* **Profile Settings**: Secure password reset functionality and company details configuration.

### For Master Admins (Platform Owners)
* **Tenant Management**: Create, suspend, or delete company admin accounts.
* **Plan Configurator**: Dynamically manage subscription plans (Free Trial, Standard, Advanced), pricing, and duration.
* **Impersonation**: Temporarily login as a company admin to troubleshoot without requiring credentials.
* **System Health Monitor**: Real-time uptime, database latency, and AI provider status tracking.
* **Revenue Dashboard**: Track incoming subscription payments and conversion rates.
* **Audit Trail**: Immutable logging of all critical platform changes.

## 🏗️ Architecture

The application uses a separated frontend-backend architecture.

* **Frontend**: Vanilla JavaScript and HTML5/CSS3. It uses a clean, glassmorphism UI theme. The primary interfaces are `index.html` (for candidates) and `admin.html` (for both Master and Tenant Admins).
* **Backend**: FastAPI (Python 3) handling REST API requests and WebSocket connections for live interview proctoring.
* **Database**: MongoDB for scalable document storage (candidates, interviews, admins, plans, audit logs).
* **AI Integration**: Google GenAI (`gemini-1.5-flash` / `gemini-pro`) for intelligent question generation and response evaluation.

## ⚙️ Installation & Setup

### Prerequisites
* Python 3.10+
* MongoDB Database (Local or Atlas)
* Google Gemini API Key
* Node.js (Optional, for frontend tooling if added later)

### Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure your environment variables in a `.env` file in the `backend` directory:
   ```env
   MONGO_URI=mongodb://localhost:27017/
   GEMINI_API_KEY=your_gemini_api_key_here
   SECRET_KEY=your_jwt_secret_key
   ADMIN_USERNAME=admin
   ADMIN_PASSWORD=admin
   ```
4. Start the FastAPI server:
   ```bash
   python -m uvicorn uploded:app --reload --port 8000
   ```

### Frontend Setup
The frontend is composed of static HTML/JS/CSS files located in the `forenten` directory.
1. Serve the frontend using any static file server, for example:
   ```bash
   cd forenten
   python -m http.server 3000
   ```
2. Open your browser and navigate to `http://localhost:3000/admin.html` for the Admin Console or `index.html` for the Candidate Interface.

*(Note: In production, ensure CORS is correctly configured in the FastAPI backend to accept requests from the frontend origin.)*

## 📸 Screenshots

*(Add screenshots of the Master Admin Dashboard and Candidate Interview Interface here)*

---
*Built with FastAPI, MongoDB, and Gemini AI.*
