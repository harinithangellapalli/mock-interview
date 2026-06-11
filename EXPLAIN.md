# Project Explanation: AI Adaptive Interview (Hire IQ) Platform

Welcome to the detailed code analysis and architecture overview of the **AI Adaptive Interview** (also branded as **Hire IQ**) platform. This document outlines the system architecture, file structure, API endpoints, security, proctoring mechanisms, AI grading layers, coding playground flow, and administrative interfaces.

---

## 1. System Architecture & Technology Stack

The platform is designed as a full-stack web application leveraging modern lightweight frameworks and client-side APIs:

*   **Frontend**: 
    *   **Core Tech**: Vanilla HTML5, CSS3, and JavaScript (with standard ES6 classes).
    *   **Responsive Styling**: Tailored CSS variables, animated gradients, glassmorphism, responsive grid layouts, and custom-styled elements (like the circular SVG timer).
    *   **Speech Services**: Uses browser-native **Web Speech API** (`webkitSpeechRecognition`) for real-time live transcription (voice-to-text) and **SpeechSynthesis** for text-to-speech (reading questions aloud).
    *   **Audio/Video Capture**: Uses **MediaRecorder API** to record the candidate's responses for server-side processing and storage.
*   **Backend**:
    *   **Core Framework**: **FastAPI** (Python 3.10+) serving RESTful endpoints and WebSockets.
    *   **Task/Workflow Orchestration**: Integrated with **LangGraph** (optional dependency) to orchestrate complex state-based agentic workflows.
    *   **Report Generation**: Powered by **ReportLab** to generate formal PDF report cards for admin review.
*   **Database Layer**:
    *   **Relational Schema (SQLite)**: Handled in `database.py` (`interviews.db`) to manage structured entity constraints (e.g., candidate IDs, OTP logs, sessions).
    *   **Document Database (MongoDB)**: Handled in `mongo_db.py` (`AI_Interview` database) to store unstructured documents (e.g., transcripts, coding rounds, question parameters, caching lists).
*   **Storage & CDN**:
    *   **Cloudinary / Local**: Recording files (such as webm videos) are stored locally as a fallback or uploaded directly to Cloudinary via `cloudinary.uploader.upload_large` to save disk space.

---

## 2. File and Component Breakdown

Here is a map of the primary codebase files and their corresponding responsibilities:

### A. Backend Core Components

1.  **`backend/database.py`**
    *   Initializes the SQLite schema in `interviews.db`.
    *   Creates tables: `candidates`, `interviews`, `answers`, `admins`, and `interview_sessions`.
    *   Implements safe column insertion checking (`add_column_if_not_exists`) to allow schema updates without breaking existing data.
    *   Handles proctoring counters (tab switches, face alerts), behavioral metrics (WPM, filler word count, pauses), and security credentials (OTP hash, expiry).

2.  **`backend/mongo_db.py`**
    *   Establishes connection to MongoDB using `pymongo`.
    *   Configures unique indexing for collections: `candidates`, `interviews`, `answers`, `admins`, `interview_sessions`, and `plans`.

3.  **`backend/ai_client.py`**
    *   Acts as the unified completion layer for LLMs (Large Language Models) with automated resilience fallback.
    *   **Primary Provider**: OpenRouter calling paid models (e.g., `openai/gpt-4o-mini` or `google/gemini-2.0-flash`).
    *   **Fallback Provider**: HuggingFace Inference API (free models like `mistralai/Mistral-7B-Instruct-v0.3`, `google/gemma-2-2b-it`, `microsoft/Phi-3-mini-4k-instruct`).
    *   **Quota Cooldown Strategy**: Detects `402` (Payment Required) or `429` (Rate Limited) errors. Upon detection, it automatically locks out OpenRouter calls and routes all traffic to HuggingFace for 30 minutes (configurable via `QUOTA_COOLDOWN_SECONDS`) before trying the primary paid provider again.
    *   Exposes `chat_completion()` and a non-raising `chat_completion_safe()`.

4.  **`backend/analyze_answer.py`**
    *   grades candidate responses based on a weighted 100-point rubric calibrated against Karat/HireVue standards:
        *   **Content Quality (50%)**: Depth, technical accuracy, examples, STAR structure (Situation, Task, Action, Result).
        *   **Relevance (30%)**: Direct answers vs tangents.
        *   **Time Efficiency (20%)**: Compares time spent versus limit (penalizes over-rambling or extremely brief responses).
    *   **Heuristic Fallback Scoring (Offline Mode)**: If both AI services are down, it switches to rule-based offline scoring (uses word counts and response limits to determine content depth and relevance scores to ensure candidate progress is never blocked).

