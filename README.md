# EduMentor — AI-Powered DSA Learning Platform

EduMentor combines DSA lessons, a coding workspace, proctored tests and an AI mentor in one place.
Learners study a topic, take an AI-generated quiz, solve problems in the browser, and get told what to study next.

**Stack:** React · Vite · TanStack Query · Tailwind CSS · Flask · SQLAlchemy · Socket.IO · Google Gemini · scikit-learn · Judge0 · TensorFlow.js

### Dashboard
![EduMentor Dashboard](frontend/dashboard/dashboard.png)

## Features

**Learners**
- **Topic lessons** with curated YouTube videos and time tracking per topic
- **AI quizzes** — 5 fresh Gemini-generated questions per topic; 3/5 to pass and earn XP
- **Coding workspace** — CodeMirror editor for Python, C++ and Java; code runs on Judge0 against hidden test cases
- **AI code analysis** — your time complexity vs the best known, an efficiency score and optimization tips
- **AI mentor** — routes each question to a mode (hint, code review, debugging, complexity, study plan) and gives hints in levels before full solutions
- **Proctored tests** — fullscreen, tab-switch and copy/paste detection, webcam face detection (TensorFlow.js BlazeFace) and microphone checks; 3 violations auto-submit
- **Topic mastery** — after a test, a scikit-learn model classifies each topic as Strong, Average or Weak and recommends the next one
- **Analytics** — XP breakdown, quiz pass rate, 30-day submission history, per-topic activity, CSV export
- **Community channels**, **mentor chat** (real time via Socket.IO), **flash notes**, **notifications**, XP and badges

**Admin console**
- Dashboard with platform activity, top learners and recent submissions
- Learner analytics with a per-learner profile (30-day activity, topics, practice, tests)
- Create and edit topics, problems (with a visual test-case editor) and tests; CSV import for topics and problems
- Announcements with read tracking, a mentor inbox, and community moderation
