# Learning Path Recommender

> AI-powered educational agent that generates personalized 1-week learning paths by compressing course catalogs and student progress.

**Difficulty**: Intermediate | **Duration**: 1-week sprint | **Focus**: AI Agents

---

## Quick Links
- [**Architecture**](docs/architecture.md) — System design, API, data flow
- [**Features**](docs/features.md) — Core capabilities, UI components, workflows
- [**Methodology**](docs/methodology.md) — Path generation algorithm, scoring, validation

---

## Features
- ✅ **AI-powered path generation**: Personalized 1-week study plans using goal + tag scoring
- ✅ **Prerequisite-aware scheduling**: Respects course dependencies automatically
- ✅ **Review & practice activities**: Filler tasks (quizzes, mini-projects, case studies) ensure no empty days
- ✅ **Focus tag matching**: Prioritize courses aligned with student goals and interests
- ✅ **Daily/hourly precision**: Allocate courses to fit available study time
- ✅ **Catalog compression**: AI agents efficiently filter catalog for relevance
- React frontend with profile inputs and a 1-week schedule view
- Sample catalog and student progress data
- Prerequisite-aware path planning with balanced daily allocation

## Tech Stack

- Backend: FastAPI + Pydantic
- Frontend: React + Vite
- Data: JSON (extensible to PostgreSQL)
- Testing: pytest

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 16+
- PowerShell (Windows) or bash (macOS/Linux)

### Backend Setup
1. Create a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r backend\requirements.txt
   ```
3. Run the API:
   ```powershell
   uvicorn backend.app.main:app --reload --port 8000
   ```
   API available at http://localhost:8000
   OpenAPI docs at http://localhost:8000/docs

### Frontend Setup
1. Install dependencies:
   ```powershell
   cd frontend
   npm install
   ```
2. Run the dev server:
   ```powershell
   npm run dev
   ```
   Frontend available at http://localhost:5173

## Usage

### Generating a 1-Week Path

1. **Open the app** at http://localhost:5173
2. **Fill in your profile**:
   - Name
   - Learning level (Beginner / Intermediate / Advanced)
   - Goals (comma-separated, e.g., "ai agents, personalized learning")
   - Focus tags (comma-separated, e.g., "ai, agents")
   - Completed courses (IDs, e.g., "py-basics")
   - Available hours per day (e.g., 1.5)
3. **Click "Generate 1-Week Path"**
4. **Review your plan**:
   - 7-day schedule with daily tasks
   - Hourly allocation per day
   - Reasons for each recommendation
   - Progress summary
   - Catalog snapshot

### Example Profile
```
Name: Alice
Level: Intermediate
Goals: ai agents, personalized learning
Focus Tags: ai, agents
Completed Courses: py-basics
Available Hours/Day: 1.5
```

**Expected Output**: 7-day path starting with Prompt Engineering (high tag match), followed by AI Agents Essentials, then review/practice tasks.

## API Reference

See [Architecture](docs/architecture.md#api-specification) for full endpoint documentation.

### Quick Examples

**Health check**:
```bash
curl http://localhost:8000/api/health
```

**Get catalog**:
```bash
curl http://localhost:8000/api/catalog
```

**Generate recommendation**:
```bash
curl -X POST http://localhost:8000/api/recommendations \
  -H "Content-Type: application/json" \
  -d '{
    "profile": {
      "name": "Alice",
      "level": "intermediate",
      "goals": ["ai agents"],
      "completed_courses": ["py-basics"],
      "available_hours_per_day": 1.5,
      "focus_tags": ["ai", "agents"]
    },
    "days": 7
  }'
```

## Testing

Run the test suite:
```powershell
pytest backend\tests
```

Sample test output:
```
============================= test session starts =============================
collected 1 item
backend\tests\test_recommender.py .                                      [100%]
============================= 1 passed in 0.48s ==============================
```

## Project Structure

```
LearningPathRecommender/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI routes
│   │   ├── models.py            # Pydantic models
│   │   ├── data_loader.py       # JSON data loading
│   │   └── recommender.py       # Path generation logic
│   ├── data/
│   │   ├── catalog.json         # 8 sample AI/ML courses
│   │   └── progress.json        # Example student profiles
│   ├── tests/
│   │   └── test_recommender.py  # Unit tests
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Main React component
│   │   ├── main.jsx             # Entry point
│   │   └── styles.css           # Styling
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── docs/
│   ├── architecture.md          # System design
│   ├── features.md              # Feature list
│   └── methodology.md           # Algorithm & design decisions
└── README.md
```

## Sample Course Catalog

The app includes 8 AI/ML courses:
1. **Python Fundamentals** (3h, beginner)
2. **Data Structures for ML** (4h, intermediate, requires Python)
3. **Machine Learning Foundations** (5h, intermediate, requires Python)
4. **Prompt Engineering Studio** (3.5h, intermediate)
5. **AI Agents Essentials** (5.5h, intermediate, requires Prompts)
6. **RAG for Learning Catalogs** (4h, intermediate, requires Prompts)
7. **Evaluation and Guardrails** (3h, intermediate, requires Agents)
8. **Learning Path Capstone** (4h, intermediate, requires Agents + Evaluation)

See [backend/data/catalog.json](backend/data/catalog.json) to add or modify courses.

## Algorithm Overview

The path generator uses a **scoring-and-scheduling** approach:

1. **Score courses** based on:
   - Focus tag matches (+2.0)
   - Goal alignment (+1.5)
   - Level fit (+1.0)
   - Prerequisites satisfied

2. **Allocate to days** by:
   - Iterating day-by-day
   - Selecting highest-scoring eligible course
   - Filling to available daily hours
   - Unlocking courses as prerequisites are met

3. **Fill gaps** with filler tasks:
   - Review notes, quizzes, mini-projects, case studies, debugging, teach-back, portfolio work

For details, see [Methodology](docs/methodology.md).

## Common Issues

### Issue: No courses showing in the 7-day plan
**Solutions**:
- Verify `available_hours_per_day` is at least 0.5
- Check that at least one course has no unsatisfied prerequisites
- Ensure `completed_courses` IDs match those in the catalog

### Issue: Backend/Frontend won't start
**Solutions**:
- For backend: Verify venv is activated and FastAPI/Uvicorn installed
- For frontend: Ensure Node.js installed (`node -v`) and `npm install` completed
- Check ports 8000 and 5173 are not in use

### Issue: CORS errors when calling API
**Solution**: Frontend must run on `http://localhost:5173` (hardcoded in backend config)

## Contributing

1. Add new courses to [backend/data/catalog.json](backend/data/catalog.json)
2. Extend scoring logic in [backend/app/recommender.py](backend/app/recommender.py)
3. Update tests in [backend/tests/test_recommender.py](backend/tests/test_recommender.py)
4. Submit PR with feature branch

## Future Roadmap

- [ ] Multi-week/month paths with adaptive pacing
- [ ] User authentication and progress persistence
- [ ] Database backend (PostgreSQL)
- [ ] Advanced filtering (instructor ratings, difficulty sliders)
- [ ] Schedule export (iCal, Google Calendar)
- [ ] Progress tracking and adaptive rescheduling
- [ ] Learning analytics dashboard
- [ ] Integration with LMS platforms (Canvas, Blackboard, Moodle)

## License

MIT

## Contact

For questions or feedback, open an issue or contact the development team.

---

**Happy learning! 🚀**
