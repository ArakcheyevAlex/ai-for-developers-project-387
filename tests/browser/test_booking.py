from playwright.sync_api import Page, expect


def test_booking(page: Page) -> None:
    page.goto("/admin/meetings")
    page.get_by_label("Идентификатор").fill("consultation")
    page.get_by_label("Название").fill("Консультация")
    page.get_by_label("Описание").fill("Обсудим ваш проект")
    page.get_by_label("Длительность в минутах").fill("30")
    page.get_by_role("button", name="Создать тип встречи").click()
    expect(page.get_by_role("article")).to_contain_text("Консультация")

    page.goto("/")
    page.get_by_role("link", name="Записаться на звонок").click()
    card = page.get_by_role("article")
    expect(card).to_contain_text("Консультация")
    expect(card).to_contain_text("Обсудим ваш проект")
    expect(card).to_contain_text("30 мин")
    card.get_by_role("link", name="Выбрать время").click()
    expect(page.get_by_text("Время московское", exact=False)).to_be_visible()
    day = page.get_by_role("article").nth(1)
    date = day.get_by_role("heading").inner_text()
    day.get_by_role("link", name="09:30").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Консультация")
    expect(page.get_by_role("heading", level=2)).to_have_text(f"{date} · 09:30–10:00")
    page.get_by_label("Имя").fill("Анна")
    page.get_by_label("Email").fill("anna@example.org")
    page.get_by_role("button", name="Подтвердить запись").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Вы записаны на звонок")
    expect(page.get_by_role("heading", level=2)).to_have_text("Консультация")
    expect(page.get_by_text(f"{date} · 09:30–10:00", exact=False)).to_be_visible()
    expect(page.get_by_role("link", name="К списку встреч")).to_have_attribute(
        "href", "/meetings"
    )

    page.goto("/admin/meetings")
    page.get_by_role("link", name="Предстоящие встречи").click()
    expect(page.get_by_text("Время московское (UTC+3)")).to_be_visible()
    booking = page.get_by_role("article")
    expect(booking.get_by_role("heading")).to_have_text(f"{date} · 09:30–10:00")
    expect(booking).to_contain_text("Консультация")
    expect(booking).to_contain_text("Анна")
    expect(booking).to_contain_text("anna@example.org")


def test_retry_after_conflict(page: Page, server_url: str) -> None:
    created = page.request.post(
        "/api/meeting-types",
        data={
            "id": "intro",
            "name": "Знакомство",
            "description": "О проекте",
            "duration_minutes": 30,
        },
    )
    assert created.status == 201
    page.goto("/meetings/intro/slots")
    day = page.get_by_role("article").nth(1)
    date = day.get_by_role("heading").inner_text()
    day.get_by_role("link", name="10:00").click()
    page.get_by_label("Имя").fill("Пётр")
    page.get_by_label("Email").fill("petr@example.org")

    browser = page.context.browser
    assert browser is not None
    other = browser.new_page(base_url=server_url)
    other.goto(page.url)
    other.get_by_label("Имя").fill("Анна")
    other.get_by_label("Email").fill("anna@example.org")
    other.get_by_role("button", name="Подтвердить запись").click()
    expect(other.get_by_text("Вы записаны на звонок")).to_be_visible()

    page.get_by_role("button", name="Подтвердить запись").click()
    expect(page.get_by_role("alert")).to_have_text("Это время уже занято")
    expect(page.get_by_label("Имя")).to_have_value("Пётр")
    expect(page.get_by_label("Email")).to_have_value("petr@example.org")
    refreshed = page.get_by_role("article").filter(has_text=date)
    expect(refreshed.get_by_role("button", name="10:00")).to_have_count(0)
    refreshed.get_by_role("button", name="10:30").click()
    expect(page.get_by_label("Имя")).to_have_value("Пётр")
    expect(page.get_by_label("Email")).to_have_value("petr@example.org")
    page.get_by_role("button", name="Подтвердить запись").click()
    expect(page.get_by_text("Вы записаны на звонок")).to_be_visible()
    expect(page.get_by_text(f"{date} · 10:30–11:00", exact=False)).to_be_visible()
