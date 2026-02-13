# Methodology

## Path Generation Algorithm

The Learning Path Recommender uses a **scoring-and-scheduling** approach to generate personalized 1-week learning paths.

### Phase 1: Course Scoring

Each uncompleted course receives a composite score based on alignment with the student profile:

```
score = base_score
  + (focus_tag_bonus if tags overlap with profile.focus_tags)
  + (goal_bonus if tags appear in profile.goals)
  + (level_bonus if course.level == profile.level)
```

**Scoring Details**:
- **Base Score**: 1.0 (all courses start here)
- **Focus Tag Match**: +2.0 (highest priority)
- **Goal Alignment**: +1.5 (medium priority)
- **Level Match**: +1.0 (lower priority)

**Rationale**: Focus tags directly address what the student wants to learn; goals show intent; level ensures appropriate challenge.

### Phase 2: Prerequisite Filtering

A course is only eligible for scheduling if:
1. It has not been completed (`course.id not in profile.completed_courses`)
2. All prerequisites are satisfied or already completed

**Tracking**: Maintain an `unlocked` set that grows as courses are completed.

**Rationale**: Prevents invalid learning sequences and ensures foundational knowledge before advanced topics.

### Phase 3: Daily Allocation

For each of the 7 days:
1. Iterate through scored courses (sorted by score descending)
2. Find the highest-scoring eligible course that still has remaining hours
3. Allocate chunk of hours (min of: available daily capacity, course remaining hours, total remaining hours)
4. Move to next course or filler task when current course is complete
5. Mark course as unlocked so dependent courses become available

**Balancing**: By iterating day-by-day and selecting the highest-scoring eligible course each time, the algorithm naturally spreads high-value work across the week.

### Phase 4: Filler Task Allocation

If catalog hours are exhausted before the 7-day schedule is full:
1. Assign review/practice tasks to fill remaining daily capacity
2. Rotate task types to maintain variety:
   - Review notes
   - Practice quiz
   - Mini-project
   - Case study
   - Debug session
   - Teach-back
   - Portfolio update

**Rationale**: Ensures no empty days; reinforces learning through diverse activities; prevents monotony in longer schedules.

### Algorithm Pseudocode

```python
def build_path(courses, profile, days=7):
    # Phase 1: Score all incomplete courses
    scored = []
    remaining_hours = {}
    for course in courses:
        if course.id not in profile.completed_courses:
            score = score_course(course, profile)
            scored.append((score, course))
            remaining_hours[course.id] = course.duration_hours
    
    # Sort by score descending
    scored.sort(reverse=True, key=lambda x: x[0])
    
    # Phase 2 & 3: Allocate courses day-by-day
    plan = [DailyPlan(day=d) for d in range(1, days+1)]
    per_day = profile.available_hours_per_day
    remaining_total = per_day * days
    unlocked = set(profile.completed_courses)
    
    for daily in plan:
        while daily.total_hours < per_day and remaining_total > 0:
            # Find highest-scoring eligible course
            eligible = [c for _, c in scored 
                       if remaining_hours[c.id] > 0 
                       and prerequisites_satisfied(c, unlocked)]
            
            if not eligible:
                break
            
            course = eligible[0]
            chunk = min(per_day - daily.total_hours, 
                       remaining_hours[course.id], 
                       remaining_total)
            
            daily.items.append(DailyPlanItem(course, chunk))
            daily.total_hours += chunk
            remaining_hours[course.id] -= chunk
            remaining_total -= chunk
            
            if remaining_hours[course.id] <= 0:
                unlocked.add(course.id)
    
    # Phase 4: Fill remaining time with filler tasks
    filler_tasks = [
        "Review notes",
        "Practice quiz",
        "Mini-project",
        "Case study",
        "Debug session",
        "Teach-back",
        "Portfolio update"
    ]
    filler_index = 0
    
    for daily in plan:
        if remaining_total <= 0:
            break
        available = per_day - daily.total_hours
        if available > 0:
            title = filler_tasks[filler_index % len(filler_tasks)]
            filler_index += 1
            daily.items.append(DailyPlanItem(title, available))
            remaining_total -= available
    
    return plan
```

## Design Decisions

