import { useEffect, useState } from "react";

const DEFAULT_PROFILE = {
  name: "",
  level: "intermediate",
  goals: "ai agents, personalized learning",
  focusTags: "ai, agents",
  completedCourses: "py-basics",
  hoursPerDay: "1.5"
};

export default function App() {
  const [catalog, setCatalog] = useState([]);
  const [profile, setProfile] = useState(DEFAULT_PROFILE);
  const [recommendation, setRecommendation] = useState(null);
  const [status, setStatus] = useState("Ready.");
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch("/api/catalog")
      .then((res) => res.json())
      .then((data) => setCatalog(data.courses || []))
      .catch(() => setCatalog([]));
  }, []);

  const updateProfile = (field) => (event) => {
    setProfile((prev) => ({ ...prev, [field]: event.target.value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setStatus("Generating path...");
    setError(null);

    const payload = {
      profile: {
        name: profile.name || "Learner",
        level: profile.level,
        goals: profile.goals.split(",").map((item) => item.trim()).filter(Boolean),
        completed_courses: profile.completedCourses
          .split(",")
          .map((item) => item.trim())
          .filter(Boolean),
        available_hours_per_day: Math.max(0.5, Number(profile.hoursPerDay) || 1),
        focus_tags: profile.focusTags
          .split(",")
          .map((item) => item.trim())
          .filter(Boolean)
      },
      days: 7
    };

    try {
      const response = await fetch("/api/recommendations", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify(payload)
      });

      if (!response.ok) {
        throw new Error("Unable to generate recommendations.");
      }

      const data = await response.json();
      setRecommendation(data.recommendation);
      setStatus("Plan generated.");
    } catch (err) {
      setError(err.message || "Something went wrong.");
      setStatus("Ready.");
    }
  };

  const renderDay = (day) => (
    <div key={day.day} className="plan-day">
      <h4>Day {day.day}</h4>
      <p className="day-hours">{day.total_hours} hours</p>
      {day.items.length === 0 ? (
        <p className="muted">Catch-up or review day.</p>
      ) : (
        <ul>
          {day.items.map((item, index) => (
            <li key={`${item.course_id}-${index}`}>
              <strong>{item.title}</strong> — {item.hours}h
              <span className="reason">{item.reason}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );

  return (
    <div className="page">
      <header className="hero">
        <div>
          <p className="pill">Learning Path Recommender</p>
          <h1>AI Agents Sprint Planner</h1>
          <p className="subtitle">
            Compress catalog insights and student progress into a focused 1-week
            learning path.
          </p>
        </div>
      </header>

      <section className="card">
        <h2>Student Profile</h2>
        <form onSubmit={handleSubmit} className="grid">
          <label>
            Name
            <input value={profile.name} onChange={updateProfile("name")} />
          </label>
          <label>
            Level
            <select value={profile.level} onChange={updateProfile("level")}>
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
          </label>
          <label>
            Goals (comma separated)
            <input value={profile.goals} onChange={updateProfile("goals")} />
          </label>
          <label>
            Focus Tags (comma separated)
            <input
              value={profile.focusTags}
              onChange={updateProfile("focusTags")}
            />
          </label>
          <label>
            Completed Courses (IDs)
            <input
              value={profile.completedCourses}
              onChange={updateProfile("completedCourses")}
            />
          </label>
          <label>
            Hours Per Day
            <input
              type="number"
              step="0.5"
              min="0.5"
              value={profile.hoursPerDay}
              onChange={updateProfile("hoursPerDay")}
            />
          </label>
          <button type="submit">Generate 1-Week Path</button>
        </form>
        <p className="status">{status}</p>
        {error && <p className="error">{error}</p>}
      </section>

      <section className="card">
        <h2>Catalog Snapshot</h2>
        <div className="catalog">
          {catalog.map((course) => (
            <article key={course.id} className="catalog-item">
              <h3>{course.title}</h3>
              <p>{course.summary}</p>
              <div className="meta">
                <span>{course.level}</span>
                <span>{course.duration_hours}h</span>
                <span>{course.tags.join(", ")}</span>
              </div>
            </article>
          ))}
        </div>
      </section>

      {recommendation && (
        <section className="card">
          <h2>Recommended Path</h2>
          <div className="summary-grid">
            <div>
              <h3>Progress Summary</h3>
              <p>
                Completed: {recommendation.progress_summary.completed_count}
              </p>
              <p>
                Next up: {recommendation.progress_summary.remaining_titles.join(", ")}
              </p>
            </div>
            <div>
              <h3>Total Hours</h3>
              <p>{recommendation.total_hours} hours</p>
              <p>{recommendation.notes.join(" ")}</p>
            </div>
          </div>
          <div className="plan">
            {recommendation.plan.map(renderDay)}
          </div>
        </section>
      )}
    </div>
  );
}
