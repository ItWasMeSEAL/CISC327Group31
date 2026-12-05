
from uuid import uuid4

from playwright.sync_api import expect


BASE_URL = "http://127.0.0.1:5000"


def make_product(page, quantity):
    # Setup code for creating a unique product through the UI.
    # Not a test.
    sku = f"A4-{uuid4().hex[:12]}"

    page.goto(BASE_URL)

    page.get_by_role(
        "link", name="Products", exact=True
    ).click()

    page.locator('input[name="name"]').fill("Test Product")
    page.locator('input[name="sku"]').fill(sku)
    page.locator('input[name="unit_price"]').fill("10")
    page.locator('input[name="quantity_on_hand"]').fill(
        str(quantity)
    )

    page.get_by_role(
        "button", name="Add Product", exact=True
    ).click()

    # Find the newly created product using its unique SKU.
    product_row = page.locator("table tr").filter(
        has=page.get_by_role(
            "cell", name=sku, exact=True
        )
    )

    expect(product_row).to_have_count(1)
    expect(product_row.locator("td").nth(4)).to_have_text(
        str(quantity)
    )

    # Retrieve the ID assigned by the application.
    product_id = product_row.locator("td").nth(0).inner_text()

    return product_id, sku


def record_transaction(page, product_id, kind, quantity):
    # Helper code for submitting the transaction form.
    # Not a test.
    page.locator('input[name="product_id"]').fill(
        str(product_id)
    )

    page.locator('select[name="type"]').select_option(kind)

    page.locator('input[name="quantity"]').fill(
        str(quantity)
    )

    page.get_by_role(
        "button", name="Record", exact=True
    ).click()


def check_stock(page, sku, quantity):
    # Helper code for checking a product's displayed quantity.
    # Not a test.
    page.get_by_role(
        "link", name="Products", exact=True
    ).click()

    product_row = page.locator("table tr").filter(
        has=page.get_by_role(
            "cell", name=sku, exact=True
        )
    )

    expect(product_row).to_have_count(1)

    expect(product_row.locator("td").nth(4)).to_have_text(
        str(quantity)
    )
