import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess

class TestDigitalStorytellingPlatform(unittest.TestCase):

    def setUp(self):
        # Initialize the webdriver and open the login page
        self.process = subprocess.Popen(['python', 'app.py'])
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:5000/login')

    def tearDown(self):
        # Close the web driver session
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method to perform login
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Log In"]').click()

    def test_1_user_login(self):
        # Functionalities 1: Test user login functionality
        self.login("testuser1", "password1")

        # Verify that the Story Creation Page has loaded
        self.assertIn("Story Creation", self.driver.title)

    def test_2_navigate_to_registration(self):
        # Functionalities 2: Test navigation to the Registration Page
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()

        # Verify that the Registration Page has loaded
        self.assertIn("Register", self.driver.title)

    def test_3_user_registration(self):
        # Functionalities 3: Test user registration functionality
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()

        new_username = "new_user"
        new_password = "new_password"
        new_email = "new_user@example.com"

        # Input username, password, and email for registration
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.NAME, 'email').send_keys(new_email)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()

        # Verify the user is redirected to the login page with a success message
        self.assertIn("Login", self.driver.title)
        self.assertIn("Registration successful! Please log in.", self.driver.page_source)

    def test_4_creating_new_story(self):
        # Functionalities 4: Test creating a new story
        self.login("testuser1", "password1")

        # Enter a valid story title and content
        story_title = "My New Story"
        story_content = "This is the content of my new story."

        self.driver.find_element(By.NAME, 'title').send_keys(story_title)
        self.driver.find_element(By.NAME, 'content').send_keys(story_content)
        self.driver.find_element(By.XPATH, '//button[text()="Save Story"]').click()

        # Verify that the new story is saved and displayed
        self.assertIn(story_title, self.driver.page_source)

    def test_5_saving_story(self):
        # Functionalities 5: Test saving a story
        self.login("testuser1", "password1")

        # Enter a valid story title and content
        story_title = "Another Story"
        story_content = "This is the content of another story."

        self.driver.find_element(By.NAME, 'title').send_keys(story_title)
        self.driver.find_element(By.NAME, 'content').send_keys(story_content)
        self.driver.find_element(By.XPATH, '//button[text()="Save Story"]').click()

        # Verify that the story is saved and reflects the latest changes
        self.assertIn(story_title, self.driver.page_source)

    def test_6_editing_story(self):
        # Functionalities 6: Test editing a story
        self.login("testuser1", "password1")

        # Load an existing story and change the title and content
        self.driver.find_element(By.XPATH, '//button[text()="Edit"]').click()
        edited_title = "Edited Story Title"
        edited_content = "Edited content of the story."

        self.driver.find_element(By.NAME, 'title').clear()
        self.driver.find_element(By.NAME, 'title').send_keys(edited_title)
        self.driver.find_element(By.NAME, 'content').clear()
        self.driver.find_element(By.NAME, 'content').send_keys(edited_content)
        self.driver.find_element(By.XPATH, '//button[text()="Save Story"]').click()

        # Verify that the story is edited and saved with updated information
        self.assertIn(edited_title, self.driver.page_source)

    def test_7_navigating_application(self):
        # Functionalities 7: Test navigating the application
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()

        # Verify that the registration page loads successfully
        self.assertIn("Register", self.driver.title)

if __name__ == '__main__':
    unittest.main()
