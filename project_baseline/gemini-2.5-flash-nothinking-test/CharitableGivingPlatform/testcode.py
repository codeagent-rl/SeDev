import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestCharitableGivingPlatform(unittest.TestCase):

    def setUp(self):
        # Start the application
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
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()
        time.sleep(1)  # Wait for the next page to load

    def test_1_user_login(self):
        # Functionalities 1: Test user login functionality
        self.login("user1", "pass1")

        # Verify that the Dashboard Page has loaded
        self.assertIn("Dashboard", self.driver.title)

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

        # Input username and password for registration
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify the user is redirected to the login page
        self.assertIn("Login", self.driver.title)

    def test_4_view_charities_on_dashboard(self):
        # Functionalities 4: Test viewing charities on the Dashboard Page
        self.login("user1", "pass1")

        # Verify that the Dashboard Page shows charities
        charities = self.driver.find_elements(By.CLASS_NAME, 'charity-item')
        self.assertGreater(len(charities), 0, "No charities found.")

    def test_5_navigate_to_charity_details(self):
        # Functionalities 5: Test navigation to Charity Details Page
        self.login("user1", "pass1")

        # Click the 'Details' button for the first charity
        self.driver.find_element(By.CLASS_NAME, 'details-button').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Charity Details Page has loaded
        self.assertIn("Charity Details", self.driver.title)

    def test_6_view_contribution_history(self):
        # Functionalities 6: Test viewing contribution history
        self.login("user1", "pass1")

        # Verify that the contribution history is displayed
        history = self.driver.find_elements(By.XPATH, '//div[@class="contribution-history"]//tr')
        self.assertGreater(len(history), 0, "No contribution history found.")

    def test_7_donate_to_charity(self):
        # Functionalities 7: Test donating to a charity
        self.login("user1", "pass1")

        # Navigate to Charity Details Page
        self.driver.find_element(By.CLASS_NAME, 'details-button').click()
        time.sleep(1)  # Wait for the next page to load

        # Enter a valid donation amount and click the donate button
        self.driver.find_element(By.NAME, 'amount').send_keys('10')
        self.driver.find_element(By.XPATH, '//button[text()="Donate"]').click()
        time.sleep(1)  # Wait for the donation to process

        # Verify that a confirmation message is displayed
        message = self.driver.find_element(By.CLASS_NAME, 'success').text
        self.assertIn("Thank you for your $10.00 donation", message)

    def test_8_user_logout(self):
        # Functionalities 8: Test user logout
        self.login("user1", "pass1")

        # Click the Logout button
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the user is redirected to the Login Page
        self.assertIn("Login", self.driver.title)

    def test_9_navigate_back_to_dashboard(self):
        # Functionalities 9: Test navigating back to the Dashboard Page
        self.login("user1", "pass1")

        # Navigate to Charity Details Page
        self.driver.find_element(By.CLASS_NAME, 'details-button').click()
        time.sleep(1)  # Wait for the next page to load

        # Click the back button to return to the Dashboard Page
        self.driver.find_element(By.CLASS_NAME, 'back-button').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the user is redirected back to the Dashboard Page
        self.assertIn("Dashboard", self.driver.title)

    def test_10_local_data_storage(self):
        # Functionalities 10: Test local data storage for new charities
        self.login("user1", "pass1")

        # Add a new charity to the local storage file
        with open('charities.txt', 'a') as f:
            f.write("Charity D,To support local communities.,Project Delta: Community support.\n")

        # Refresh the Dashboard Page
        self.driver.refresh()
        time.sleep(1)  # Wait for the page to reload

        # Verify that the new charity appears in the charity list
        charities = self.driver.find_elements(By.CLASS_NAME, 'charity-item')
        self.assertTrue(any("Charity D" in charity.text for charity in charities), "New charity not found.")

if __name__ == '__main__':
    unittest.main()
