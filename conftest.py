import os
from pathlib import Path
import pytest
from selenium import webdriver

@pytest.fixture
def browser():
    options = webdriver.ChromeOptions()
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--window-size=1440,1000')
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(30)
    driver.implicitly_wait(2)
    yield driver
    driver.quit()

@pytest.fixture
def app_url():
    return os.environ.get('APP_URL', 'http://127.0.0.1:8090').rstrip('/')

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == 'call' and report.failed:
        driver = item.funcargs.get('browser')
        if driver:
            path = Path('/reports/screenshots')
            path.mkdir(parents=True, exist_ok=True)
            driver.save_screenshot(str(path / (item.name + '.png')))
