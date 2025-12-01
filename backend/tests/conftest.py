import pytest
from fastapi.testclient import TestClient
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from main import app, services

@pytest.fixture
def client():
    services.db = services.MockDatabase() 
    return TestClient(app)