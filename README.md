# 🧘 ZenFlow — Yoga & Wellness Platform

A full-featured yoga learning platform built with **Flask + SQLite**.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 Auth | Register, login, logout with hashed passwords |
| 📚 Courses | 6 yoga courses with lessons, filters by level/category |
| 🧘 Pose Library | 12+ poses with Sanskrit names & benefits |
| 📈 Progress Tracking | Per-course progress bars, session history, bar charts |
| 📖 Mindful Journal | Daily mood + reflection logs |
| 🌙 Meditation Timer | Ring timer with breathing guide & ambient modes |
| 🏆 Achievements | Auto-earned badges for milestones |
| ✨ Suggestions | Recommended courses based on enrollment |

---

## 🚀 Quick Start

```bash
# 1. Navigate to folder
cd yoga_app

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python app.py
```

Open **http://localhost:5000** in your browser.

The database and all seed data are created automatically on first run.

---

## 📁 Project Structure

```
yoga_app/
├── app.py                  # Main Flask app + models + routes
├── requirements.txt
├── yoga.db                 # SQLite DB (auto-created)
└── templates/
    ├── base.html           # Sidebar layout
    ├── index.html          # Landing page
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── courses.html
    ├── course_detail.html
    ├── lesson.html         # Lesson player with mood logger
    ├── progress.html       # Charts & achievements
    ├── poses.html          # Pose library
    ├── journal.html        # Mood journal
    └── meditation.html     # Animated timer
```

---

## 🗄️ Database Schema

- **User** — profile, total_minutes, streak, avatar_color
- **Course** — title, level, category, duration, icon, color
- **Lesson** — belongs to course, order, duration
- **Pose** — name, Sanskrit, benefits, difficulty, category
- **LessonPose** — links poses to lessons with hold duration
- **Enrollment** — user ↔ course with progress tracking
- **PracticeSession** — completed lessons with mood before/after
- **JournalEntry** — daily reflections with mood rating
- **Achievement** — earned badges with timestamps

---

## 💡 Suggested Future Features

- Booking live instructor sessions
- Community feed / social sharing
- Personalized AI-generated practice plans
- Apple Health / Google Fit integration
- Offline PWA support
