import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess

class TestCharitableGivingPlatform(unittest.TestCase):

    def setUp(self):
        # Start the web application
        self.process = subprocess.Popen(['python', 'D:/Project/Datasets/SD-bench/codebase/website/CharitableGivingPlatform/src/app.py'])
        self.driver = webdriver.Chrome()

    def tearDown(self):
        # Quit the selenium driver and terminate the subprocess
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Logging in with provided username and password
        self.driver.get('http://localhost:5000/')
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()

    def test_user_login(self):
        # Functionalities 1: User Login
        self.login("test_user", "test_password")  # Replace with real username and password from data storage
        self.assertIn("Dashboard", self.driver.title)

    def test_navigate_to_registration(self):
        # Functionalities 2: Navigate to Registration Page
        self.driver.get('http://localhost:5000/')
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        self.assertIn("Register", self.driver.title)

    def test_1user_registration(self):
        # Functionalities 3: User Registration
        self.driver.get('http://localhost:5000/')
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()

        new_username = "new_user"
        new_password = "new_password123"

        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.NAME, 'password2').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()

        self.assertIn("Login", self.driver.page_source)

    def test_view_charities_on_dashboard(self):
        # Functionalities 4: View Charities on the Dashboard Page
        self.login("test_user", "test_password")  # Replace with real username and password from data storage
        charities = self.driver.find_elements(By.CLASS_NAME, 'charity-list')
        self.assertGreater(len(charities), 0, "No charities found on dashboard.")

    def test_navigate_to_charity_details(self):
        # Functionalities 5: Navigate to Charity Details Page
        self.login("test_user", "test_password")  # Replace with real username and password from data storage
        self.driver.find_element(By.LINK_TEXT, 'Details').click()
        self.assertIn("Charity Details", self.driver.page_source)

    def test_view_contribution_history(self):
        # Functionalities 6: View Contribution History
        self.login("test_user", "test_password")  # Replace with real username and password from data storage
        self.assertIn("Your Contribution History", self.driver.page_source)

    def test_donate_to_charity(self):
        # Functionalities 7: Donate to a Charity
        self.login("test_user", "test_password")  # Replace with real username and password from data storage
        self.driver.find_element(By.LINK_TEXT, 'Details').click()
        self.driver.find_element(By.NAME, 'amount').send_keys("10.00")
        self.driver.find_element(By.XPATH, '//button[text()="Donate"]').click()
        self.assertIn("Thank you for your donation", self.driver.page_source)

    def test_user_logout(self):
        # Functionalities 8: User Logout
        self.login("test_user", "test_password")  # Replace with real username and password from data storage
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        self.assertIn("Login", self.driver.title)

    def test_navigate_back_to_dashboard(self):
        # Functionalities 9: Navigate Back to Dashboard
        self.login("test_user", "test_password")  # Replace with real username and password from data storage
        self.driver.find_element(By.LINK_TEXT, 'Details').click()
        self.driver.find_element(By.LINK_TEXT, 'Back to Dashboard').click()
        self.assertIn("Dashboard", self.driver.title)

    # Note: Functionalities 10 regarding local data storage modification requires manual file edit and refresh which is out of Selenium's direct scope.

if __name__ == '__main__':
    unittest.main()
