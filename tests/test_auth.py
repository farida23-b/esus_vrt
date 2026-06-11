import pytest
from fastapi.testclient import TestClient
from app.main import app
 
client = TestClient(app)
 
 
def test_root():
    """Проверяем что сервер запущен"""
    response = client.get("/")
    assert response.status_code == 200
    assert "ЕСУС ВРТ" in response.json()["message"]
 
 
def test_health():
    """Проверяем health-check"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
 
 
def test_register_user():
    """Регистрация нового пользователя"""
    response = client.post("/api/v1/auth/register", json={
        "username": "test_student",
        "email": "test@example.com",
        "full_name": "Тестовый Студент",
        "password": "secret123"
    })
    # 201 — создан, 400 — уже существует (оба допустимы при повторном запуске)
    assert response.status_code in (201, 400)
 
 
def test_login_wrong_password():
    """Неверный пароль должен вернуть 401"""
    response = client.post("/api/v1/auth/token", data={
        "username": "test_student",
        "password": "wrongpassword"
    })
    assert response.status_code == 401
 
 
def test_login_success(registered_user_token):
    """Успешный логин возвращает токен"""
    assert "access_token" in registered_user_token
    assert registered_user_token["token_type"] == "bearer"
 
 
def test_get_students_unauthorized():
    """Без токена — 401"""
    response = client.get("/api/v1/students/")
    assert response.status_code == 401
 
 
def test_get_students_authorized(registered_user_token):
    """С токеном — 200"""
    token = registered_user_token["access_token"]
    response = client.get(
        "/api/v1/students/",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)
 
 
# ── Фикстуры ────────────────────────────────────────────────────────────────
 
@pytest.fixture(scope="module")
def registered_user_token():
    """Регистрируем пользователя и получаем токен один раз для всего модуля"""
    client.post("/api/v1/auth/register", json={
        "username": "fixture_user",
        "email": "fixture@example.com",
        "full_name": "Fixture User",
        "password": "fixture123"
    })
    response = client.post("/api/v1/auth/token", data={
        "username": "fixture_user",
        "password": "fixture123"
    })
    return response.json()
 