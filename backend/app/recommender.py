from typing import List, Set, Tuple

from .models import Course, DailyPlan, DailyPlanItem, RecommendationResponse, StudentProfile


def compress_catalog(courses: List[Course]) -> List[dict]:
    compressed = []
    for course in courses:
        compressed.append(
            {
                "id": course.id,
                "title": course.title,
                "level": course.level,
                "tags": course.tags,
                "duration_hours": course.duration_hours,
                "summary": course.summary,
            }
        )
    return compressed


def summarize_progress(profile: StudentProfile, courses: List[Course]) -> dict:
    completed_set = set(profile.completed_courses)
    completed_titles = [c.title for c in courses if c.id in completed_set]
    remaining = [c.title for c in courses if c.id not in completed_set]

    return {
        "student": profile.name,
        "completed_count": len(completed_titles),
        "completed_titles": completed_titles,
        "remaining_titles": remaining[:5],
    }


def score_course(course: Course, profile: StudentProfile) -> Tuple[float, str]:
    goal_text = " ".join(profile.goals).lower()
    tags = {tag.lower() for tag in course.tags}
    focus_tags = {tag.lower() for tag in profile.focus_tags}

    score = 1.0
    reason_parts = []

    if tags & focus_tags:
        score += 2.0
        reason_parts.append("matches your focus tags")

    if any(tag in goal_text for tag in tags):
        score += 1.5
        reason_parts.append("aligned with goals")

    if course.level == profile.level:
        score += 1.0
        reason_parts.append("fits your level")

    reason = ", ".join(reason_parts) if reason_parts else "builds foundational skills"
    return score, reason


def prerequisites_satisfied(course: Course, unlocked: Set[str]) -> bool:
    return all(prereq in unlocked for prereq in course.prerequisites)


def build_path(
    courses: List[Course], profile: StudentProfile, days: int
) -> RecommendationResponse:
    days = 7
    completed = set(profile.completed_courses)
    unlocked = set(completed)
    compressed = compress_catalog(courses)

    scored = []
    remaining_hours = {}
    reason_lookup = {}
    for course in courses:
        if course.id in completed:
            continue
        score, reason = score_course(course, profile)
        scored.append((score, course))
        remaining_hours[course.id] = course.duration_hours
        reason_lookup[course.id] = reason

    scored.sort(key=lambda item: item[0], reverse=True)

    plan = [DailyPlan(day=day + 1) for day in range(days)]
    per_day = max(0.5, profile.available_hours_per_day)
    remaining_total = per_day * days

    for daily in plan:
        if remaining_total <= 0:
            break
        while daily.total_hours < per_day and remaining_total > 0:
            available = per_day - daily.total_hours
            eligible = [
                course
                for _, course in scored
                if remaining_hours.get(course.id, 0) > 0
                and prerequisites_satisfied(course, unlocked)
            ]
            if not eligible:
                break
            course = eligible[0]
            chunk = min(available, remaining_hours[course.id], remaining_total)
            if chunk <= 0:
                break
            daily.items.append(
                DailyPlanItem(
                    course_id=course.id,
                    title=course.title,
                    hours=round(chunk, 2),
                    reason=reason_lookup[course.id],
                )
            )
            daily.total_hours = round(daily.total_hours + chunk, 2)
            remaining_hours[course.id] = round(
                remaining_hours[course.id] - chunk, 2
            )
            remaining_total = round(remaining_total - chunk, 2)
            if remaining_hours[course.id] <= 0:
                unlocked.add(course.id)

    if remaining_total > 0:
        filler_tasks = [
            ("Review notes", "summarize key takeaways and update study notes"),
            ("Practice quiz", "solve 5-10 targeted questions"),
            ("Mini-project", "build a small feature using recent concepts"),
            ("Case study", "analyze a real-world application and trade-offs"),
            ("Debug session", "fix a broken snippet or refactor a small module"),
            ("Teach-back", "explain concepts aloud or write a short tutorial"),
            ("Portfolio update", "document what you built and results"),
        ]
        filler_index = 0
        for daily in plan:
            if remaining_total <= 0:
                break
            available = per_day - daily.total_hours
            if available <= 0:
                continue
            title, reason = filler_tasks[filler_index % len(filler_tasks)]
            filler_index += 1
            chunk = min(available, remaining_total)
            daily.items.append(
                DailyPlanItem(
                    course_id="review-practice",
                    title=title,
                    hours=round(chunk, 2),
                    reason=reason,
                )
            )
            daily.total_hours = round(daily.total_hours + chunk, 2)
            remaining_total = round(remaining_total - chunk, 2)

    total_hours = sum(day.total_hours for day in plan)
    notes = [
        f"Plan targets a {days}-day sprint with balanced daily time blocks.",
        "Adjust available hours per day to re-balance the schedule.",
        "If core catalog hours finish early, remaining time is filled with review tasks.",
    ]

    return RecommendationResponse(
        days=days,
        total_hours=round(total_hours, 2),
        plan=plan,
        compressed_catalog=compressed,
        progress_summary=summarize_progress(profile, courses),
        notes=notes,
    )
