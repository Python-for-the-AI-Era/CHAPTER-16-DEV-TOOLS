import pytest
from unittest.mock import patch, MagicMock, AsyncMock

# ── Fixtures ─────────────────────────────────────────────
@pytest.fixture
def db_session():
    session = create_test_session()
    yield session
    session.rollback()       # cleanup after test
    session.close()

@pytest.fixture(scope="module")   # shared across module
def test_client():
    return TestClient(app)

@pytest.fixture(params=["admin", "user", "viewer"])  # parametrized fixture
def role(request):
    return request.param

@pytest.fixture(autouse=True)    # runs before EVERY test in scope
def clean_redis():
    redis_client.flushdb()
    yield

# ── Parametrize ───────────────────────────────────────────
@pytest.mark.parametrize("email,valid", [
    ("good@example.com", True),
    ("bad-email", False),
    ("@no-local.com", False),
    ("", False),
])
def test_email_validation(email, valid):
    assert is_valid_email(email) == valid

# ── Marks ─────────────────────────────────────────────────
@pytest.mark.skip(reason="not implemented")
@pytest.mark.xfail(strict=True)            # expected to fail
@pytest.mark.skipif(sys.platform=="win32", reason="no Windows")
@pytest.mark.slow                            # custom mark (register in pytest.ini)
def test_something(): ...

# ── Mocking ───────────────────────────────────────────────
def test_send_email(mocker):
    mock_smtp = mocker.patch("myapp.utils.smtplib.SMTP")
    send_welcome_email("user@example.com")
    mock_smtp.return_value.__enter__.return_value.sendmail.assert_called_once()

@pytest.mark.asyncio
async def test_async_endpoint(async_client):
    with patch("myapp.services.external_api", new_callable=AsyncMock) as mock:
        mock.return_value = {"status": "ok"}
        response = await async_client.post("/process")
        assert response.status_code == 200

# ── Conftest.py — shared fixtures ────────────────────────
# conftest.py at project root — auto-loaded by pytest
# Fixtures defined here are available to all tests

# ── pytest.ini / pyproject.toml config ────────────────────
# [tool.pytest.ini_options]
# testpaths = ["tests"]
# markers = ["slow: slow tests", "integration: needs external services"]
# addopts = "--strict-markers -v --cov=myapp --cov-report=html"
# asyncio_mode = "auto"  # pytest-asyncio 0.21+

# ── Hypothesis — property-based testing ──────────────────
from hypothesis import given, settings, strategies as st

@given(
    st.text(min_size=1),
    st.integers(min_value=0, max_value=1000),
)
@settings(max_examples=200)
def test_user_serialization(name, score):
    user = User(name=name, score=score)
    data = user.model_dump()
    restored = User(**data)
    assert restored.name == user.name
    assert restored.score == user.score