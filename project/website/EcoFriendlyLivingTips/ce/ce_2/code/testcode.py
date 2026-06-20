import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestEcoConnectApp(unittest.TestCase):

    def setUp(self):
        # Start the Flask app
        self.process = subprocess.Popen(['python', 'main.py'])
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:8089/')

    def tearDown(self):
        # Close the web driver session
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
        new_email = "new_user@example.com"

        # Input username, password, and email for registration
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.NAME, 'email').send_keys(new_email)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify the user is redirected to the login page
        self.assertIn("Login", self.driver.title)

    def test_view_introduction(self):
        # Functionalities 4: Test viewing introduction after logging in
        self.login("admin", "admin123")

        # Verify that the Dashboard Page shows introduction content
        self.assertIn("Your Hub for Sustainable Living", self.driver.page_source)

    def test_view_and_submit_tips(self):
        # Functionalities 5: Test viewing and submitting eco-friendly tips
        self.login("admin", "admin123")

        # Navigate to Tips Page
        self.driver.find_element(By.LINK_TEXT, 'Eco-Tips').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Tips Page shows tips
        self.assertIn("Eco-Friendly Tips", self.driver.page_source)

        # Submit a new tip
        self.driver.find_element(By.LINK_TEXT, 'Add New Tip').click()
        time.sleep(1)  # Wait for the next page to load

        tip_title = "New Eco Tip"
        tip_content = "This is a new eco-friendly tip."

        # Fill out the new tip form
        self.driver.find_element(By.NAME, 'title').send_keys(tip_title)
        self.driver.find_element(By.NAME, 'content').send_keys(tip_content)
        self.driver.find_element(By.XPATH, '//button[text()="Submit Tip"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the new tip is displayed on the Tips Page
        self.assertIn(tip_title, self.driver.page_source)

    def test_access_and_add_resources(self):
        # Functionalities 6: Test accessing and adding external resources
        self.login("admin", "admin123")

        # Navigate to Resources Page
        self.driver.find_element(By.LINK_TEXT, 'Resources').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Resources Page shows resources
        self.assertIn("Eco-Friendly Resources", self.driver.page_source)

        # Add a new resource
        self.driver.find_element(By.LINK_TEXT, 'Add New Resource').click()
        time.sleep(1)  # Wait for the next page to load

        resource_title = "New Resource"
        resource_url = "https://example.com"
        resource_description = "This is a new resource."

        # Fill out the new resource form
        self.driver.find_element(By.NAME, 'title').send_keys(resource_title)
        self.driver.find_element(By.NAME, 'url').send_keys(resource_url)
        self.driver.find_element(By.NAME, 'description').send_keys(resource_description)
        self.driver.find_element(By.XPATH, '//button[text()="Submit Resource"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the new resource is displayed on the Resources Page
        self.assertIn(resource_title, self.driver.page_source)

    def test_participate_in_forum(self):
        # Functionalities 7: Test participating in the community forum
        self.login("admin", "admin123")

        # Navigate to Forum Page
        self.driver.find_element(By.LINK_TEXT, 'Community Forum').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Forum Page shows posts
        self.assertIn("Community Forum", self.driver.page_source)

        # Submit a new forum post
        self.driver.find_element(By.LINK_TEXT, 'Create New Post').click()
        time.sleep(1)  # Wait for the next page to load

        post_title = "New Forum Post"
        post_content = "This is a new forum post."

        # Fill out the new forum post form
        self.driver.find_element(By.NAME, 'title').send_keys(post_title)
        self.driver.find_element(By.NAME, 'content').send_keys(post_content)
        self.driver.find_element(By.XPATH, '//button[text()="Submit Post"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the new post is displayed on the Forum Page
        self.assertIn(post_title, self.driver.page_source)

    def test_profile_management(self):
        # Functionalities 8: Test profile management
        self.login("admin", "admin123")

        # Navigate to Profile Page
        self.driver.find_element(By.LINK_TEXT, 'Profile').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Profile Page shows current profile information
        self.assertIn("Your Profile", self.driver.page_source)

        # Update profile information
        new_email = "updated_admin@example.com"
        new_bio = "Updated bio for admin."

        self.driver.find_element(By.NAME, 'email').clear()
        self.driver.find_element(By.NAME, 'email').send_keys(new_email)
        self.driver.find_element(By.NAME, 'bio').clear()
        self.driver.find_element(By.NAME, 'bio').send_keys(new_bio)
        self.driver.find_element(By.XPATH, '//button[text()="Update Profile"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the profile information is updated
        self.assertIn("Profile updated successfully!", self.driver.page_source)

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
        self.login("admin", "admin123")

        # Navigate to Contact Page
        self.driver.find_element(By.LINK_TEXT, 'Contact Support').click()
        time.sleep(1)  # Wait for the next page to load

        # Fill out the contact form
        contact_name = "Admin"
        contact_email = "admin@example.com"
        contact_subject = "Support Request"
        contact_message = "This is a support request message."

        self.driver.find_element(By.NAME, 'name').send_keys(contact_name)
        self.driver.find_element(By.NAME, 'email').send_keys(contact_email)
        self.driver.find_element(By.NAME, 'subject').send_keys(contact_subject)
        self.driver.find_element(By.NAME, 'message').send_keys(contact_message)
        self.driver.find_element(By.XPATH, '//button[text()="Send Message"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the message is sent successfully
        self.assertIn("Your message has been sent!", self.driver.page_source)

if __name__ == '__main__':
    unittest.main()
