import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess

class TestEcoFriendlyApp(unittest.TestCase):

    def setUp(self):
        # Start the application
        self.process = subprocess.Popen(['python', 'main.py'])
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:8088/login')

    def tearDown(self):
        # Close the web driver session
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method to perform login
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()

    def test_user_login(self):
        # Functionalities 1: Test user login functionality
        self.login("admin", "admin123")

        # Verify that the Dashboard Page has loaded
        self.assertIn("Dashboard", self.driver.title)

    def test_navigate_to_registration(self):
        # Functionalities 2: Test navigation to the Registration Page
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()

        # Verify that the Registration Page has loaded
        self.assertIn("Register", self.driver.title)

    def test_user_registration(self):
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

        # Verify the user is redirected to the login page
        self.assertIn("Login", self.driver.title)

    def test_view_introduction(self):
        # Functionalities 4: Test viewing introduction to eco-friendly living
        self.login("admin", "admin123")

        # Verify that the Dashboard Page shows introduction content
        self.assertIn("EcoFriendlyApp", self.driver.page_source)

    def test_view_and_submit_tips(self):
        # Functionalities 5: Test viewing and submitting eco-friendly living tips
        self.login("admin", "admin123")

        # Navigate to Tips Page
        self.driver.find_element(By.LINK_TEXT, 'Tips').click()

        # Verify that the Tips Page shows tips
        tips = self.driver.find_elements(By.CLASS_NAME, 'tip-card')
        self.assertGreater(len(tips), 0, "No tips found.")

        # Submit a new tip
        self.driver.find_element(By.LINK_TEXT, 'Submit a New Tip').click()
        self.driver.find_element(By.NAME, 'title').send_keys("New Eco Tip")
        self.driver.find_element(By.NAME, 'content').send_keys("Use cloth bags instead of plastic.")
        self.driver.find_element(By.XPATH, '//button[text()="Submit Tip"]').click()

        # Verify that the new tip is displayed
        self.assertIn("New Eco Tip", self.driver.page_source)

    def test_access_and_add_resources(self):
        # Functionalities 6: Test accessing and adding external resources
        self.login("admin", "admin123")

        # Navigate to Resources Page
        self.driver.find_element(By.LINK_TEXT, 'Resources').click()

        # Verify that the Resources Page shows resources
        resources = self.driver.find_elements(By.CLASS_NAME, 'resource-card')
        self.assertGreater(len(resources), 0, "No resources found.")

        # Add a new resource
        self.driver.find_element(By.LINK_TEXT, 'Add a New Resource').click()
        self.driver.find_element(By.NAME, 'title').send_keys("New Resource")
        self.driver.find_element(By.NAME, 'url').send_keys("https://example.com")
        self.driver.find_element(By.NAME, 'description').send_keys("A new eco-friendly resource.")
        self.driver.find_element(By.XPATH, '//button[text()="Add Resource"]').click()

        # Verify that the new resource is displayed
        self.assertIn("New Resource", self.driver.page_source)

    def test_participate_in_forum(self):
        # Functionalities 7: Test participation in the community forum
        self.login("admin", "admin123")

        # Navigate to Forum Page
        self.driver.find_element(By.LINK_TEXT, 'Forum').click()

        # Verify that the Forum Page shows posts
        posts = self.driver.find_elements(By.CLASS_NAME, 'forum-post')
        self.assertGreater(len(posts), 0, "No forum posts found.")

        # Submit a new forum post
        self.driver.find_element(By.LINK_TEXT, 'Create New Post').click()
        self.driver.find_element(By.NAME, 'title').send_keys("New Forum Post")
        self.driver.find_element(By.NAME, 'content').send_keys("This is a new post in the forum.")
        self.driver.find_element(By.XPATH, '//button[text()="Create Post"]').click()

        # Verify that the new post is displayed
        self.assertIn("New Forum Post", self.driver.page_source)

    def test_profile_management(self):
        # Functionalities 8: Test profile management
        self.login("admin", "admin123")

        # Navigate to Profile Page
        self.driver.find_element(By.LINK_TEXT, 'Profile').click()

        # Verify that the Profile Page shows user information
        self.assertIn("admin@example.com", self.driver.page_source)

        # Update profile information
        self.driver.find_element(By.NAME, 'email').clear()
        self.driver.find_element(By.NAME, 'email').send_keys("updated_admin@example.com")
        self.driver.find_element(By.NAME, 'bio').clear()
        self.driver.find_element(By.NAME, 'bio').send_keys("Updated bio information.")
        self.driver.find_element(By.XPATH, '//button[text()="Update Profile"]').click()

        # Verify that the updated profile information is displayed
        self.assertIn("updated_admin@example.com", self.driver.page_source)

    def test_user_logout(self):
        # Functionalities 9: Test user logout
        self.login("admin", "admin123")

        # Click the Logout button
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()

        # Verify that the user is redirected to the Login Page
        self.assertIn("Login", self.driver.title)

    def test_contact_support(self):
        # Functionalities 10: Test contact support functionality
        self.login("admin", "admin123")

        # Navigate to Contact Page
        self.driver.find_element(By.LINK_TEXT, 'Contact').click()

        # Fill out the contact form
        self.driver.find_element(By.NAME, 'subject').send_keys("Support Request")
        self.driver.find_element(By.NAME, 'message').send_keys("I need help with the app.")
        self.driver.find_element(By.XPATH, '//button[text()="Submit Message"]').click()

        # Verify that the confirmation message is displayed
        self.assertIn("Your message has been sent to support!", self.driver.page_source)

if __name__ == '__main__':
    unittest.main()
