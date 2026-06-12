import pytest
from playwright.sync_api import sync_playwright, expect
import re


@pytest.fixture(scope="function")
def page_setup():
    """Fixture jo har test se pehle headed browser kholega"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, args=["--start-maximized"], slow_mo=500)
        context = browser.new_context(no_viewport=True)
        page = context.new_page()
        page.set_default_timeout(45000)
        page.goto("https://beta.prismecs.com/rental-power", wait_until="load")
        yield page
        context.close()
        browser.close()


# ==========================================
# 1. HAPPY PATH SCENARIO (Positive Test)
# ==========================================
def test_happy_path_search(page_setup):
    """Scenario 1: Sahi inputs ke sath search ka chalna"""
    page = page_setup
    print("\n--- Running Happy Path Scenario ---")

    page.locator(".search-input").fill("Generator")
    page.locator("#rental-location-autocomplete").fill("Texas, USA")
    page.locator('input[value="pickup"]').click()

    page.locator('button:has-text("Search")').click()
    page.wait_for_load_state("networkidle")

    # URL verify karne se pehle screenshot
    page.screenshot(path="screenshot_happy_path.png")
    expect(page).to_have_url(re.compile(r"/rentals/equipments"))
    print("Happy Path: SUCCESS!")


# ==========================================
# NEGATIVE SCENARIOS
# ==========================================

def test_negative_empty_fields(page_setup):
    """Scenario 2: Khali fields par search"""
    page = page_setup
    print("\n--- Running Negative: Empty Fields ---")

    page.locator('button:has-text("Search")').click()
    page.wait_for_load_state("networkidle")

    # Redirect ke baad screenshot
    page.screenshot(path="screenshot_negative_empty_fields.png")
    expect(page).to_have_url(re.compile(r"/rentals/equipments"))
    print("Negative 1: Empty fields handling checked.")


def test_negative_invalid_special_characters(page_setup):
    """Scenario 3: Search box mein special characters type karna"""
    page = page_setup
    print("\n--- Running Negative: Special Characters ---")

    page.locator(".search-input").fill("@#$%^&*()_+!!!")
    page.locator("#rental-location-autocomplete").fill("Lahore")

    page.locator('button:has-text("Search")').click()
    page.wait_for_load_state("networkidle")

    # Result page par screenshot
    page.screenshot(path="screenshot_negative_special_chars.png")
    expect(page).to_have_url(re.compile(r"/rentals/equipments"))
    print("Negative 2: Special characters success.")


def test_negative_numbers_in_location(page_setup):
    """Scenario 4: Location field mein numbers dalna"""
    page = page_setup
    print("\n--- Running Negative: Numbers in Location ---")

    page.locator(".search-input").fill("Chiller")
    page.locator("#rental-location-autocomplete").fill("1234567890")

    page.locator('button:has-text("Search")').click()
    page.wait_for_load_state("networkidle")

    # Location error/handling ki screenshot
    page.screenshot(path="screenshot_negative_numeric_location.png")
    expect(page).to_have_url(re.compile(r"/rentals/equipments"))
    print("Negative 3: Numeric location success.")


def test_negative_extremely_long_text(page_setup):
    """Scenario 5: Search input field mein 500 characters daalna"""
    page = page_setup
    print("\n--- Running Negative: Extremely Long Input ---")

    long_text = "A" * 500
    page.locator(".search-input").fill(long_text)
    page.locator("#rental-location-autocomplete").fill("Houston")

    page.locator('button:has-text("Search")').click()
    page.wait_for_load_state("networkidle")

    # Long text behavior ki screenshot
    page.screenshot(path="screenshot_negative_long_text.png")
    expect(page.get_by_placeholder("Search here")).to_be_visible()
    print("Negative 4: Long text validation passed.")