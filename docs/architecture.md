# Architecture

## Overview
Learning Path Recommender is a full-stack AI-powered educational agent that generates personalized 1-week learning paths by analyzing course catalogs and student progress.

## System Components

### Backend (FastAPI)
- **Framework**: FastAPI with Uvicorn
- **Port**: 8000
- **Key Modules**:
  - `models.py` — Pydantic data models for courses, profiles, and recommendations
  - `data_loader.py` — Load catalog and progress from JSON files
  - `recommender.py` — Core path-building algorithm
  - `main.py` — REST API endpoints

### Frontend (React + Vite)
- **Framework**: React 18 with Vite
- **Port**: 5173
- **Key Features**:
  - Profile form inputs (name, level, goals, focus tags, completed courses, hours/day)
  - Submit to backend API
  - Display 7-day plan with daily tasks and hours

### Data Layer
- **Format**: JSON
- `backend/data/catalog.json` — 8 sample AI/ML courses with prerequisites
- `backend/data/progress.json` — Sample student profiles for reference

## API Specification

### Endpoints

#### GET /api/health
Health check.

**Response**:
```json
{"status": "ok"}
```

#### GET /api/catalog
Retrieve all available courses.

**Response**:
```json
{
  "courses": [
    {
      "id": "py-basics",
      "title": "Python Fundamentals",
      "level": "beginner",
      "tags": ["python", "basics"],
      "duration_hours": 3.0,
      "prerequisites": [],
      "summary": "Syntax, data types, and control flow..."
    }
  ]
}
```

#### POST /api/recommendations
Generate a personalized 1-week learning path.

**Request Body**:
```json
{
  "profile": {
    "name": "Learner Name",
    "level": "intermediate",
    "goals": ["ai agents", "personalized learning"],
    "completed_courses": ["py-basics"],
    "available_hours_per_day": 1.5,
    "focus_tags": ["ai", "agents"]
  },
  "days": 7
}
```

**Response**:
```json
{
  "recommendation": {
    "days": 7,
    "total_hours": 10.5,
    "plan": [
      {
        "day": 1,
        "items": [
          {
            "course_id": "prompt-engineering",
            "title": "Prompt Engineering Studio",
            "hours": 1.5,
            "reason": "matches your focus tags, aligned with goals"
          }
        ],
        "total_hours": 1.5
      }
    ],
    "compressed_catalog": [...],
    "progress_summary": {
      "student": "Learner Name",
      "completed_count": 1,
      "completed_titles": ["Python Fundamentals"],
      "remaining_titles": [...]
    },
    "notes": [...]
  }
}
```

## Data Flow

1. **User Input** → Frontend form captures profile
2. **API Call** → POST to `/api/recommendations` with profile and 7-day intent
3. **Backend Processing**:
   - Load course catalog from JSON
   - Score courses by prerequisites, goals, and focus tags
   - Allocate courses to days to balance daily hours
   - Fill remaining time with review/practice tasks if needed
4. **Response** → Return plan with daily items, totals, and metadata
5. **UI Render** → Display 7-day grid with tasks and hours

## Scoring Algorithm

Each course receives a score based on:
- **Prerequisites satisfied**: Only eligible courses are considered
- **Focus tags match**: +2.0 points if course tags match student's focus tags
- **Goal alignment**: +1.5 points if course tags appear in student's goals
- **Level match**: +1.0 point if course level matches student's level
- **Base score**: 1.0 (foundational value)

Courses are sorted by score descending and allocated day-by-day to fill the 7-day schedule evenly.

## File Structure
```
.
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── data_loader.py
│   │   └── recommender.py
│   ├── data/
│   │   ├── catalog.json
│   │   └── progress.json
│   ├── tests/
│   │   └── test_recommender.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── styles.css
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── docs/
│   ├── architecture.md
│   ├── features.md
│   └── methodology.md
└── README.md
```

## Future Enhancements
- Database persistence for user profiles
- Multi-user support with authentication
- Advanced filtering (instructor reviews, difficulty ratings)
- Dynamic prerequisite chains
- Progress tracking and adaptive rescheduling
