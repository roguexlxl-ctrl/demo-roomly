from datetime import date, timedelta

import pytest
from playwright.sync_api import Page, expect


def _open(page: Page, base_url: str) -> None:
    page.goto(base_url, wait_until="domcontentloaded")


def _fill(
    page: Page,
    *,
    room: str,
    booking_date: str,
    start: str,
    end: str,
    participants: str,
    name: str,
    email: str,
) -> None:
    page.locator("#room").select_option(room)
    page.locator("#date").fill(booking_date)
    page.locator("#start-time").fill(start)
    page.locator("#end-time").fill(end)
    page.locator("#participants").fill(participants)
    page.locator("#name").fill(name)
    page.locator("#email").fill(email)


def _submit(page: Page) -> None:
    page.get_by_role("button", name="Забронировать").click()


def test_successful_booking(page: Page, base_url: str) -> None:
    booking_date = (date.today() + timedelta(days=1)).isoformat()
    _open(page, base_url)
    _fill(
        page,
        room="small",
        booking_date=booking_date,
        start="15:00",
        end="18:00",
        participants="2",
        name="Тест",
        email="test@mail.ru",
    )
    _submit(page)

    status = page.locator("#form-status")
    expect(status).to_contain_text("Бронирование создано.")
    expect(status).to_contain_text(f"Малая, {booking_date}, 15:00–18:00 · Тест")


def test_invalid_booking(page: Page, base_url: str) -> None:
    booking_date = (date.today() + timedelta(days=1)).isoformat()
    _open(page, base_url)
    _fill(
        page,
        room="small",
        booking_date=booking_date,
        start="15:00",
        end="18:00",
        participants="7",
        name="Тест",
        email="test@mail.ru",
    )
    _submit(page)

    status = page.locator("#form-status")
    expect(status).to_contain_text("Проверьте, пожалуйста, заполнение формы.")
    expect(page.locator('[data-error-for="participants"]')).to_have_text(
        "В комнате максимум 4 участника."
    )
    expect(status).not_to_contain_text("Бронирование создано.")


@pytest.mark.xfail(
    strict=True,
    reason="BUG-02: встреча на 15 минут создаётся, по требованиям минимум 30 минут",
    raises=AssertionError,
)
def test_discovered_defect(page: Page, base_url: str) -> None:
    """Ожидаемое поведение: бронь короче 30 минут не создаётся."""
    booking_date = (date.today() + timedelta(days=1)).isoformat()
    _open(page, base_url)
    _fill(
        page,
        room="small",
        booking_date=booking_date,
        start="15:00",
        end="15:15",
        participants="2",
        name="Тест",
        email="test@mail.ru",
    )
    _submit(page)

    status = page.locator("#form-status")
    expect(status).not_to_contain_text("Бронирование создано.")
    expect(status).to_have_class("form-status error")
