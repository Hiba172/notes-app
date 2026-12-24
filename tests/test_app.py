import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL = os.environ["APP_URL"]


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    browser = webdriver.Chrome(service=Service("/usr/bin/chromedriver"), options=options)
    browser.get(URL)
    yield browser
    browser.quit()


def add_note(driver):
    text = "note-" + uuid.uuid4().hex[:8]
    driver.find_element(By.ID, "note").send_keys(text)
    driver.find_element(By.ID, "add").click()
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element((By.ID, "notes"), text)
    )
    return text


def test_homepage_loads(driver):
    assert driver.title == "Student Notes"
    assert driver.find_element(By.ID, "note").is_displayed()


def test_add_note(driver):
    text = add_note(driver)
    driver.refresh()
    assert text in driver.find_element(By.ID, "notes").text


def test_delete_note(driver):
    text = add_note(driver)
    row = f"//li[span[text()='{text}']]"
    driver.find_element(By.XPATH, row + "//button").click()
    assert WebDriverWait(driver, 10).until(
        EC.invisibility_of_element_located((By.XPATH, row))
    )
