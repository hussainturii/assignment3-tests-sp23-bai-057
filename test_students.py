"""Independent Chrome UI cases against the real PHP/MariaDB deployment.

Each case owns unique records and removes only those records through the UI.
No test mocks the database or directly invokes a CRUD endpoint.
"""
import uuid
from pathlib import Path
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

@pytest.fixture
def ui(browser, app_url):
    class UI:
        emails = []
        def open(self): browser.get(app_url + '/')
        def field(self, name): return browser.find_element(By.ID, name)
        def row(self, email):
            return browser.find_elements(By.CSS_SELECTOR, f'tr[data-email="{email}"]')
        def fill(self, name, email, program='BS AI'):
            for key, value in [('name', name), ('email', email)]:
                self.field(key).clear(); self.field(key).send_keys(value)
            Select(self.field('program')).select_by_visible_text(program)
        def save(self):
            form=self.field('student-form')
            self.field('save').click()
            WebDriverWait(browser,10).until(EC.staleness_of(form))
            WebDriverWait(browser,10).until(EC.presence_of_element_located((By.ID,'student-form')))
        def add(self, name='Test Student', program='BS AI', email=None):
            email = email or ('test-' + uuid.uuid4().hex[:14] + '@example.com')
            self.emails.append(email)
            self.open(); self.fill(name, email, program); self.save()
            assert self.row(email), 'Added student not shown'
            return email
        def edit(self, email):
            form=self.field('student-form')
            self.row(email)[0].find_element(By.CLASS_NAME,'edit').click()
            WebDriverWait(browser,10).until(EC.staleness_of(form))
        def delete(self, email, confirm=True):
            row=self.row(email)[0]
            row.find_element(By.CLASS_NAME, 'delete').click()
            alert = WebDriverWait(browser, 5).until(EC.alert_is_present())
            alert.accept() if confirm else alert.dismiss()
            if confirm: WebDriverWait(browser,10).until(EC.staleness_of(row))
        def search(self, text):
            form=self.field('search-form')
            self.field('search').clear(); self.field('search').send_keys(text); self.field('find').click()
            WebDriverWait(browser,10).until(EC.staleness_of(form))
        def screenshot(self, name):
            folder=Path('/reports/screenshots'); folder.mkdir(parents=True,exist_ok=True)
            browser.save_screenshot(str(folder / name))
    page = UI(); page.open()
    yield page
    try:
        page.open()
        for email in set(page.emails):
            if page.row(email): page.delete(email)
    except Exception as error:
        pytest.fail(f'Test-record cleanup failed: {error}')

def test_01_page_title_and_identity(browser, ui):
    assert browser.title == 'Student Records | Assignment 3'
    assert 'SP23-BAI-057' in browser.find_element(By.TAG_NAME,'header').text
    ui.screenshot('application.png')

def test_02_required_name_prevents_empty_submission(browser, ui):
    ui.field('email').send_keys('missing-name@example.com'); ui.field('save').click()
    assert not browser.execute_script('return document.getElementById("name").validity.valid')
    assert not ui.row('missing-name@example.com')

def test_03_required_email_prevents_submission(browser, ui):
    ui.field('name').send_keys('Missing Email'); ui.field('save').click()
    assert not browser.execute_script('return document.getElementById("email").validity.valid')

def test_04_invalid_email_browser_validation(browser, ui):
    ui.fill('Invalid Email','invalid-address'); ui.field('save').click()
    assert browser.execute_script('return document.getElementById("email").validity.typeMismatch')

def test_05_add_student(ui):
    email=ui.add()
    assert ui.field('message').text == 'Student added.'
    assert ui.row(email)[0].find_element(By.CLASS_NAME,'student-name').text == 'Test Student'

def test_06_program_saved(ui):
    email=ui.add(program='BS DS')
    assert ui.row(email)[0].find_element(By.CLASS_NAME,'student-program').text == 'BS DS'

