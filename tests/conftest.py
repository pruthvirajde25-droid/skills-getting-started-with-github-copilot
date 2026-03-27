import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add src directory to path so we can import app
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from app import app, activities


@pytest.fixture
def client():
    """Provide a test client for the FastAPI app"""
    return TestClient(app)


@pytest.fixture
def fresh_activities():
    """Reset activities to a fresh state before each test"""
    original_activities = {k: v.copy() for k, v in activities.items()}
    original_activities_participants = {
        k: v["participants"].copy() for k, v in activities.items()
    }
    
    yield
    
    # Restore activities after test
    for key in activities:
        activities[key]["participants"] = original_activities_participants[key]
