import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestEcoFriendlyLivingTips(unittest.TestCase):

    def setUp(self):
        # Start the application
        self.process = subprocess.Popen(['python', 'D:/Project/Datasets/SD-bench/codebase/website/EcoFriendlyLivingTips/app.py'])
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
        time.sleep(1)  # Wait for the next page to load

    def test_1_user_login(self):
        # Functionalities 1: Test user login functionality
        self.login("admin", "adminpass")

        # Verify that the Home Page has loaded
        self.assertIn("Home", self.driver.title)

    def test_2_navigate_to_registration(self):
        # Functionalities 2: Test navigation to the Registration Page
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Registration Page has loaded
        self.assertIn("Register", self.driver.title)

    def test_3_user_registration(self):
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

    def test_4_view_introduction(self):
        # Functionalities 4: Test viewing introduction after logging in
        self.login("admin", "adminpass")

        # Navigate to Introduction Page
        self.driver.find_element(By.LINK_TEXT, 'Introduction').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Introduction Page has loaded
        self.assertIn("Introduction", self.driver.title)

    def test_5_view_and_submit_tips(self):
        # Functionalities 5: Test viewing and submitting tips
        self.login("admin", "adminpass")

        # Navigate to Tips Page
        self.driver.find_element(By.LINK_TEXT, 'Tips').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Tips Page has loaded
        self.assertIn("Eco-Friendly Tips", self.driver.title)

        # Submit a new tip
        tip_title = "New Eco Tip"
        tip_content = "This is a new eco-friendly tip."
        self.driver.find_element(By.NAME, 'title').send_keys(tip_title)
        self.driver.find_element(By.NAME, 'content').send_keys(tip_content)
        self.driver.find_element(By.XPATH, '//button[text()="Submit Tip"]').click()
        time.sleep(1)  # Wait for the tip to be submitted

        # Verify that the new tip is displayed
        self.assertIn(tip_title, self.driver.page_source)

    def test_6_access_and_add_resources(self):
        # Functionalities 6: Test accessing and adding resources
        self.login("admin", "adminpass")

        # Navigate to Resources Page
        self.driver.find_element(By.LINK_TEXT, 'Resources').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Resources Page has loaded
        self.assertIn("External Resources", self.driver.title)

        # Add a new resource
        resource_title = "New Resource"
        resource_url = "https://newresource.com"
        resource_description = "Description of the new resource."
        self.driver.find_element(By.NAME, 'title').send_keys(resource_title)
        self.driver.find_element(By.NAME, 'url').send_keys(resource_url)
        self.driver.find_element(By.NAME, 'description').send_keys(resource_description)
        self.driver.find_element(By.XPATH, '//button[text()="Add Resource"]').click()
        time.sleep(1)  # Wait for the resource to be added

        # Verify that the new resource is displayed
        self.assertIn(resource_title, self.driver.page_source)

    def test_7_participate_in_forum(self):
        # Functionalities 7: Test participating in the forum
        self.login("admin", "adminpass")

        # Navigate to Forum Page
        self.driver.find_element(By.LINK_TEXT, 'Forum').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Forum Page has loaded
        self.assertIn("Community Forum", self.driver.title)

        # Submit a new forum topic
        topic_title = "New Forum Topic"
        topic_content = "Content of the new forum topic."
        self.driver.find_element(By.NAME, 'title').send_keys(topic_title)
        self.driver.find_element(By.NAME, 'content').send_keys(topic_content)
        self.driver.find_element(By.XPATH, '//button[text()="Start Topic"]').click()
        time.sleep(1)  # Wait for the topic to be submitted

        # Verify that the new topic is displayed
        self.assertIn(topic_title, self.driver.page_source)

    def test_8_profile_management(self):
        # Functionalities 8: Test profile management
        self.login("admin", "adminpass")

        # Navigate to Profile Page
        self.driver.find_element(By.LINK_TEXT, 'Profile').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Profile Page has loaded
        self.assertIn("User Profile", self.driver.title)

        # Update profile information
        new_email = "updated_admin@example.com"
        new_bio = "Updated bio information."
        self.driver.find_element(By.NAME, 'email').clear()
        self.driver.find_element(By.NAME, 'email').send_keys(new_email)
        self.driver.find_element(By.NAME, 'bio').clear()
        self.driver.find_element(By.NAME, 'bio').send_keys(new_bio)
        self.driver.find_element(By.XPATH, '//button[text()="Update Profile"]').click()
        time.sleep(1)  # Wait for the profile to be updated

        # Verify that the updated information is displayed
        self.assertIn(new_email, self.driver.page_source)
        self.assertIn(new_bio, self.driver.page_source)

    def test_9_user_logout(self):
        # Functionalities 9: Test user logout
        self.login("admin", "adminpass")

        # Click the Logout button
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the user is redirected to the Login Page
        self.assertIn("Login", self.driver.title)

    def test_10_contact_support(self):
        # Functionalities 10: Test contact support
        self.driver.find_element(By.LINK_TEXT, 'Contact').click()
        time.sleep(1)  # Wait for the next page to load

        # Fill out the contact form
        contact_name = "Test User"
        contact_email = "testuser@example.com"
        contact_subject = "Test Subject"
        contact_message = "This is a test message."
        self.driver.find_element(By.NAME, 'name').send_keys(contact_name)
        self.driver.find_element(By.NAME, 'email').send_keys(contact_email)
        self.driver.find_element(By.NAME, 'subject').send_keys(contact_subject)
        self.driver.find_element(By.NAME, 'message').send_keys(contact_message)
        self.driver.find_element(By.XPATH, '//button[text()="Send Message"]').click()
        time.sleep(1)  # Wait for the message to be sent

        # Verify that the confirmation message is displayed
        self.assertIn("Your message has been sent", self.driver.page_source)

if __name__ == '__main__':
    unittest.main()