5.  **`backend/coding_graph.py`**
    *   Controls the interactive live coding interview stage.
    *   Supports dynamic task generation tailored to the candidate's resume or fallback categories (e.g., SQL problems for database engineers, debouncing for frontend developers, sorting/recursion for general software developers).
    *   Uses a `StateGraph` (via **LangGraph**) consisting of two core nodes:
        1.  `prepare_context`: Formats code snapshots, speech explanations, language selections, and prior evaluations into a single compact context payload.
        2.  `coach_candidate`: Prompts the AI evaluator to analyze progress and return checkpoints (scorecard, strengths, risks, next steps) or make final recommendations (Strong Hire, Borderline, No Hire).
    *   Implements intent observation via `observe_coding_intent()`, which analyzes current keystrokes/spoken reasoning to create short, real-time speech prompts (under 24 words) to guide the candidate.

6.  **`backend/uploded.py`** (FastAPI Core Server)
    *   A comprehensive server file (~5,000+ lines) defining the application's REST framework and WebSocket channels.
    *   Maintains in-memory session mappings (`interviews = {}`) synced with the MongoDB database.
    *   Coordinates audio transcription (integrating FFmpeg pipeline extraction), proctoring tracking, sandbox execution, admin auth/OTP flows, session link scheduling, bulk generation, and ReportLab PDF document building.

7.  **`backend/rewrite_questions.py`**
    *   A utility patching script designed to inject adaptive question generation (both AI-based and keyword-driven offline lists) into the main `uploded.py` server file.

---

### B. Frontend Interfaces (`forenten/`)

1.  **`forenten/index.html`**
    *   The candidate portal. Highlights interactive elements including the live camera video track, visual SVG timer indicators, live transcription display box, and progress navigators.
    *   Integrates the Coding Playground consisting of a split view (left side: problem statements, constraints, and test scenarios; right side: code editor, output logger, and AI coach responses).
2.  **`forenten/admin.html`**
    *   The administrator dashboard. Displays key performance indicators, filter options for sessions, bulk actions (Excel imports), decision toggles (Select/Reject status), candidate details (transcripts, proctoring violations, video recordings), and report download prompts.
3.  **`forenten/MediaRecorder.js`**
    *   A helper class managing voice/video stream collection.
    *   Configures speech recognition loops (`webkitSpeechRecognition`), silence timers (detects 10 seconds of no audio and triggers auto-submission), and audio visualizer canvas drawing.

---

## 3. Core Logic & Features in Detail

### 🚨 Proctoring & Integrity Checks
To prevent cheating, the candidate screen monitors user behavior during the interview session:
*   **Tab Switching Detection**: Tracked on the client (`document.addEventListener('visibilitychange')`) and uploaded to `/session/{interview_id}/violation`. Every tab change increases the violation counter.
*   **Face Alerts Detection**: Captures face positioning logs via camera feed verification. If the candidate steps away or a secondary person is spotted, the integrity system increments face alerts.
*   **Behavioral Audits**: The system evaluates:
    *   **Words Per Minute (WPM)**: To analyze speaking pace.
    *   **Pauses & Filler Count**: Checks for frequent hesitation signals (like "um", "ah", "like").
    *   **Keyword Match %**: Assesses how many core technical keywords from the ideal response are utilized.

---

### 💻 The Live Coding Playground
When the candidate enters the coding stage, the playground supports:
*   **Task Profiling**: The system creates a custom prompt based on parsed resume details.
*   **Sandbox Code Runner (`/coding-round/run`)**: Code typed in the browser editor is sent to the FastAPI backend, where it is compiled and executed against test cases. The runner checks standard input and output formats and reports passes/failures back to the candidate interface.
*   **Continuous Feedback (`/coding-round/checkpoint`)**: Candidates can request checkpoint assistance. The coach provides scorecard breakdowns (Communication, Implementation, Logic) and outlines next steps without revealing the complete solution.
*   **Intent Observation**: While the candidate is typing and thinking aloud, the system runs background intent checks. If a candidate drifts away from logic, the interviewer prompts the candidate with conversational hints to keep them moving.

---

### 🛡️ Admin Security, OTP, and Bulk Link Scheduling
Admin controls are secured and built for corporate recruitment workflows:
1.  **OTP Forgot Password Flow**:
    *   Admin requests a password reset. A random numeric OTP is generated and saved to the SQLite `admins` table with an `otp_expiry` timestamp.
    *   The backend triggers an SMTP email containing the code.
    *   Once validated, the password hash is updated.
2.  **Excel Link Creation (`/admin/bulk-create-sessions`)**:
    *   Admins can upload spreadsheets (using `xlsx.full.min.js` on the client) containing candidate rosters.
    *   The backend validates rows and creates individual interview links mapped to the designated job description.
3.  **Report Generation (`/generate-report/{interview_id}`)**:
    *   Builds a clean, multi-page PDF summary highlighting metadata, overall hiring recommendation (e.g., *Strong Hire*, *Hire*), average score, individual question transcripts, proctoring violations, and the polished "Suggested Answer" for questions where the candidate underperformed.

---

