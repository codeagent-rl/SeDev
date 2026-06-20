import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess

class TestCulturalStorytellerApp(unittest.TestCase):

    def setUp(self):
        # Start the application
        self.process = subprocess.Popen(['python', 'D:/Project/Datasets/SD-bench/codebase/website/CulturalStoryteller/app.py'])
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:5000/')

    def tearDown(self):
        # Close the web driver session
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method to perform login
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()

    def test_1user_registration(self):
        # Functionality 1: User Registration
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()

        # Verify Registration Page
        self.assertIn("Register", self.driver.title)

        # Register new user
        new_username = "new_user"
        new_password = "new_password"
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()

        # Verify redirection to login page
        self.assertIn("Login", self.driver.title)

        # Attempt to register with existing username
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()

        # Verify error message
        error_message = self.driver.find_element(By.CLASS_NAME, 'error-message').text
        self.assertIn("Username already exists", error_message)

    def test_2user_login(self):
        # Functionality 2: User Login
        self.driver.find_element(By.LINK_TEXT, 'Login').click()

        # Verify Login Page
        self.assertIn("Login", self.driver.title)

        # Valid login
        self.login("user1", "pass1")
        self.assertIn("Dashboard", self.driver.title)

        # Invalid login
        self.driver.get('http://localhost:5000/login')
        self.login("invalid_user", "invalid_pass")
        error_message = self.driver.find_element(By.CLASS_NAME, 'error-message').text
        self.assertIn("Invalid username or password", error_message)

    def test_3explore_stories_on_dashboard(self):
        # Functionality 3: Explore Stories on the Dashboard Page
        self.login("user1", "pass1")

        # Verify stories are displayed
        stories = self.driver.find_elements(By.CLASS_NAME, 'story-card')
        self.assertGreater(len(stories), 0, "No stories found on the Dashboard.")

        # Click on a story title
        stories[0].find_element(By.TAG_NAME, 'a').click()
        self.assertIn("Story Details", self.driver.title)

    def test_4search_for_stories(self):
        # Functionality 4: Search for Stories
        self.login("user1", "pass1")

        # Search by keyword
        self.driver.find_element(By.NAME, 'search').send_keys("Dragon")
        self.driver.find_element(By.XPATH, '//button[text()="Apply Filters"]').click()
        stories = self.driver.find_elements(By.CLASS_NAME, 'story-card')
        self.assertGreater(len(stories), 0, "No stories found with the keyword 'Dragon'.")

        # Search by culture
        self.driver.find_element(By.NAME, 'culture').send_keys("Chinese")
        self.driver.find_element(By.XPATH, '//button[text()="Apply Filters"]').click()
        stories = self.driver.find_elements(By.CLASS_NAME, 'story-card')
        self.assertGreater(len(stories), 0, "No stories found for the culture 'Chinese'.")

    def test_5view_story_details(self):
        # Functionality 5: View Story Details
        self.login("user1", "pass1")

        # Click on a story
        self.driver.find_elements(By.CLASS_NAME, 'story-card')[0].find_element(By.TAG_NAME, 'a').click()

        # Verify Story Details Page
        self.assertIn("Story Details", self.driver.title)

        # Check for 'Bookmark' button
        bookmark_button = self.driver.find_element(By.XPATH, '//button[text()="Add to Bookmarks"]')
        self.assertIsNotNone(bookmark_button)

    def test_6bookmark_stories(self):
        # Functionality 6: Bookmark Stories
        self.login("user1", "pass1")

        # Navigate to a story and bookmark it
        self.driver.find_elements(By.CLASS_NAME, 'story-card')[0].find_element(By.TAG_NAME, 'a').click()
        self.driver.find_element(By.XPATH, '//button[text()="Add to Bookmarks"]').click()

        # Verify bookmark confirmation
        confirmation_message = self.driver.find_element(By.CLASS_NAME, 'flash-message').text
        self.assertIn("added to your bookmarks", confirmation_message)

        # Navigate to Bookmarks Page
        self.driver.find_element(By.LINK_TEXT, 'Bookmarks').click()
        self.assertIn("My Bookmarks", self.driver.title)

    def test_7view_and_manage_bookmarked_stories(self):
        # Functionality 7: View and Manage Bookmarked Stories
        self.login("user1", "pass1")

        # Navigate to Bookmarks Page
        self.driver.find_element(By.LINK_TEXT, 'Bookmarks').click()

        # Verify bookmarked stories are displayed
        bookmarked_stories = self.driver.find_elements(By.CLASS_NAME, 'story-card')
        self.assertGreater(len(bookmarked_stories), 0, "No bookmarked stories found.")

        # Remove a story from bookmarks
        bookmarked_stories[0].find_element(By.XPATH, '//button[text()="Remove"]').click()
        confirmation_message = self.driver.find_element(By.CLASS_NAME, 'flash-message').text
        self.assertIn("removed from your bookmarks", confirmation_message)

    def test_8user_logout(self):
        # Functionality 8: User Logout
        self.login("user1", "pass1")

        # Logout
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        self.assertIn("Login", self.driver.title)

        # Attempt to access Dashboard Page
        self.driver.get('http://localhost:5000/dashboard')
        self.assertIn("Login", self.driver.title)

    def test_9local_data_storage(self):
        # Functionality 9: Local Data Storage
        # This functionality requires manual verification of data files
        self.fail("Local data storage functionality requires manual verification.")

if __name__ == '__main__':
    unittest.main()
