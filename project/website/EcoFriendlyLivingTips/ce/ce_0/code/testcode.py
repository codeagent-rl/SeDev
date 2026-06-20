import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestEcoConnectApp(unittest.TestCase):

    def setUp(self):
        # Start the application
        self.process = subprocess.Popen(['python', 'main.py'])
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:8087/')

    def tearDown(self):
        # Close the web driver session and terminate the application
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method to perform login
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()
        time.sleep(1)  # Wait for the next page to load

    def test_user_login(self):
        # Functionalities 1: Test user login functionality
        self.login("admin", "admin123")

        # Verify that the Dashboard Page has loaded
        self.assertIn("Dashboard", self.driver.title)

    def test_navigate_to_registration(self):
        # Functionalities 2: Test navigation to the Registration Page
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Registration Page has loaded
        self.assertIn("Register", self.driver.title)

    def test_user_registration(self):
        # Functionalities 3: Test user registration functionality
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        time.sleep(1)  # Wait for the next page to load

        new_username = "new_user"
        new_password = "new_password"
        email = "new_user@example.com"

        # Input username, password, and email for registration
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.NAME, 'email').send_keys(email)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify the user is redirected to the login page
        self.assertIn("Login", self.driver.title)

    def test_view_introduction(self):
        # Functionalities 4: Test viewing introduction to eco-friendly living
        self.login("admin", "admin123")

        # Verify that the Dashboard Page shows introduction content
        self.assertIn("Welcome to EcoConnect", self.driver.page_source)

    def test_view_and_submit_tips(self):
        # Functionalities 5: Test viewing and submitting eco-friendly living tips
        self.login("admin", "admin123")

        # Navigate to Tips Page
        self.driver.find_element(By.LINK_TEXT, 'Tips').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that tips are displayed
        self.assertIn("Eco-Friendly Living Tips", self.driver.page_source)

        # Submit a new tip
        self.driver.find_element(By.LINK_TEXT, 'Submit New Tip').click()
        time.sleep(1)  # Wait for the next page to load

        tip_title = "New Eco Tip"
        tip_content = "Use reusable bags to reduce plastic waste."

        self.driver.find_element(By.NAME, 'title').send_keys(tip_title)
        self.driver.find_element(By.NAME, 'content').send_keys(tip_content)
        self.driver.find_element(By.XPATH, '//button[text()="Submit Tip"]').click()
        time.sleep(1)  # Wait for the tip to be submitted

        # Verify that the new tip is displayed
        self.assertIn(tip_title, self.driver.page_source)

    def test_access_and_add_resources(self):
        # Functionalities 6: Test accessing and adding external resources
        self.login("admin", "admin123")

        # Navigate to Resources Page
        self.driver.find_element(By.LINK_TEXT, 'Resources').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that resources are displayed
        self.assertIn("External Resources", self.driver.page_source)

        # Add a new resource
        self.driver.find_element(By.LINK_TEXT, 'Add New Resource').click()
        time.sleep(1)  # Wait for the next page to load

        resource_title = "New Resource"
        resource_url = "https://www.example.com"

        self.driver.find_element(By.NAME, 'title').send_keys(resource_title)
        self.driver.find_element(By.NAME, 'url').send_keys(resource_url)
        self.driver.find_element(By.XPATH, '//button[text()="Add Resource"]').click()
        time.sleep(1)  # Wait for the resource to be added

        # Verify that the new resource is displayed
        self.assertIn(resource_title, self.driver.page_source)

    def test_participate_in_forum(self):
        # Functionalities 7: Test participation in the community forum
        self.login("admin", "admin123")

        # Navigate to Forum Page
        self.driver.find_element(By.LINK_TEXT, 'Forum').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that forum posts are displayed
        self.assertIn("Community Forum", self.driver.page_source)

        # Submit a new forum post
        post_title = "New Forum Post"
        post_content = "This is a new post in the forum."

        self.driver.find_element(By.NAME, 'title').send_keys(post_title)
        self.driver.find_element(By.NAME, 'content').send_keys(post_content)
        self.driver.find_element(By.XPATH, '//button[text()="Submit Post"]').click()
        time.sleep(1)  # Wait for the post to be submitted

        # Verify that the new post is displayed
        self.assertIn(post_title, self.driver.page_source)

    def test_profile_management(self):
        # Functionalities 8: Test profile management
        self.login("admin", "admin123")

        # Navigate to Profile Page
        self.driver.find_element(By.LINK_TEXT, 'Profile').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that profile information is displayed
        self.assertIn("My Profile", self.driver.page_source)

        # Update profile information
        self.driver.find_element(By.LINK_TEXT, 'Edit Profile').click()
        time.sleep(1)  # Wait for the edit page to load

        new_email = "updated_admin@example.com"
        new_bio = "Updated bio information."

        self.driver.find_element(By.NAME, 'email').clear()
        self.driver.find_element(By.NAME, 'email').send_keys(new_email)
        self.driver.find_element(By.NAME, 'bio').clear()
        self.driver.find_element(By.NAME, 'bio').send_keys(new_bio)
        self.driver.find_element(By.XPATH, '//button[text()="Save Changes"]').click()
        time.sleep(1)  # Wait for the changes to be saved

        # Verify that the updated information is displayed
        self.assertIn(new_email, self.driver.page_source)
        self.assertIn(new_bio, self.driver.page_source)

    def test_user_logout(self):
        # Functionalities 9: Test user logout
        self.login("admin", "admin123")

        # Click the Logout button
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the user is redirected to the Login Page
        self.assertIn("Login", self.driver.title)

    def test_contact_support(self):
        # Functionalities 10: Test contact support
        self.driver.find_element(By.LINK_TEXT, 'Contact').click()
        time.sleep(1)  # Wait for the next page to load

        name = "Test User"
        email = "test_user@example.com"
        message = "This is a test message."

        self.driver.find_element(By.NAME, 'name').send_keys(name)
        self.driver.find_element(By.NAME, 'email').send_keys(email)
        self.driver.find_element(By.NAME, 'message').send_keys(message)
        self.driver.find_element(By.XPATH, '//button[text()="Send Message"]').click()
        time.sleep(1)  # Wait for the message to be sent

        # Verify that a confirmation message is displayed
        self.assertIn("Your message has been sent!", self.driver.page_source)

if __name__ == '__main__':
    unittest.main()
