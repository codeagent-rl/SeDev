import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestBookWormSearchApp(unittest.TestCase):

    def setUp(self):
        # Start the application
        self.process = subprocess.Popen(['python', 'D:/Project/Datasets/SD-bench/codebase/website/BookWormSearch/src/app.py'])
        time.sleep(1)  # Allow some time for the server to start

        # Initialize WebDriver
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:5000')  # Main entry point

    def tearDown(self):
        # Close the WebDriver session and stop the application
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Log In"]').click()
        time.sleep(1)  # Wait for navigation

    def test_1user_registration(self):
        # Navigate to Registration Page
        self.driver.find_element(By.LINK_TEXT, 'Register').click()

        # Perform Registration
        self.driver.find_element(By.NAME, 'username').send_keys('new_user')
        self.driver.find_element(By.NAME, 'password').send_keys('new_password')
        self.driver.find_element(By.NAME, 'password2').send_keys('new_password')
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)

        # Verify Registration
        self.assertIn('Registration successful', self.driver.page_source)

        # Attempt to register with an existing username
        self.driver.find_element(By.NAME, 'username').send_keys('new_user')
        self.driver.find_element(By.NAME, 'password').send_keys('new_password')
        self.driver.find_element(By.NAME, 'password2').send_keys('new_password')
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)

        # Verify error message
        self.assertIn('Username already exists', self.driver.page_source)

    def test_user_login(self):
        # Ensure login page load
        login_page = self.driver.find_element(By.TAG_NAME, 'h2').text
        self.assertEqual(login_page, "Login")

        # Perform login
        self.login('user', 'test')

        # Verify redirection to Dashboard
        self.assertIn("Dashboard", self.driver.page_source)

        # Attempt Login with invalid credentials
        self.driver.find_element(By.NAME, 'username').send_keys('wrong_user')
        self.driver.find_element(By.NAME, 'password').send_keys('wrong_password')
        self.driver.find_element(By.XPATH, '//button[text()="Log In"]').click()
        time.sleep(1)

        # Verify error message
        self.assertIn('Invalid username or password', self.driver.page_source)

    def test_book_search(self):
        # Login to access dashboard
        self.login('user', 'test')

        # Verify search bar presence
        self.assertTrue(self.driver.find_element(By.NAME,'q'))

        # Search for '1984'
        self.driver.find_element(By.NAME, 'q').send_keys('1984')
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()
        time.sleep(1)

        # Verify search result
        self.assertIn('1984', self.driver.page_source)

        # Invalid search - non-existing keyword
        self.driver.find_element(By.NAME, 'q').clear()
        self.driver.find_element(By.NAME, 'q').send_keys('non_existing_book')
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()
        time.sleep(1)

        # Verify no result found message
        self.assertIn('No results found', self.driver.page_source)

    def test_view_book_details(self):
        self.login('user', 'test')

        # Click on a book title
        self.driver.find_element(By.LINK_TEXT, '1984').click()
        time.sleep(1)

        # Verify book details page
        self.assertIn('1984', self.driver.page_source)
        self.assertIn('George Orwell', self.driver.page_source)
        self.assertIn('Dystopian novel about totalitarian regime and surveillance', self.driver.page_source)

    def test_add_book_to_reading_list(self):
        self.login('user', 'test')

        # Go to book details and add to reading list
        self.driver.find_element(By.LINK_TEXT, '1984').click()
        time.sleep(1)
        self.driver.find_element(By.XPATH, '//button[text()="Add to Reading List"]').click()
        time.sleep(1)

        # Verify success message and reading list page for addition
        self.assertIn('1984 has been added to your reading list', self.driver.page_source)
        self.driver.find_element(By.LINK_TEXT, 'Reading List').click()
        time.sleep(1)
        self.assertIn('1984', self.driver.page_source)

    def test_view_and_manage_reading_list(self):
        self.login('user', 'test')

        # Navigate to Reading List
        self.driver.find_element(By.LINK_TEXT, 'Reading List').click()
        time.sleep(1)

        # Verify reading list content
        self.assertIn('Your Reading List', self.driver.page_source)

        # Remove a book from the reading list
        self.driver.find_element(By.XPATH, '//button[text()="Remove"]').click()
        time.sleep(1)
        self.assertNotIn('1984', self.driver.page_source)

    def test_user_logout(self):
        self.login('user', 'test')

        # Perform Logout
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        time.sleep(1)

        # Verify redirection to login
        self.assertIn("Login", self.driver.page_source)

        # Attempt to access Dashboard after logout
        self.driver.get('http://localhost:5000/dashboard')
        time.sleep(1)
        self.assertIn('Login', self.driver.page_source)

    def test_local_data_storage(self):
        self.login('user', 'test')

        # Add a book to reading list
        self.driver.find_element(By.LINK_TEXT, '1984').click()
        time.sleep(1)
        self.driver.find_element(By.XPATH, '//button[text()="Add to Reading List"]').click()
        time.sleep(1)

        # Logout and login again
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        time.sleep(1)
        self.login('user', 'test')

        # Navigate to reading list and verify persistence of data
        self.driver.find_element(By.LINK_TEXT, 'Reading List').click()
        time.sleep(1)
        self.assertIn('1984', self.driver.page_source)

        # Modify the reading list: Remove all
        self.driver.find_element(By.XPATH, '//button[text()="Clear Reading List"]').click()
        time.sleep(1)
        self.assertNotIn('1984', self.driver.page_source)

if __name__ == '__main__':
    unittest.main()
