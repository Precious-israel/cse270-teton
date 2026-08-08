import requests
import pytest

def test_admin_qwerty():
    """Test that /users/ with username=admin&password=qwerty returns 200 OK."""
    url = "http://127.0.0.1:8000/users/"
    params = {"username": "admin", "password": "qwerty"}
    response = requests.get(url, params=params)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

def test_admin_admin():
    """Test that /users/ with username=admin&password=admin returns 401 Unauthorized."""
    url = "http://127.0.0.1:8000/users/"
    params = {"username": "admin", "password": "admin"}
    response = requests.get(url, params=params)
    assert response.status_code == 401, f"Expected 401, got {response.status_code}"