def test_07_record_survives_refresh(browser,ui):
    email=ui.add('Persistent Student'); browser.refresh()
    assert ui.row(email)
    ui.screenshot('saved-record.png')

def test_08_search_name(ui):
    name='Search-'+uuid.uuid4().hex[:10]; email=ui.add(name)
    ui.search(name); assert ui.row(email)
    assert ui.field('count').text == '1 student(s)'

def test_09_search_email(ui):
    email=ui.add(); ui.search(email)
    assert len(ui.row(email))==1
    assert ui.field('count').text == '1 student(s)'

def test_10_search_has_no_matches(ui):
    ui.search('unmatched-'+uuid.uuid4().hex)
    assert ui.field('empty').text == 'No students found.'
    assert ui.field('count').text == '0 student(s)'

def test_11_clear_search(ui):
    email=ui.add(); ui.search('unmatched-'+uuid.uuid4().hex)
    ui.field('clear').click(); assert ui.row(email)
    assert ui.field('search').get_attribute('value') == ''

def test_12_edit_prefills_existing_values(ui):
    email=ui.add('Existing Name','BS CS'); ui.edit(email)
    assert ui.field('name').get_attribute('value')=='Existing Name'
    assert ui.field('email').get_attribute('value')==email
    assert Select(ui.field('program')).first_selected_option.text=='BS CS'

def test_13_edit_name(ui):
    email=ui.add(); ui.edit(email)
    ui.field('name').clear();ui.field('name').send_keys('Updated Student');ui.save()
    assert ui.row(email)[0].find_element(By.CLASS_NAME,'student-name').text=='Updated Student'
    assert ui.field('message').text == 'Student updated.'

def test_14_edit_program(ui):
    email=ui.add();ui.edit(email)
    Select(ui.field('program')).select_by_visible_text('BS CS');ui.save()
    assert ui.row(email)[0].find_element(By.CLASS_NAME,'student-program').text=='BS CS'

def test_15_cancel_edit_leaves_record_unchanged(ui):
    email=ui.add('Original Name');ui.edit(email)
    ui.field('name').clear();ui.field('name').send_keys('Unsaved Name');ui.field('cancel').click()
    assert ui.row(email)[0].find_element(By.CLASS_NAME,'student-name').text=='Original Name'

def test_16_delete_record(ui):
    email=ui.add();ui.delete(email)
    assert not ui.row(email)
    assert ui.field('message').text=='Student deleted.'

def test_17_cancel_delete_preserves_record(ui):
    email=ui.add();ui.delete(email,confirm=False)
    assert ui.row(email)

def test_18_duplicate_email_rejected(ui):
    email=ui.add();ui.fill('Duplicate Student',email);ui.save()
    assert ui.field('error').text=='This email already exists.'
    assert len(ui.row(email))==1

def test_19_html_name_is_rendered_as_text(browser,ui):
    value='<script>window.assignment3xss=1</script>'
    email=ui.add(value)
    assert ui.row(email)[0].find_element(By.CLASS_NAME,'student-name').text==value
    assert browser.execute_script('return window.assignment3xss || null') is None

def test_20_apostrophe_name_persists(ui):
    email=ui.add("O'Connor")
    assert ui.row(email)[0].find_element(By.CLASS_NAME,'student-name').text=="O'Connor"

def test_21_server_rejects_whitespace_name(browser,ui):
    ui.fill('   ','blank-'+uuid.uuid4().hex[:10]+'@example.com')
    browser.execute_script('document.getElementById("student-form").noValidate=true')
    ui.save()
    assert ui.field('error').text=='Name must contain 2 to 80 characters.'

def test_22_server_rejects_invalid_email(browser,ui):
    ui.fill('Invalid Email','invalid-email')
    browser.execute_script('document.getElementById("student-form").noValidate=true')
    ui.save()
    assert ui.field('error').text=='Enter a valid email address.'
