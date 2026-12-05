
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


def test_successful_outgoing_transaction(page):
    # Create a product with an initial quantity of 10.
    product_id, sku = make_product(page, 10)

    # Navigate to the Transactions page.
    page.get_by_role(
        "link", name="Transactions", exact=True
    ).click()

    # Record an outgoing transaction of 3 units.
    record_transaction(page, product_id, "OUT", 3)

    # Find the transaction associated with the product.
    transaction_row = page.locator("table tr").filter(
        has=page.locator("td:nth-child(2)").filter(
            has_text=f"{product_id}"
        )
    )

    # Match the product ID exactly to avoid partial ID matches.
    import re

    transaction_row = page.locator("table tr").filter(
        has=page.locator("td:nth-child(2)").filter(
            has_text=re.compile(rf"^{product_id}$")
        )
    )

    # Verify that the transaction was recorded correctly.
    expect(transaction_row).to_have_count(1)

    cells = transaction_row.locator("td")

    expect(cells.nth(1)).to_have_text(product_id)
    expect(cells.nth(3)).to_have_text("OUT")
    expect(cells.nth(4)).to_have_text("3")

    # Verify that the remaining stock is 7.
    check_stock(page, sku, 7)


def test_transaction_nonexistent_product(page):
    # Create an independent product with 10 units.
    product_id, sku = make_product(page, 10)

    # Retrieve every existing product ID from the product table.
    existing_ids = [
        int(value)
        for value in page.locator(
            "table tr td:first-child"
        ).all_text_contents()
    ]

    # Choose a positive product ID that does not exist.
    invalid_id = max(existing_ids) + 1

    assert invalid_id not in existing_ids

    # Navigate to the Transactions page.
    page.get_by_role(
        "link", name="Transactions", exact=True
    ).click()

    # Record the existing transaction table before submission.
    transaction_rows = page.locator("table tr")
    transactions_before = transaction_rows.all_text_contents()

    # Attempt to record a transaction for the nonexistent product.
    record_transaction(page, invalid_id, "OUT", 3)

    # Verify that the application returned to the Transactions page.
    expect(page).to_have_url(
        f"{BASE_URL}/ui/transactions"
    )

    # Verify that no transaction was added or changed.
    expect(transaction_rows).to_have_count(
        len(transactions_before)
    )

    assert (
        transaction_rows.all_text_contents()
        == transactions_before
    )

    # Verify that the valid product still has 10 units.
    check_stock(page, sku, 10)
