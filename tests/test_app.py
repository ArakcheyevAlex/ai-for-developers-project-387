import re

from fastapi.testclient import TestClient

from app.main import app


def test_home_page() -> None:
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "Календарь звонков" in response.text
    assert "Выберите удобное время для звонка" in response.text
    assert "без регистрации" in response.text
    steps = ["Выберите тип встречи", "Найдите время", "Подтвердите запись"]
    positions = [response.text.index(step) for step in steps]
    assert positions == sorted(positions)


def link_to(html: str, label: str) -> str:
    match = re.search(rf'<a\b[^>]*href="([^"]+)"[^>]*>\s*{label}\s*</a>', html)
    assert match is not None, f"Нет ссылки «{label}»"
    return match[1]


def test_guest_opens_meeting_type_catalog_and_returns() -> None:
    with TestClient(app) as client:
        home = client.get("/")
        catalog = client.get(link_to(home.text, "Записаться на звонок"))
        assert catalog.url.path == "/meetings"
        assert catalog.status_code == 200
        assert "Каталог типов встреч" in catalog.text
        assert "Пока нет доступных типов встреч" in catalog.text

        returned = client.get(link_to(catalog.text, "На главную"))
        assert returned.url == home.url
        assert returned.status_code == 200
