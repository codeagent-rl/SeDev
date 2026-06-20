import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import subprocess
import time

class TestFreelancerMarketplaceApp(unittest.TestCase):

    def setUp(self):
        # Start the web server
        self.process = subprocess.Popen(['python', 'app.py'])
        time.sleep(1)  # Ensure the server has time to start

        # Initialize the Selenium WebDriver
        self.driver = webdriver.Chrome()
        self.driver.implicitly_wait(10)  # Wait up to 10 seconds for elements to appear

    def tearDown(self):
        # Terminate the server and close the web driver session
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method for logging in
        self.driver.get('http://localhost:5000/')  # Navigate to login page
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()

    def test_login(self):
        # Functionalities 1: Test user login functionality
        self.login("alice", "password123")

        # Verify that the user is redirected to the home page
        welcome_message = self.driver.find_element(By.XPATH, "//h2[contains(text(),'Welcome')]").text
        self.assertIn("Welcome, alice", welcome_message)

    def test_navigate_to_registration(self):
        # Functionalities 2: Test navigation to the Registration Page
        self.driver.get('http://localhost:5000/')
        self.driver.find_element(By.LINK_TEXT, 'Register').click()

        # Verify that the Registration Page has loaded
        register_page_heading = self.driver.find_element(By.XPATH, "//h2").text
        self.assertEqual("Register", register_page_heading)

    def test_registration(self):
        # Functionalities 3: Test user registration functionality
        self.driver.get('http://localhost:5000/')
        self.driver.find_element(By.LINK_TEXT, 'Register').click()

        self.driver.find_element(By.NAME, 'username').send_keys("newuser")
        self.driver.find_element(By.NAME, 'password').send_keys("newpass123")
        self.driver.find_element(By.NAME, 'email').send_keys("newuser@example.com")
        self.driver.find_element(By.XPATH, '//button[text()="Create Account"]').click()

        # Verify successful registration message
        WebDriverWait(self.driver, 10).until(
            EC.text_to_be_present_in_element((By.CLASS_NAME, "alert"), "Registration successful")
        )
        success_message = self.driver.find_element(By.CLASS_NAME, "alert").text
        self.assertIn("Registration successful", success_message)

    def test_access_home_page(self):
        # Functionalities 4: Accessing Home Page after Login
        self.login("alice", "password123")

        # Verify that the home page displays a welcome message and search options
        welcome_message = self.driver.find_element(By.XPATH, "//h2[contains(text(),'Welcome')]")
        self.assertIsNotNone(welcome_message)

        search_box = self.driver.find_element(By.NAME, 'q')
        self.assertIsNotNone(search_box)

    def test_search_freelancers(self):
        # Functionalities 5: Searching for Freelancers
        self.login("alice", "password123")
        
        self.driver.find_element(By.NAME, 'q').send_keys("John")
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()
        
        # Verify the search results
        result = self.driver.find_element(By.XPATH, "//h3[contains(text(),'Search Results')]")
        self.assertIsNotNone(result)

    def test_view_freelancer_profile(self):
        # Functionalities 6: Viewing Freelancer Profiles
        self.login("alice", "password123")
        
        self.driver.find_element(By.NAME, 'q').send_keys("John Doe")
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()
        self.driver.find_element(By.LINK_TEXT, 'View Freelancer Details').click()

        # Verify that the freelancer profile page loads
        profile_heading = self.driver.find_element(By.XPATH, "//h2").text
        self.assertEqual("Freelancer Profile", profile_heading)

    def test_manage_projects(self):
        # Functionalities 7: Managing Projects
        self.login("alice", "password123")
        
        self.driver.find_element(By.LINK_TEXT, 'Manage All Projects').click()

        # Verify that user is redirected to the project management page
        page_heading = self.driver.find_element(By.XPATH, "//h2").text
        self.assertEqual("All Projects", page_heading)

    def test_create_new_project(self):
        # Functionalities 8: Creating a New Project
        self.login("alice", "password123")
        
        self.driver.find_element(By.LINK_TEXT, 'Manage All Projects').click()
        self.driver.find_element(By.LINK_TEXT, 'Create New Project').click()

        self.driver.find_element(By.NAME, 'name').send_keys("New Project")
        self.driver.find_element(By.NAME, 'description').send_keys("This is a test project.")
        self.driver.find_element(By.NAME, 'freelancer_id').send_keys("1")
        self.driver.find_element(By.XPATH, '//button[text()="Create Project"]').click()

        # Verify the project creation success message
        success_message = self.driver.find_element(By.CLASS_NAME, "alert").text
        self.assertIn("Project created successfully", success_message)

    def test_view_project_lists(self):
        # Functionalities 9: Viewing Project Lists
        self.login("alice", "password123")
        
        self.driver.find_element(By.LINK_TEXT, 'Manage All Projects').click()

        # Verify the list of all available projects is displayed
        projects_list = self.driver.find_element(By.XPATH, "//h2[contains(text(),'All Projects')]")
        self.assertIsNotNone(projects_list)

    def test_profile_management(self):
        # Functionalities 10: Profile Management
        self.login("alice", "password123")
        
        self.driver.find_element(By.LINK_TEXT, 'Profile Management').click()

        # Verify profile details for editing
        username_field = self.driver.find_element(By.NAME, 'username')
        self.assertEqual(username_field.get_attribute('value'), "alice")

        # Test updating user profile
        self.driver.find_element(By.NAME, 'username').clear()
        self.driver.find_element(By.NAME, 'username').send_keys("alice_updated")
        self.driver.find_element(By.NAME, 'email').clear()
        self.driver.find_element(By.NAME, 'email').send_keys("alice_updated@example.com")
        self.driver.find_element(By.XPATH, '//button[text()="Update Profile"]').click()

        # Verify profile update success message
        success_message = self.driver.find_element(By.CLASS_NAME, "alert").text
        self.assertIn("Profile updated successfully", success_message)

    def test_update_user_profile(self):
        # Functionalities 11: Updating the User Profile
        self.login("alice", "password123")
        
        self.driver.find_element(By.LINK_TEXT, 'Profile Management').click()

        # Update profile
        self.driver.find_element(By.NAME, 'username').clear()
        self.driver.find_element(By.NAME, 'username').send_keys("alice_new")
        self.driver.find_element(By.NAME, 'email').clear()
        self.driver.find_element(By.NAME, 'email').send_keys("alice_new@example.com")
        self.driver.find_element(By.XPATH, '//button[text()="Update Profile"]').click()

        # Verify that the profile is updated
        success_message = self.driver.find_element(By.CLASS_NAME, "alert").text
        self.assertIn("Profile updated successfully", success_message)

if __name__ == '__main__':
    unittest.main()
