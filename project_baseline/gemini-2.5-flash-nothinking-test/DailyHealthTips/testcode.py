import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess

class TestDailyHealthTipsApp(unittest.TestCase):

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
        self.driver.find_element(By.ID, 'username').send_keys(username)
        self.driver.find_element(By.ID, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//input[@value="Login"]').click()

    def test_1_user_login(self):
        # Functionalities 1: Test user login functionality
        self.login("testuser1", "password123")

        # Verify redirection to the daily health tips page
        self.assertIn("Daily Health Tip", self.driver.title)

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
        self.driver.find_element(By.XPATH, '//input[@value="Register"]').click()

        # Verify redirection to the daily health tips page
        self.assertIn("Daily Health Tip", self.driver.title)

    def test_4_view_current_daily_health_tip(self):
        # Functionalities 4: Test viewing current daily health tip after logging in
        self.login("testuser1", "password123")

        # Verify that the current daily health tip is displayed
        tip_card = self.driver.find_element(By.CLASS_NAME, 'tip-card')
        self.assertIsNotNone(tip_card, "Daily health tip not displayed.")

    def test_5_navigate_to_previous_or_next_tips(self):
        # Functionalities 5: Test navigation to previous or next tips
        self.login("testuser1", "password123")

        # Click on the "Next Tip" button
        next_tip_button = self.driver.find_element(By.LINK_TEXT, 'Next Tip')
        next_tip_button.click()

        # Verify that the next daily health tip is displayed
        self.assertIn("Daily Health Tip", self.driver.title)

        # Click on the "Previous Tip" button
        prev_tip_button = self.driver.find_element(By.LINK_TEXT, 'Previous Tip')
        prev_tip_button.click()

        # Verify that the previous daily health tip is displayed
        self.assertIn("Daily Health Tip", self.driver.title)

    def test_6_view_historical_daily_health_tips_archive(self):
        # Functionalities 6: Test viewing historical daily health tips archive
        self.login("testuser1", "password123")

        # Click on the "Tips Archive" button
        self.driver.find_element(By.LINK_TEXT, 'Tips Archive').click()

        # Verify that the historical tips archive is displayed
        self.assertIn("Tips Archive", self.driver.title)

    def test_7_search_for_specific_tips_from_the_tips_archive(self):
        # Functionalities 7: Test searching for specific tips from the tips archive
        self.login("testuser1", "password123")

        # Click on the "Tips Archive" button
        self.driver.find_element(By.LINK_TEXT, 'Tips Archive').click()

        # Enter a valid search term in the search bar and submit
        search_bar = self.driver.find_element(By.NAME, 'query')
        search_bar.send_keys("hydration")
        self.driver.find_element(By.XPATH, '//input[@value="Search"]').click()

        # Verify that tips containing the search term are displayed
        self.assertIn("hydration", self.driver.page_source)

    def test_8_submit_feedback_on_daily_health_tips(self):
        # Functionalities 8: Test submitting feedback on daily health tips
        self.login("testuser1", "password123")

        # Click on the "Feedback" button
        self.driver.find_element(By.LINK_TEXT, 'Feedback').click()

        # Enter valid feedback in the feedback form and submit
        self.driver.find_element(By.ID, 'tip_date').send_keys("2023-01-01")
        self.driver.find_element(By.ID, 'feedback_text').send_keys("This is a test feedback.")
        self.driver.find_element(By.XPATH, '//input[@value="Submit Feedback"]').click()

        # Verify that a confirmation message is displayed
        self.assertIn("Feedback submitted successfully!", self.driver.page_source)

    def test_9_data_storage_and_retrieval(self):
        # Functionalities 9: Test data storage and retrieval
        self.login("testuser1", "password123")

        # Verify that the daily health tips are stored and retrieved correctly
        tips = self.driver.find_elements(By.CLASS_NAME, 'tip-card')
        self.assertGreater(len(tips), 0, "No health tips found.")

    def test_10_application_state_management(self):
        # Functionalities 10: Test application state management
        self.login("testuser1", "password123")

        # Click the Logout button
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()

        # Verify that the user is redirected to the Login Page
        self.assertIn("Login", self.driver.title)

if __name__ == '__main__':
    unittest.main()
