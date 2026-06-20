import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestFreelancerMarketplace(unittest.TestCase):

    def setUp(self):
        # Start the application
        self.process = subprocess.Popen(['python', 'app.py'])
        time.sleep(2)  # Allow time for the server to start

        # Initialize the webdriver and open the login page
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:5000/login')

    def tearDown(self):
        # Close the web driver session and stop the application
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
        self.login("user1", "password1")

        # Verify that the Home Page has loaded
        self.assertIn("Welcome, user1!", self.driver.page_source)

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
        self.driver.find_element(By.NAME, 'email').send_keys(new_email)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify the registration confirmation message
        self.assertIn("Registration successful! Please log in.", self.driver.page_source)

    def test_4_access_home_page_after_login(self):
        # Functionalities 4: Test accessing home page after login
        self.login("user1", "password1")

        # Verify that the Home Page has loaded
        self.assertIn("Welcome, user1!", self.driver.page_source)

    def test_5_searching_for_freelancers(self):
        # Functionalities 5: Test searching for freelancers
        self.login("user1", "password1")

        # Enter a valid freelancer name in the search field
        self.driver.find_element(By.NAME, 'query').send_keys("Alice Smith")
        self.driver.find_element(By.XPATH, '//button[text()="Search Freelancers"]').click()
        time.sleep(1)  # Wait for search results to load

        # Verify that search results display freelancers matching the entered name
        self.assertIn("Alice Smith", self.driver.page_source)

    def test_6_viewing_freelancer_profiles(self):
        # Functionalities 6: Test viewing freelancer profiles
        self.login("user1", "password1")

        # Search for a freelancer
        self.driver.find_element(By.NAME, 'query').send_keys("Alice Smith")
        self.driver.find_element(By.XPATH, '//button[text()="Search Freelancers"]').click()
        time.sleep(1)  # Wait for search results to load

        # Click on the "View Freelancer Details" button
        self.driver.find_element(By.XPATH, '//button[text()="View Freelancer Details"]').click()
        time.sleep(1)  # Wait for the profile page to load

        # Verify that the freelancer profile page displays their details
        self.assertIn("Freelancer Profile: Alice Smith", self.driver.page_source)

    def test_7_managing_projects(self):
        # Functionalities 7: Test managing projects
        self.login("user1", "password1")

        # Click on the "Manage All Projects" button
        self.driver.find_element(By.LINK_TEXT, 'Manage All Projects').click()
        time.sleep(1)  # Wait for the project management page to load

        # Verify that the project management page displays all projects
        self.assertIn("Manage Projects", self.driver.title)

    def test_8_creating_a_new_project(self):
        # Functionalities 8: Test creating a new project
        self.login("user1", "password1")

        # Navigate to the Create Project page
        self.driver.find_element(By.LINK_TEXT, 'Manage All Projects').click()
        time.sleep(1)  # Wait for the project management page to load

        # Enter valid project details and submit
        self.driver.find_element(By.NAME, 'project_name').send_keys("New Project")
        self.driver.find_element(By.NAME, 'description').send_keys("Project Description")
        self.driver.find_element(By.NAME, 'assigned_freelancer_id').send_keys("1")
        self.driver.find_element(By.XPATH, '//button[text()="Create Project"]').click()
        time.sleep(1)  # Wait for the project to be created

        # Verify that the project is created successfully
        self.assertIn("New Project", self.driver.page_source)

    def test_9_viewing_project_lists(self):
        # Functionalities 9: Test viewing project lists
        self.login("user1", "password1")

        # Navigate to the project listing page
        self.driver.find_element(By.LINK_TEXT, 'Manage All Projects').click()
        time.sleep(1)  # Wait for the project management page to load

        # Verify that the user is presented with a list of all available projects
        self.assertIn("Current Projects", self.driver.page_source)

    def test_10_profile_management(self):
        # Functionalities 10: Test profile management
        self.login("user1", "password1")

        # Navigate to the profile management page
        self.driver.find_element(By.LINK_TEXT, 'Profile').click()
        time.sleep(1)  # Wait for the profile page to load

        # Verify that the user is presented with current profile details for editing
        self.assertIn("Edit Your Profile", self.driver.page_source)

        # Update username and email with valid details and click the "Update Profile" button
        self.driver.find_element(By.NAME, 'username').clear()
        self.driver.find_element(By.NAME, 'username').send_keys("updated_user")
        self.driver.find_element(By.NAME, 'email').clear()
        self.driver.find_element(By.NAME, 'email').send_keys("updated_user@example.com")
        self.driver.find_element(By.XPATH, '//button[text()="Update Profile"]').click()
        time.sleep(1)  # Wait for the profile to be updated

        # Verify that the user profile is updated successfully
        self.assertIn("Profile updated successfully!", self.driver.page_source)

    def test_11_updating_user_profile(self):
        # Functionalities 11: Test updating the user profile
        self.login("user1", "password1")

        # Navigate to the profile management page
        self.driver.find_element(By.LINK_TEXT, 'Profile').click()
        time.sleep(1)  # Wait for the profile page to load

        # Update username and email with valid details and click the "Update Profile" button
        self.driver.find_element(By.NAME, 'username').clear()
        self.driver.find_element(By.NAME, 'username').send_keys("updated_user")
        self.driver.find_element(By.NAME, 'email').clear()
        self.driver.find_element(By.NAME, 'email').send_keys("updated_user@example.com")
        self.driver.find_element(By.XPATH, '//button[text()="Update Profile"]').click()
        time.sleep(1)  # Wait for the profile to be updated

        # Verify that the profile is updated successfully
        self.assertIn("Profile updated successfully!", self.driver.page_source)

if __name__ == '__main__':
    unittest.main()
