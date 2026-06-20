import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestBookWormSearch(unittest.TestCase):

    def setUp(self):
        # Start the application
        self.process = subprocess.Popen(['python', 'main.py'])
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:8093/') 

    def tearDown(self):
        # Close the web driver session and terminate the application
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method to perform login
        self.driver.find_element(By.LINK_TEXT, 'Login').click()
        self.driver.find_element(By.ID, 'username').send_keys(username)
        self.driver.find_element(By.ID, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//input[@value="Login"]').click()
        time.sleep(1)  # Wait for the next page to load

    def test_user_registration(self):
        # Navigate to the Registration Page
        self.driver.find_element(By.LINK_TEXT, 'Register').click()
        self.assertIn("Register", self.driver.title)

        # Register a new user
        new_username = "new_user"
        new_password = "new_password"
        self.driver.find_element(By.ID, 'username').send_keys(new_username)
        self.driver.find_element(By.ID, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//input[@value="Register"]').click()
        time.sleep(1)

        # Check for registration success message
        self.assertIn("Registration successful!", self.driver.page_source)

        # Attempt to register with an existing username
        self.driver.find_element(By.LINK_TEXT, 'Register').click()
        self.driver.find_element(By.ID, 'username').send_keys(new_username)
        self.driver.find_element(By.ID, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//input[@value="Register"]').click()
        time.sleep(1)

        # Check for error message
        self.assertIn("Username already exists", self.driver.page_source)

    def test_user_login(self):
        # Navigate to the Login Page
        self.driver.find_element(By.LINK_TEXT, 'Login').click()
        self.assertIn("Login", self.driver.title)

        # Enter valid credentials
        self.login("user1", "password123")
        self.assertIn("Dashboard", self.driver.title)

        # Logout to test invalid login
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()

        # Enter invalid credentials
        self.login("user1", "wrongpassword")
        self.assertIn("Invalid username or password", self.driver.page_source)

    def test_book_search(self):
        # Login and navigate to the Dashboard
        self.login("user1", "password123")
        self.assertIn("Dashboard", self.driver.title)

        # Search for a valid book title
        self.driver.find_element(By.NAME, 'query').send_keys("The Great Adventure")
        self.driver.find_element(By.XPATH, '//input[@value="Search"]').click()
        time.sleep(1)
        self.assertIn("The Great Adventure", self.driver.page_source)

        # Search for a non-existent book
        self.driver.find_element(By.NAME, 'query').clear()
        self.driver.find_element(By.NAME, 'query').send_keys("NonExistentBook")
        self.driver.find_element(By.XPATH, '//input[@value="Search"]').click()
        time.sleep(1)
        self.assertIn("No books found", self.driver.page_source)

    def test_view_book_details(self):
        # Login and navigate to the Dashboard
        self.login("user1", "password123")
        self.assertIn("Dashboard", self.driver.title)

        # Click on a book to view details
        self.driver.find_element(By.LINK_TEXT, 'The Great Adventure').click()
        self.assertIn("The Great Adventure", self.driver.title)
        self.assertIn("Alice Wonderland", self.driver.page_source)
        self.assertIn("A thrilling journey", self.driver.page_source)

    def test_add_book_to_reading_list(self):
        # Login and navigate to the Dashboard
        self.login("user1", "password123")
        self.assertIn("Dashboard", self.driver.title)

        # Add a book to the reading list
        self.driver.find_element(By.LINK_TEXT, 'The Great Adventure').click()
        self.driver.find_element(By.XPATH, '//button[text()="Add to Reading List"]').click()
        time.sleep(1)
        self.assertIn("added to your reading list", self.driver.page_source)

        # Verify the book is in the reading list
        self.driver.find_element(By.LINK_TEXT, 'My Reading List').click()
        self.assertIn("The Great Adventure", self.driver.page_source)

    def test_view_and_manage_reading_list(self):
        # Login and navigate to the Reading List
        self.login("user1", "password123")
        self.driver.find_element(By.LINK_TEXT, 'My Reading List').click()
        self.assertIn("My Reading List", self.driver.title)

        # Remove a book from the reading list
        self.driver.find_element(By.XPATH, '//button[text()="Remove"]').click()
        time.sleep(1)
        self.assertIn("removed from your reading list", self.driver.page_source)

    def test_user_logout(self):
        # Login and logout
        self.login("user1", "password123")
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        self.assertIn("Login", self.driver.title)

        # Attempt to access the Dashboard after logout
        self.driver.get('http://localhost:8093/dashboard')
        self.assertIn("Login", self.driver.title)

    def test_local_data_storage(self):
        # Login, add a book to the reading list, and logout
        self.login("user1", "password123")
        self.driver.find_element(By.LINK_TEXT, 'The Great Adventure').click()
        self.driver.find_element(By.XPATH, '//button[text()="Add to Reading List"]').click()
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()

        # Log back in and verify the book is still in the reading list
        self.login("user1", "password123")
        self.driver.find_element(By.LINK_TEXT, 'My Reading List').click()
        self.assertIn("The Great Adventure", self.driver.page_source)

        # Modify the reading list and verify changes
        self.driver.find_element(By.XPATH, '//button[text()="Remove"]').click()
        time.sleep(1)
        self.assertNotIn("The Great Adventure", self.driver.page_source)

if __name__ == '__main__':
    unittest.main()
