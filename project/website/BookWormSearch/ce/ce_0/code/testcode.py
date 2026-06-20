import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestBookWormApp(unittest.TestCase):

    def setUp(self):
        # Start the application
        self.process = subprocess.Popen(['python', 'main.py'])
        time.sleep(1)  # Give the server time to start
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:8091/')

    def tearDown(self):
        # Close the web driver session and stop the server
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method to perform login
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()
        time.sleep(1)  # Wait for the next page to load

    def test_user_registration(self):
        # Navigate to the Registration Page
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        self.assertIn("Register", self.driver.title)

        # Register a new user
        new_username = "new_user"
        new_password = "new_password"
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)

        # Verify registration success
        self.assertIn("Login", self.driver.title)
        self.assertIn("Registration successful", self.driver.page_source)

        # Attempt to register with the same username
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)

        # Verify error message for duplicate username
        self.assertIn("Username already exists", self.driver.page_source)

    def test_user_login(self):
        # Navigate to the Login Page
        self.assertIn("Login", self.driver.title)

        # Test valid login
        self.login("user1", "pass1")
        self.assertIn("Dashboard", self.driver.title)

        # Test invalid login
        self.driver.get('http://localhost:8091/logout')
        self.login("invalid_user", "invalid_pass")
        self.assertIn("Login failed", self.driver.page_source)

    def test_book_search(self):
        # Login and navigate to the Dashboard
        self.login("user1", "pass1")
        self.assertIn("Dashboard", self.driver.title)

        # Search for a valid book
        self.driver.find_element(By.NAME, 'query').send_keys("The Great Adventure")
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()
        time.sleep(1)
        self.assertIn("The Great Adventure", self.driver.page_source)

        # Search for a non-existent book
        self.driver.find_element(By.NAME, 'query').clear()
        self.driver.find_element(By.NAME, 'query').send_keys("NonExistentBook")
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()
        time.sleep(1)
        self.assertIn("No books found", self.driver.page_source)

    def test_view_book_details(self):
        # Login and navigate to the Dashboard
        self.login("user1", "pass1")
        self.assertIn("Dashboard", self.driver.title)

        # Click on a book to view details
        self.driver.find_element(By.LINK_TEXT, 'The Great Adventure').click()
        self.assertIn("The Great Adventure", self.driver.title)
        self.assertIn("Alice Wonderland", self.driver.page_source)

    def test_add_book_to_reading_list(self):
        # Login and navigate to the Dashboard
        self.login("user1", "pass1")
        self.assertIn("Dashboard", self.driver.title)

        # Navigate to book details and add to reading list
        self.driver.find_element(By.LINK_TEXT, 'The Great Adventure').click()
        self.driver.find_element(By.XPATH, '//button[text()="Add to Reading List"]').click()
        time.sleep(1)
        self.assertIn("added to your reading list", self.driver.page_source)

        # Verify in reading list
        self.driver.find_element(By.LINK_TEXT, 'My Reading List').click()
        self.assertIn("The Great Adventure", self.driver.page_source)

    def test_view_and_manage_reading_list(self):
        # Login and navigate to the Reading List
        self.login("user1", "pass1")
        self.driver.find_element(By.LINK_TEXT, 'My Reading List').click()
        self.assertIn("My Reading List", self.driver.title)

        # Test removing a book (not implemented in the codebase)
        self.fail("Remove book from reading list functionality not implemented")

    def test_user_logout(self):
        # Login and logout
        self.login("user1", "pass1")
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        self.assertIn("Login", self.driver.title)

        # Attempt to access dashboard after logout
        self.driver.get('http://localhost:8091/dashboard')
        self.assertIn("Login", self.driver.title)

    def test_local_data_storage(self):
        # Test data persistence (not fully testable with current codebase)
        self.fail("Local data storage persistence not fully testable")

if __name__ == '__main__':
    unittest.main()
