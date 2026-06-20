import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestCultureFactsApp(unittest.TestCase):

    def setUp(self):
        # Start the Flask app
        self.process = subprocess.Popen(['python', 'app.py'])
        time.sleep(1)  # Allow time for the server to start

        # Initialize the webdriver and open the login page
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:5000/login')

    def tearDown(self):
        # Close the web driver session and stop the Flask app
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method to perform login
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()
        time.sleep(1)  # Wait for the next page to load

    def test_1user_registration(self):
        # Navigate to the Registration Page
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Registration Page has loaded
        self.assertIn("Register", self.driver.title)

        # Test registration with a new username
        new_username = "new_user"
        new_password = "new_password"
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify the user is redirected to the login page with a success message
        self.assertIn("Login", self.driver.title)
        self.assertIn("Registration successful! Please log in.", self.driver.page_source)

        # Test registration with an existing username
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        time.sleep(1)  # Wait for the next page to load
        self.driver.find_element(By.NAME, 'username').send_keys("testuser1")
        self.driver.find_element(By.NAME, 'password').send_keys("password123")
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify error message for existing username
        self.assertIn("Username already exists.", self.driver.page_source)

    def test_2user_login(self):
        # Verify that the Login Page has loaded
        self.assertIn("Login", self.driver.title)

        # Test login with valid credentials
        self.login("testuser1", "password123")
        self.assertIn("Dashboard", self.driver.title)

        # Test login with invalid credentials
        self.driver.get('http://localhost:5000/login')
        self.login("invalid_user", "wrong_password")
        self.assertIn("Invalid username or password.", self.driver.page_source)

    def test_3explore_cultures_on_dashboard(self):
        # Login and navigate to the Dashboard Page
        self.login("testuser1", "password123")
        self.assertIn("Dashboard", self.driver.title)

        # Verify that a list of cultures is displayed
        cultures = self.driver.find_elements(By.CLASS_NAME, 'culture-card')
        self.assertGreater(len(cultures), 0, "No cultures found on the Dashboard.")

        # Click on a culture and verify redirection to Culture Details Page
        culture_link = cultures[0].find_element(By.TAG_NAME, 'a')
        culture_link.click()
        time.sleep(1)  # Wait for the next page to load
        self.assertIn("Details", self.driver.title)

    def test_4view_culture_details(self):
        # Login and navigate to a culture's details page
        self.login("testuser1", "password123")
        self.driver.get('http://localhost:5000/culture/C001')
        self.assertIn("Japanese Culture Details", self.driver.title)

        # Verify that all relevant details are displayed
        self.assertIn("Description:", self.driver.page_source)
        self.assertIn("History:", self.driver.page_source)
        self.assertIn("Traditions:", self.driver.page_source)
        self.assertIn("Unique Aspects:", self.driver.page_source)

    def test_5search_for_cultures_or_facts(self):
        # Login and navigate to the Dashboard Page
        self.login("testuser1", "password123")
        self.assertIn("Dashboard", self.driver.title)

        # Perform a search with a valid keyword
        self.driver.find_element(By.NAME, 'search').send_keys("Japan")
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()
        time.sleep(1)  # Wait for the search results to load
        self.assertIn("Japanese Culture", self.driver.page_source)

        # Perform a search with a non-existent keyword
        self.driver.find_element(By.NAME, 'search').clear()
        self.driver.find_element(By.NAME, 'search').send_keys("NonExistentCulture")
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()
        time.sleep(1)  # Wait for the search results to load
        self.assertIn("No cultures found matching your search.", self.driver.page_source)

    def test_6bookmark_culture_facts(self):
        # Login and navigate to a culture's details page
        self.login("testuser1", "password123")
        self.driver.get('http://localhost:5000/culture/C004')
        self.assertIn("Indian Culture Details", self.driver.title)

        # Bookmark the culture fact
        self.driver.find_element(By.XPATH, '//button[text()="Bookmark"]').click()
        time.sleep(1)  # Wait for the action to complete
        self.assertIn("Culture fact bookmarked!", self.driver.page_source)

        # Navigate to the Bookmarks Page and verify the bookmark
        self.driver.get('http://localhost:5000/bookmarks')
        self.assertIn("Indian Culture", self.driver.page_source)

    def test_7view_and_manage_bookmarks(self):
        # Login and navigate to the Bookmarks Page
        self.login("testuser1", "password123")
        self.driver.get('http://localhost:5000/bookmarks')
        self.assertIn("My Bookmarks", self.driver.title)

        # Verify that all bookmarks are displayed
        bookmarks = self.driver.find_elements(By.CLASS_NAME, 'culture-card')
        self.assertGreater(len(bookmarks), 0, "No bookmarks found.")

        # Remove a bookmark and verify removal
        remove_button = bookmarks[0].find_element(By.XPATH, '//button[text()="Unbookmark"]')
        remove_button.click()
        time.sleep(1)  # Wait for the action to complete
        self.assertNotIn("Culture fact unbookmarked.", self.driver.page_source)

    def test_8user_logout(self):
        # Login and logout
        self.login("testuser1", "password123")
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify redirection to the Login Page
        self.assertIn("Login", self.driver.title)

        # Attempt to access the Dashboard Page after logging out
        self.driver.get('http://localhost:5000/dashboard')
        self.assertIn("Login", self.driver.title)

    def test_9local_data_storage(self):
        # This functionality requires manual verification as it involves file operations
        self.fail("Local data storage test requires manual verification.")

if __name__ == '__main__':
    unittest.main()
