# Features

## Core Features

### 1. Personalized Learning Path Generation
Create a 1-week study plan tailored to student goals, completed courses, and available time.

- **Input**: Student profile with goals, level, completed courses, and daily hours
- **Output**: 7-day schedule with specific courses and review tasks
- **Optimization**: Prioritizes prerequisite satisfaction and goal alignment

### 2. Course Catalog Management
Manage a catalog of courses with metadata and prerequisites.

- **Catalog Data**: ID, title, level, tags, duration, prerequisites, summary
- **Sample Catalog**: 8 AI/ML courses ranging from beginner to advanced
- **Extensibility**: Easy to add new courses in `backend/data/catalog.json`

### 3. Prerequisite-Aware Scheduling
Automatically respect course prerequisites when building the path.

- Courses are only recommended if their prerequisites are already completed
- Unlocks courses as prerequisites are satisfied through the week
- Prevents unsupported learning sequences

### 4. Goal and Tag-Based Scoring
Rank courses based on alignment with student goals.

- **Focus Tag Matching**: Highest priority (e.g., "ai" and "agents")
- **Goal Alignment**: Secondary scoring (e.g., contains "personalized learning")
- **Level Matching**: Additional boost for curriculum fit
- **Fallback**: Foundational skill courses if no tags match

### 5. Time-Based Scheduling
Allocate courses across 7 days to match student's available hours.

- Daily capacity: Configurable hours per day (0.5 to unlimited)
- Even distribution: Balances work across days
- Filler tasks: Review, practice, projects to fill unused time

### 6. Review and Practice Activities
Fill schedule gaps with reinforcement activities.

- **Task rotation**: Review notes, quizzes, mini-projects, case studies, debugging, teach-back, portfolio updates
- **Each task**: Contextual reason explaining its learning value
- **Hours**: Automatically allocated to fill remaining day capacity

### 7. Progress Summary
Display student progress at a glance.

- Completed courses count
- List of completed course titles
- Upcoming courses to prioritize

### 8. Compressed Catalog View
Show course snapshot relevant to the student's path.

- Summary of all courses with metadata
- Tags, duration, and level for quick filtering
- Enabler for catalog compression (AI agents concept)

## UI Components

### Profile Input Form
```
- Name
- Learning Level (Beginner / Intermediate / Advanced)
- Goals (comma-separated keywords)
- Focus Tags (comma-separated focus areas)
- Completed Courses (comma-separated IDs)
- Hours Per Day (numeric input 0.5–24)
```

### 1-Week Plan View
```
- Day 1 through Day 7 cards
- Per-day items with:
  - Course title
  - Hours allocated
  - Reason for recommendation
- Total hours per day
- Weekly summary (completed, next steps, notes)
```

### Catalog Snapshot
```
- Grid of all courses
- Course card shows: title, summary, level, hours, tags
- Quick visual reference without form submission
```

## Technical Features

### RESTful API
- No authentication (open for demo)
- JSON request/response format
- CORS enabled for local development

### Backend Validation
- Pydantic models ensure data integrity
- Prerequisite checking prevents invalid sequences
- Hour clamping (min 0.5h/day) prevents zero allocations

### Frontend Validation
- Hours per day clamped to safe minimum
- Form submission prevents empty profile
- Graceful error handling and status messages

### Testing
- Unit test for recommendation engine
- Verifies correct day count and hour allocation
- Extensible for future scenarios (e.g., oversubscribe hours, missing prerequisites)

## User Workflows

### Workflow 1: Quick Plan Generation
1. Land on site, see default profile
2. Adjust name and goals
3. Click "Generate 1-Week Path"
4. View 7-day plan with courses and hours

### Workflow 2: Advanced Customization
1. Fill in all profile fields
2. Select beginner/intermediate/advanced level
3. List specific focus tags (e.g., "ai", "agents")
4. Set available hours per day
5. Enter IDs of already-completed courses
6. Generate and review the plan

### Workflow 3: Explore Catalog
1. Scroll through Catalog Snapshot
2. Note course IDs and prerequisites
3. Update profile with focus tags
4. Generate a new path targeting those courses

## Edge Cases Handled

- **Overbooked hours**: Days cap at `available_hours_per_day`; excess fills review tasks
- **Insufficient catalog**: If catalog hours < available time, filler tasks ensure no empty days
- **Circular prerequisites**: Not possible in current schema; could be added to validation
- **No remaining courses**: Review/practice activities fill the remaining days
- **Zero hours**: Backend and frontend clamp to minimum 0.5h/day

## Future Feature Ideas

- **Difficulty sliders**: "Easy start" vs. "Intensive" mode
- **Instructor favorites**: Weighted recommendations from community
- **Time zone support**: Timezone-aware schedule messages
- **Export to calendar**: iCal or Google Calendar integration
- **Social sharing**: Share plans with peers for feedback
- **Progress tracking**: Mark courses complete, reschedule remaining days
- **Adaptive paths**: Rebalance based on actual completion time
