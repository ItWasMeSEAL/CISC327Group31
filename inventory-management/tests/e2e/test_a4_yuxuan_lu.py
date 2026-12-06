"""Browser tests for incoming stock and required product fields."""

import re
from uuid import uuid4

from playwright.sync_api import expect


BASE_URL = "http://127.0.0.1:5000"


def test_incoming_stock_updates_transaction_and_product(page):
    sku = f"YU-IN-{uuid4().hex[:12]}"
    page.goto(BASE_URL)
    page.get_by_role("link", name="Products", exact=True).click()
    page.locator('input[name="name"]').fill("Work Gloves")
    page.locator('input[name="sku"]').fill(sku)
    page.locator('input[name="unit_price"]').fill("8.50")
    page.locator('input[name="quantity_on_hand"]').fill("10")
    page.get_by_role("button", name="Add Product", exact=True).click()

    product_row = page.get_by_role("row").filter(
        has=page.get_by_role("cell", name=sku, exact=True)
    )
    expect(product_row).to_have_count(1)
    expect(product_row.locator("td").nth(4)).to_have_text("10")
    product_id = product_row.locator("td").nth(0).inner_text()

    page.get_by_role("link", name="Transactions", exact=True).click()
    page.locator('input[name="product_id"]').fill(product_id)
    page.locator('select[name="type"]').select_option("IN")
    page.locator('input[name="quantity"]').fill("4")
    page.get_by_role("button", name="Record", exact=True).click()

    transaction_row = page.get_by_role("row").filter(
        has=page.locator("td:nth-child(2)").filter(
            has_text=re.compile(rf"^{re.escape(product_id)}$")
        )
    )
    expect(transaction_row).to_have_count(1)
    expect(transaction_row.locator("td").nth(1)).to_have_text(product_id)
    expect(transaction_row.locator("td").nth(3)).to_have_text("IN")
    expect(transaction_row.locator("td").nth(4)).to_have_text("4")

    page.get_by_role("link", name="Products", exact=True).click()
    expect(product_row).to_have_count(1)
    expect(product_row.locator("td").nth(4)).to_have_text("14")
    page.reload()
    expect(product_row.locator("td").nth(4)).to_have_text("14")


def test_product_missing_required_name_is_not_added(page):
    sku = f"YU-INVALID-{uuid4().hex[:12]}"
    page.goto(f"{BASE_URL}/ui/products")
    rows_before = page.locator("table tr").all_text_contents()
    name = page.locator('input[name="name"]')
    name.fill("")
    page.locator('input[name="sku"]').fill(sku)
    page.locator('input[name="unit_price"]').fill("8.50")
    page.locator('input[name="quantity_on_hand"]').fill("10")
    page.get_by_role("button", name="Add Product", exact=True).click()

    expect(page).to_have_url(f"{BASE_URL}/ui/products")
    expect(name).to_be_focused()
    assert name.evaluate("element => element.validity.valueMissing")
    assert name.evaluate("element => element.validationMessage") != ""
    expect(page.get_by_role("cell", name=sku, exact=True)).to_have_count(0)

    page.reload()
    assert page.locator("table tr").all_text_contents() == rows_before
    expect(page.get_by_role("cell", name=sku, exact=True)).to_have_count(0)
