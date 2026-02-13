from backend.app.data_loader import load_catalog
from backend.app.models import StudentProfile
from backend.app.recommender import build_path


def test_build_path_hours_and_days():
    catalog = load_catalog()
    profile = StudentProfile(
        name="Test User",
        level="intermediate",
        goals=["ai agents"],
        completed_courses=["py-basics"],
        available_hours_per_day=1.5,
        focus_tags=["ai", "agents"],
    )

    response = build_path(catalog, profile, days=7)

    assert response.days == 7
    assert len(response.plan) == 7
    assert response.total_hours <= 10.5
