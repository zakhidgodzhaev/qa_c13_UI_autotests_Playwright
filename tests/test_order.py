import os
import re
from datetime import date, timedelta

from dotenv import load_dotenv
from playwright.sync_api import expect


load_dotenv()
BASE_URL = os.getenv("BASE_URL").rstrip("/")


def open_order_page(page):
    page.goto(f"{BASE_URL}/order")


def fill_order_form(page, name="Иван", phone="+79991234567"):
    page.get_by_placeholder(re.compile("Имя")).fill(name)
    page.get_by_placeholder(re.compile("Фамилия")).fill("Иванов")
    page.get_by_placeholder(re.compile("Адрес")).fill(
        "Москва, улица Ленина, 10"
    )

    metro = page.get_by_placeholder(re.compile("Станция метро"))
    metro.fill("Черкизовская")
    page.get_by_text("Черкизовская", exact=True).click()

    page.get_by_placeholder(re.compile("Телефон")).fill(phone)


def go_to_delivery_step(page):
    page.get_by_role("button", name="Далее").click()


def fill_delivery_details(page):
    delivery_date = date.today() + timedelta(days=3)

    page.get_by_placeholder(
        re.compile("Когда привезти самокат")
    ).click()

    if delivery_date.month != date.today().month:
        page.locator(
            ".react-datepicker__navigation--next"
        ).click()

    page.locator(
        f".react-datepicker__day--0{delivery_date.day:02d}"
        ":not(.react-datepicker__day--outside-month)"
    ).click()

    page.locator(".Dropdown-placeholder").click()
    page.get_by_text("сутки", exact=True).click()

    page.get_by_role(
        "checkbox",
        name="чёрный жемчуг"
    ).check()


def test_successful_order(page):
    open_order_page(page)
    fill_order_form(page)
    go_to_delivery_step(page)
    fill_delivery_details(page)

    page.get_by_role(
        "button",
        name="Заказать"
    ).last.click()

    page.get_by_role(
        "button",
        name="Да",
        exact=True
    ).click()

    expect(
        page.get_by_text(re.compile("Заказ оформлен"))
    ).to_be_visible(timeout=10000)


def test_empty_required_field(page):
    open_order_page(page)
    fill_order_form(page, name="")
    go_to_delivery_step(page)

    expect(
        page.get_by_text("Введите корректное имя")
    ).to_be_visible()


def test_invalid_phone_format(page):
    open_order_page(page)
    fill_order_form(page, phone="123abc")
    go_to_delivery_step(page)

    expect(
        page.get_by_text("Введите корректный номер")
    ).to_be_visible()