### 1. Day-by-Day Iteration (Not Course-by-Course)
**Why**: Distributes high-scoring courses across the week evenly. A course-first approach might front-load early days.

**Example**: 
- Course-first: All "agent" courses on Day 1-2, fundamentals on Day 3-7
- Day-first: Mix agent + fundamental each day for balanced learning

### 2. Greedy Selection (Not Optimization)
**Why**: Simple, fast, and good enough for small catalogs. Full optimization (e.g., constraint programming) is overkill for a learning context.

**Trade-off**: May not find the absolute optimal allocation, but guarantees a valid, balanced path.

### 3. Prerequisite Respecting
**Why**: Prevents learners from tackling courses they aren't ready for. Maintains structural integrity.

**Example**: "RAG for Learning Catalogs" requires "Prompt Engineering Studio" first.

### 4. Filler Task Rotation
**Why**: Provides realistic spacing and variety. Real learning isn't all course-work; practice, review, and projects are essential.

**Example**: After completing courses by Day 5, Days 6-7 include mini-projects and portfolio work.

### 5. Fixed 1-Week Duration
**Why**: Simplifies UX and focuses the tool on short sprints. Longer durations require different pacing strategies.

**Future**: Can extend to 2-week, 1-month modes with adjusted filler patterns and pacing.

## Scoring Deep Dive

### Focus Tag Matching
```python
if course.tags & profile.focus_tags:
    score += 2.0
```
Intersection of tags. Direct match for "ai" and "agents".

**Strength**: Highly aligned with learner intent.
**Weakness**: Ignores courses that are prerequisites but don't match tags.

### Goal Alignment
```python
goal_text = " ".join(profile.goals).lower()
if any(tag in goal_text for tag in course.tags):
    score += 1.5
```
Loose text matching. "agents" in "ai agents" → match.

**Strength**: Flexible, captures goal context.
**Weakness**: Substring matching can be imprecise (e.g., "mail" in "email").

### Level Matching
```python
if course.level == profile.level:
    score += 1.0
```
Exact level match.

**Strength**: Ensures curriculum fit.
**Weakness**: May be overly strict (intermediate learner might benefit from beginner review).

## Validation and Edge Cases

### Clamping
- **Daily hours**: Min 0.5h (prevents zero allocation)
- **Duration**: Always 7 days (simplified scope)

### Circular Dependencies
- **Current**: Not possible in DAG structure
- **Future**: Could add validation with topological sort

### Insufficient Catalog
- **Scenario**: Catalog hours < (available_hours_per_day × 7)
- **Solution**: Filler tasks ensure no empty days

### No Eligible Courses
- **Scenario**: All non-completed courses have unsatisfied prerequisites
- **Solution**: Filler tasks (review/practice) keep learner engaged

## Benchmarking and Testing

### Test Scenarios
1. **Basic 1-week plan**: Verify 7 days generated, total hours = per_day × 7
2. **Prerequisite chain**: Ensure courses respect dependency order
3. **Tag matching**: Verify focus tags boost score
4. **Filler tasks**: Check filler tasks appear if catalog is exhausted

### Example Test
```python
def test_path_generation():
    profile = StudentProfile(
        name="Test",
        level="intermediate",
        goals=["ai agents"],
        completed_courses=["py-basics"],
        available_hours_per_day=1.5,
        focus_tags=["ai", "agents"]
    )
    response = build_path(catalog, profile, days=7)
    assert response.days == 7
    assert response.total_hours <= 10.5  # 1.5 * 7
    assert len(response.plan) == 7
```

## Future Improvements

### Algorithmic
- **Constraint satisfaction**: Model as CSP for optimal allocation
- **Multi-criteria optimization**: Pareto-efficient paths (balance hours, tag match, prerequisites)
- **Adaptive scheduling**: Adjust if learner completes courses faster/slower

### Feature-Based
- **Learning styles**: Visual, kinesthetic, auditory filler tasks
- **Difficulty progression**: Ramp up intensity through the week
- **External data**: Real-time instructor feedback, completion rates

### Integration
- **LMS connectors**: Sync with Blackboard, Canvas, Moodle
- **AI tutor feedback**: Adjust path based on quiz performance
- **Peer recommendations**: Crowdsourced course ratings
