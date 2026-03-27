"""Tests for the Mergington High School Activities API"""

import pytest
from fastapi.testclient import TestClient


def test_root_redirect(client):
    """Test that root endpoint redirects to static/index.html"""
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities(client):
    """Test getting all activities"""
    response = client.get("/activities")
    assert response.status_code == 200
    
    activities = response.json()
    assert isinstance(activities, dict)
    assert "Chess Club" in activities
    assert "Basketball Team" in activities
    assert "Programming Class" in activities
    
    # Verify structure of an activity
    chess_club = activities["Chess Club"]
    assert "description" in chess_club
    assert "schedule" in chess_club
    assert "max_participants" in chess_club
    assert "participants" in chess_club
    assert isinstance(chess_club["participants"], list)


def test_signup_for_activity_success(client, fresh_activities):
    """Test successfully signing up for an activity"""
    response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "newstudent@mergington.edu"}
    )
    
    assert response.status_code == 200
    result = response.json()
    assert "message" in result
    assert "Signed up" in result["message"]
    assert "newstudent@mergington.edu" in result["message"]
    
    # Verify student was added
    activities_response = client.get("/activities")
    activities = activities_response.json()
    assert "newstudent@mergington.edu" in activities["Chess Club"]["participants"]


def test_signup_for_nonexistent_activity(client):
    """Test signing up for an activity that doesn't exist"""
    response = client.post(
        "/activities/Fake Activity/signup",
        params={"email": "student@mergington.edu"}
    )
    
    assert response.status_code == 404
    result = response.json()
    assert "Activity not found" in result["detail"]


def test_signup_already_signed_up(client, fresh_activities):
    """Test signing up again when already signed up"""
    # First signup
    response1 = client.post(
        "/activities/Chess Club/signup",
        params={"email": "student@mergington.edu"}
    )
    assert response1.status_code == 200
    
    # Try to signup again
    response2 = client.post(
        "/activities/Chess Club/signup",
        params={"email": "student@mergington.edu"}
    )
    
    assert response2.status_code == 400
    result = response2.json()
    assert "already signed up" in result["detail"]


def test_unregister_success(client, fresh_activities):
    """Test successfully unregistering from an activity"""
    # First get initial participants
    activities_before = client.get("/activities").json()
    initial_count = len(activities_before["Chess Club"]["participants"])
    
    # Get the first participant
    first_participant = activities_before["Chess Club"]["participants"][0]
    
    # Unregister
    response = client.post(
        "/activities/Chess Club/unregister",
        params={"email": first_participant}
    )
    
    assert response.status_code == 200
    result = response.json()
    assert "Unregistered" in result["message"]
    assert first_participant in result["message"]
    
    # Verify participant was removed
    activities_after = client.get("/activities").json()
    assert len(activities_after["Chess Club"]["participants"]) == initial_count - 1
    assert first_participant not in activities_after["Chess Club"]["participants"]


def test_unregister_nonexistent_activity(client):
    """Test unregistering from an activity that doesn't exist"""
    response = client.post(
        "/activities/Fake Activity/unregister",
        params={"email": "student@mergington.edu"}
    )
    
    assert response.status_code == 404
    result = response.json()
    assert "Activity not found" in result["detail"]


def test_unregister_not_signed_up(client, fresh_activities):
    """Test unregistering when not signed up for the activity"""
    response = client.post(
        "/activities/Chess Club/unregister",
        params={"email": "notstudent@mergington.edu"}
    )
    
    assert response.status_code == 400
    result = response.json()
    assert "not signed up" in result["detail"]


def test_signup_and_unregister_flow(client, fresh_activities):
    """Test the full flow of signing up and then unregistering"""
    email = "testflow@mergington.edu"
    activity = "Basketball Team"
    
    # Get initial count
    activities_initial = client.get("/activities").json()
    initial_count = len(activities_initial[activity]["participants"])
    
    # Sign up
    signup_response = client.post(
        f"/activities/{activity}/signup",
        params={"email": email}
    )
    assert signup_response.status_code == 200
    
    # Verify signup
    activities_after_signup = client.get("/activities").json()
    assert len(activities_after_signup[activity]["participants"]) == initial_count + 1
    assert email in activities_after_signup[activity]["participants"]
    
    # Unregister
    unregister_response = client.post(
        f"/activities/{activity}/unregister",
        params={"email": email}
    )
    assert unregister_response.status_code == 200
    
    # Verify unregister
    activities_after_unregister = client.get("/activities").json()
    assert len(activities_after_unregister[activity]["participants"]) == initial_count
    assert email not in activities_after_unregister[activity]["participants"]


def test_multiple_activities_independent(client, fresh_activities):
    """Test that signup in one activity doesn't affect another"""
    email = "student@mergington.edu"
    
    # Sign up for Chess Club
    response1 = client.post(
        "/activities/Chess Club/signup",
        params={"email": email}
    )
    assert response1.status_code == 200
    
    # Try to sign up for Basketball Team - should succeed
    response2 = client.post(
        "/activities/Basketball Team/signup",
        params={"email": email}
    )
    assert response2.status_code == 200
    
    # Verify both signups
    activities = client.get("/activities").json()
    assert email in activities["Chess Club"]["participants"]
    assert email in activities["Basketball Team"]["participants"]
