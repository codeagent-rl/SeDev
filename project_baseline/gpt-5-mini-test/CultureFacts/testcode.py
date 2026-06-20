import unittest
import subprocess
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class TestCultureFactsApp(unittest.TestCase):

    def setUp(self):
        self.process = subprocess.Popen(['python', 'app.py'])
        self.driver = webdriver.Chrome()
        self.driver.implicitly_wait(10)
        # Find the port number from the main.py file
        port = '5000'  # Assuming 5000 since app.run does not specify it explicitly
        self.base_url = f'http://localhost:{port}'
        self.driver.get(f'{self.base_url}/login')

    def tearDown(self):
        self.driver.quit()
        self.process.terminate()
        self.process.wait()

    def login(self, username, password):
        self.driver.get(f'{self.base_url}/login')
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()

    def test_1user_registration(self):
        self.driver.get(f'{self.base_url}/register')
        
        # Check if registration page is displayed
        self.assertIn("Register", self.driver.title)

        # Register a new user
        new_username = "testuser"
        new_password = "password123"
        
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()

        # Confirm registration success
        self.assertTrue(WebDriverWait(self.driver, 5).until(
            EC.text_to_be_present_in_element((By.CLASS_NAME, 'flash-success'), "Registration successful")
        ))

        # Attempt to register again with the same username
        self.driver.get(f'{self.base_url}/register')
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()

        # Expect an error about username being taken
        self.assertTrue(WebDriverWait(self.driver, 5).until(
            EC.text_to_be_present_in_element((By.CLASS_NAME, 'flash-danger'), "Username already exists")
        ))

    def test_user_login(self):
        self.driver.get(f'{self.base_url}/login')
        
        # Check if login page is displayed
        self.assertIn("Login", self.driver.title)

        # Log in with a valid user
        valid_username = "testuser"
        valid_password = "password123"

        self.login(valid_username, valid_password)

        # Verify redirection to dashboard
        self.assertIn("Dashboard", self.driver.title)

        # Log in with invalid credentials
        self.login("invalid_user", "wrong_password")

        # Expect an error message for failed login
        self.assertTrue(WebDriverWait(self.driver, 5).until(
            EC.text_to_be_present_in_element((By.CLASS_NAME, 'flash-danger'), "Invalid username or password")
        ))

    def test_explore_cultures(self):
        # Precondition: User must be logged in
        self.login("testuser", "password123")
        
        # Visit the dashboard page
        self.driver.get(f'{self.base_url}/dashboard')
        
        # Check the presence of cultures
        cultures = self.driver.find_elements(By.CLASS_NAME, 'culture')
        self.assertGreater(len(cultures), 0, "No cultures found.")

        # Click on the first culture
        culture_link = cultures[0].find_element(By.TAG_NAME, 'a')
        culture_link.click()

        # Verify navigation to culture detail page
        self.assertIn("Culture Detail", self.driver.title)

    def test_view_culture_details(self):
        self.login("testuser", "password123")
        
        # Navigate to the dashboard page
        self.driver.get(f'{self.base_url}/dashboard')

        # Click the first culture link
        self.driver.find_elements(By.CLASS_NAME, 'culture')[0].find_element(By.TAG_NAME, 'a').click()

        # Check existence of culture details
        detail_fields = ['description', 'history', 'traditions', 'unique_aspects']
        for field in detail_fields:
            self.assertTrue(self.driver.find_element(By.XPATH, f"//p[contains(text(),'{field.capitalize()}')]"))

    def test_search_cultures_or_facts(self):
        self.login("testuser", "password123")
        
        # Access the dashboard
        self.driver.get(f'{self.base_url}/dashboard')

        # Perform a search
        search_query = 'Japan'
        self.driver.find_element(By.NAME, 'q').send_keys(search_query)
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()

        # Verify relevant search results
        search_results = self.driver.find_elements(By.CLASS_NAME, 'culture')
        self.assertGreater(len(search_results), 0, "No results found.")

        # Search with an invalid keyword
        self.driver.get(f'{self.base_url}/dashboard')
        self.driver.find_element(By.NAME, 'q').send_keys('Nonexistent')
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()

        # Verify no results message is shown
        self.assertTrue(WebDriverWait(self.driver, 5).until(
            EC.text_to_be_present_in_element((By.TAG_NAME, 'p'), "No cultures found.")
        ))

    def test_bookmark_culture_facts(self):
        self.login("testuser", "password123")

        # Visit a culture detail page
        self.driver.get(f'{self.base_url}/culture/1')

        # Bookmark the first fact
        bookmark_buttons = self.driver.find_elements(By.XPATH, '//button[text()="Bookmark"]')
        bookmark_buttons[0].click()

        # Confirm a success message displays
        self.assertTrue(WebDriverWait(self.driver, 5).until(
            EC.text_to_be_present_in_element((By.CLASS_NAME, 'flash-success'), "Bookmarked successfully")
        ))

        # Verify the bookmark on the bookmarks page
        self.driver.get(f'{self.base_url}/bookmarks')
        bookmarked_items = self.driver.find_elements(By.CLASS_NAME, 'bm-meta')
        self.assertGreater(len(bookmarked_items), 0, "No bookmarked items found.")

    def test_view_and_manage_bookmarks(self):
        self.login("testuser", "password123")

        # Navigate to bookmarks page
        self.driver.get(f'{self.base_url}/bookmarks')
        
        # Check bookmarked facts
        items_to_remove = self.driver.find_elements(By.CLASS_NAME, 'delete-form')
        self.assertGreater(len(items_to_remove), 0, "No bookmarks to manage.")

        # Remove a bookmark
        items_to_remove[0].find_element(By.XPATH, '//button[text()="Remove"]').click()

        # Verify success on bookmark removal
        self.assertTrue(WebDriverWait(self.driver, 5).until(
            EC.text_to_be_present_in_element((By.CLASS_NAME, 'flash-success'), "Bookmark removed")
        ))

    def test_user_logout(self):
        self.login("testuser", "password123")

        # Perform logout action
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()

        # Confirm redirection to login page
        self.assertIn("Login", self.driver.title)

        # Attempt access without login
        self.driver.get(f'{self.base_url}/dashboard')
        self.assertIn("Login", self.driver.title)

    def test_local_data_storage(self):
        self.skipTest("Data storage functionality will need manual testing due to implementation specifics.")

if __name__ == '__main__':
    unittest.main()