## 4. Key API Endpoints Map

### Candidate Flow
| Route | Method | Description |
| :--- | :--- | :--- |
| `/upload-resume` | `POST` | Uploads resume and extracts candidate details. |
| `/start-interview` | `POST` | Begins standard interview session (allocates questions). |
| `/interview/{id}/question/{qid}` | `GET` | Fetches question details (text, difficulty, category). |
| `/upload-answer` | `POST` | Accepts video/audio chunk files for transcript extraction. |
| `/save-answer` | `POST` | Saves final textual answer and triggers AI evaluation. |
| `/save-behavioral-data` | `POST` | Logs WPM, silence gaps, and tab switch counters. |
| `/coding-round/start` | `POST` | Starts a tailored coding scenario. |
| `/coding-round/checkpoint` | `POST` | Submits draft code for coach assessment. |
| `/coding-round/run` | `POST` | Compiles and executes code against test suites. |
| `/coding-round/submit` | `POST` | Finalizes the coding task and returns the evaluation scorecard. |
| `/session/{id}/violation` | `POST` | Logs a proctoring infraction (e.g., window focus loss). |

### Admin Flow
| Route | Method | Description |
| :--- | :--- | :--- |
| `/admin/dashboard-stats` | `GET` | Aggregates application metrics (scores, passing rates). |
| `/admin/sessions` | `GET` | Retrieves lists of active candidate session statuses. |
| `/admin/create-session` | `POST` | Creates a new invitation session link. |
| `/admin/bulk-create-sessions` | `POST` | Batch creates invitations from uploaded JSON/Excel files. |
| `/admin/interview/{link_id}` | `GET` | Displays comprehensive detail for a completed session. |
| `/admin/update-decision` | `POST` | Sets candidate status to `selected` or `rejected`. |
| `/generate-report/{id}` | `GET` | Downloads the generated ReportLab evaluation PDF report. |
| `/admin/verify-otp` | `POST` | Validates admin recovery codes. |

---

## 5. Summary of System Interactions

The following visual diagram illustrates the end-to-end execution flow of the platform:

```mermaid
sequenceDiagram
    autonumber
    actor Admin
    actor Candidate
    participant FE as Frontend (Browser)
    participant BE as Backend Server (FastAPI)
    participant AI as AI Unified Layer (ai_client)
    database DB as Databases (SQLite / Mongo)

    %% Admin Setup
    Admin->>FE: Upload Candidate Spreadsheet (Excel)
    FE->>BE: POST /admin/bulk-create-sessions
    BE->>DB: Save sessions with unique link_ids
    BE-->>Admin: Return invitation links

    %% Interview Lifecycle
    Candidate->>FE: Open Link / Begin Interview
    FE->>BE: POST /start-session-interview
    BE->>DB: Fetch JD & resume context
    BE->>AI: Generate questions (Resume/JD matched)
    AI-->>BE: Questions returned (or Offline fallback)
    BE-->>FE: Return question queue

    %% Active QA Loop
    Note over Candidate, FE: Interactive Question Stage
    FE->>FE: Render camera view & start WebSpeech STT
    FE->>FE: Listen for audio. If 10s silence, auto-advance
    Candidate->>FE: Complete answer (speech to text)
    FE->>BE: POST /save-answer (transcripts + metrics)
    BE->>AI: Evaluate answer (Rubric: Content, Relevance, Time)
    AI-->>BE: Scores & feedback
    BE->>DB: Store results, WPM, and proctoring logs

    %% Coding Round Lifecycle
    Note over Candidate, FE: Live Coding Playground Stage
    FE->>BE: POST /coding-round/start
    BE->>AI: Generate coding problem suited to profile
    AI-->>BE: Task instructions & 7 test cases
    BE-->>FE: Load editor pane & problem criteria
    
    Candidate->>FE: Write code & trigger local execution
    FE->>BE: POST /coding-round/run
    BE->>BE: Execute sandbox test suite
    BE-->>FE: Return run output (pass/fail assertions)

    Candidate->>FE: Ask for checkpoint help
    FE->>BE: POST /coding-round/checkpoint
    BE->>AI: Call state coach evaluation
    AI-->>BE: Checkpoint coach logs (scorecard, next steps)
    BE-->>FE: Update sidebar feedback box

    Candidate->>FE: Submit coding challenge
    FE->>BE: POST /coding-round/submit (final)
    BE->>DB: Persist final candidate scores & complete round

    %% Admin Final Report
    Admin->>FE: Open Admin Panel Dashboard
    FE->>BE: GET /admin/interview/{link_id}
    BE->>DB: Gather transcripts, recordings, violations & scorecard
    BE-->>FE: Render review dashboard
    Admin->>FE: Download PDF Report
    FE->>BE: GET /generate-report/{interview_id}
    BE->>BE: Build PDF with ReportLab template
    BE-->>Admin: Download Interview_Report.pdf
```
