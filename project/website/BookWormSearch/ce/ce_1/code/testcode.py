import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestBookWormSearchApp(unittest.TestCase):

    def setUp(self):
        # Start the Flask app
        self.process = subprocess.Popen(['python', 'main.py'])
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:8092/') 

    def tearDown(self):
        # Close the web driver session
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method to perform login
        self.driver.find_element(By.ID, 'username').send_keys(username)
        self.driver.find_element(By.ID, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()
        time.sleep(1)  # Wait for the next page to load

    def test_user_registration(self):
        # Functionality 1: User Registration
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify Registration Page
        self.assertIn("Register", self.driver.title)

        # Register new user
        new_username = "new_user"
        new_password = "new_password"
        self.driver.find_element(By.ID, 'username').send_keys(new_username)
        self.driver.find_element(By.ID, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify registration success
        self.assertIn("Login", self.driver.title)

        # Attempt to register with existing username
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        time.sleep(1)
        self.driver.find_element(By.ID, 'username').send_keys(new_username)
        self.driver.find_element(By.ID, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)

        # Verify error message for existing username
        self.assertIn("Username already exists", self.driver.page_source)

    def test_user_login(self):
        # Functionality 2: User Login
        self.login("admin", "adminpass")

        # Verify Dashboard Page
        self.assertIn("Dashboard", self.driver.title)

        # Attempt login with invalid credentials
        self.driver.get('http://localhost:8092/')
        self.login("invalid_user", "wrong_pass")

        # Verify error message for invalid login
        self.assertIn("Invalid username or password", self.driver.page_source)

    def test_book_search(self):
        # Functionality 3: Book Search
        self.login("admin", "adminpass")

        # Verify Dashboard Page
        self.assertIn("Dashboard", self.driver.title)

        # Search for a valid book title
        self.driver.find_element(By.NAME, 'query').send_keys("1984")
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()
        time.sleep(1)

        # Verify search results
        self.assertIn("1984", self.driver.page_source)

        # Search for a non-existent keyword
        self.driver.find_element(By.NAME, 'query').clear()
        self.driver.find_element(By.NAME, 'query').send_keys("nonexistent")
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()
        time.sleep(1)

        # Verify no results message
        self.assertIn("No books found", self.driver.page_source)

    def test_view_book_details(self):
        # Functionality 4: View Book Details
        self.login("admin", "adminpass")

        # Navigate to book details
        self.driver.find_element(By.XPATH, '//h3[text()="1984"]').click()
        time.sleep(1)

        # Verify Book Details Page
        self.assertIn("1984 - Book Details", self.driver.title)
        self.assertIn("George Orwell", self.driver.page_source)
        self.assertIn("A dystopian social science fiction novel", self.driver.page_source)

    def test_add_book_to_reading_list(self):
        # Functionality 5: Add Book to Reading List
        self.login("admin", "adminpass")

        # Navigate to book details and add to reading list
        self.driver.find_element(By.XPATH, '//h3[text()="1984"]').click()
        time.sleep(1)
        self.driver.find_element(By.XPATH, '//a[text()="Add to Reading List"]').click()
        time.sleep(1)

        # Verify confirmation message
        self.assertIn("added to your reading list", self.driver.page_source)

        # Navigate to reading list
        self.driver.find_element(By.LINK_TEXT, 'My Reading List').click()
        time.sleep(1)

        # Verify book in reading list
        self.assertIn("1984", self.driver.page_source)

    def test_view_and_manage_reading_list(self):
        # Functionality 6: View and Manage Reading List
        self.login("admin", "adminpass")

        # Navigate to reading list
        self.driver.find_element(By.LINK_TEXT, 'My Reading List').click()
        time.sleep(1)

        # Verify Reading List Page
        self.assertIn("My Reading List", self.driver.title)

        # Remove a book from reading list
        self.fail("Remove book functionality not implemented")

    def test_user_logout(self):
        # Functionality 7: User Logout
        self.login("admin", "adminpass")

        # Logout
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        time.sleep(1)

        # Verify redirected to Login Page
        self.assertIn("Login", self.driver.title)

        # Attempt to access Dashboard after logout
        self.driver.get('http://localhost:8092/dashboard')
        self.assertIn("Login", self.driver.title)

    def test_local_data_storage(self):
        # Functionality 8: Local Data Storage
        self.fail("Local data storage functionality not implemented")

if __name__ == '__main__':
    unittest.main()
