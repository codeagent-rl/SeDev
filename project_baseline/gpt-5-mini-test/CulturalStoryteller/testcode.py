import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import subprocess
import time


class TestCulturalStorytellerApp(unittest.TestCase):

    def setUp(self):
        # Start the application and initialize the WebDriver
        self.process = subprocess.Popen(['python', 'app.py'])
        # time.sleep(2)  # Allow the server to start
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:5000/')

    def tearDown(self):
        # Close the WebDriver and terminate the application process
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method to perform login
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()

    def test_1_user_registration(self):
        # Test Functionality 1: User Registration
        self.driver.find_element(By.LINK_TEXT, 'Register').click()
        self.assertIn("Register", self.driver.title)

        # Register a new user
        self.driver.find_element(By.NAME, 'username').send_keys("testuser")
        self.driver.find_element(By.NAME, 'password').send_keys("password123")
        self.driver.find_element(By.XPATH, '//button[text()="Create Account"]').click()

        # Verify successful registration
        self.assertIn("Login", self.driver.title)
        self.assertIn("Registration successful", self.driver.page_source)

        # Attempt to register with the same username
        self.driver.find_element(By.LINK_TEXT, 'Register').click()
        self.driver.find_element(By.NAME, 'username').send_keys("testuser")
        self.driver.find_element(By.NAME, 'password').send_keys("password123")
        self.driver.find_element(By.XPATH, '//button[text()="Create Account"]').click()

        # Verify error message for duplicate username
        self.assertIn("Username already exists", self.driver.page_source)

    def test_user_login(self):
        # Test Functionality 2: User Login
        self.driver.find_element(By.NAME, 'username').send_keys("testuser")
        self.driver.find_element(By.NAME, 'password').send_keys("password123")
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()

        # Verify successful login
        self.assertIn("Dashboard", self.driver.title)

        # Attempt login with invalid credentials
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        self.driver.find_element(By.NAME, 'username').send_keys("invaliduser")
        self.driver.find_element(By.NAME, 'password').send_keys("wrongpassword")
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()

        # Verify error message for invalid credentials
        self.assertIn("Invalid username or password", self.driver.page_source)

    def test_explore_stories_dashboard(self):
        # Test Functionality 3: Explore Stories on the Dashboard Page
        self.login("testuser", "password123")
        self.assertIn("Dashboard", self.driver.title)

        # Verify stories are displayed
        stories = self.driver.find_elements(By.CLASS_NAME, 'story')
        self.assertGreater(len(stories), 0, "No stories found on the Dashboard.")

        # Click on a story title
        stories[0].find_element(By.TAG_NAME, 'a').click()
        self.assertIn("Story", self.driver.title)

    def test_search_stories(self):
        # Test Functionality 4: Search for Stories
        self.login("testuser", "password123")

        # Search by keyword
        self.driver.find_element(By.NAME, 'q').send_keys("Rabbit")
        self.driver.find_element(By.NAME, 'q').send_keys(Keys.RETURN)
        self.assertIn("The Moon Rabbit", self.driver.page_source)

        # Search by culture
        self.driver.find_element(By.NAME, 'culture').send_keys("East Asian")
        self.driver.find_element(By.NAME, 'culture').send_keys(Keys.RETURN)
        self.assertIn("The Moon Rabbit", self.driver.page_source)

    def test_view_story_details(self):
        # Test Functionality 5: View Story Details
        self.login("testuser", "password123")

        # Click on a story
        self.driver.find_elements(By.CLASS_NAME, 'story')[0].find_element(By.TAG_NAME, 'a').click()
        self.assertIn("Story", self.driver.title)

        # Verify presence of 'Add to Bookmarks' button
        self.assertTrue(self.driver.find_element(By.XPATH, '//button[text()="Add to Bookmarks"]'))

    def test_bookmark_stories(self):
        # Test Functionality 6: Bookmark Stories
        self.login("testuser", "password123")

        # Add a story to bookmarks
        self.driver.find_elements(By.CLASS_NAME, 'story')[0].find_element(By.TAG_NAME, 'a').click()
        self.driver.find_element(By.XPATH, '//button[text()="Add to Bookmarks"]').click()
        self.assertIn("Story added to bookmarks", self.driver.page_source)

        # Verify the story is listed in bookmarks
        self.driver.find_element(By.LINK_TEXT, 'Bookmarks').click()
        self.assertIn("The Moon Rabbit", self.driver.page_source)

    def test_manage_bookmarked_stories(self):
        # Test Functionality 7: View and Manage Bookmarked Stories
        self.login("testuser", "password123")

        # Navigate to Bookmarks Page
        self.driver.find_element(By.LINK_TEXT, 'Bookmarks').click()
        self.assertIn("Bookmarks", self.driver.title)

        # Remove a story from bookmarks
        self.driver.find_element(By.XPATH, '//button[text()="Remove"]').click()
        self.assertIn("Removed from bookmarks", self.driver.page_source)

    def test_user_logout(self):
        # Test Functionality 8: User Logout
        self.login("testuser", "password123")

        # Logout
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        self.assertIn("Login", self.driver.title)

        # Attempt to access Dashboard after logout
        self.driver.get('http://localhost:5000/dashboard')
        self.assertIn("Login", self.driver.title)


if __name__ == '__main__':
    unittest.main()
