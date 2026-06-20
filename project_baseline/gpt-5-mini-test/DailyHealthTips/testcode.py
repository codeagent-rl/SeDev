import unittest
import subprocess
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

class TestDailyHealthTips(unittest.TestCase):

    def setUp(self):
        # Start the server
        self.process = subprocess.Popen(['python', 'app.py'])
        # time.sleep(1)  # Allow some time for the server to start
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:5000/')  # Access the default port for Flask

    def tearDown(self):
        # Close the web driver and stop the server
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Navigate to login
        self.driver.get('http://localhost:5000/login')
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()
        time.sleep(1)  # Wait for response

    def test_login(self):
        # Functionalities 1: Test user login
        self.driver.get('http://localhost:5000/login')
        self.driver.find_element(By.NAME, 'username').send_keys("testuser")
        self.driver.find_element(By.NAME, 'password').send_keys("testpassword")
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()
        time.sleep(1)  # Wait for login to process
        
        # Expectation: Successful login redirects to dashboard
        self.assertNotIn("Login", self.driver.title)

    def test_navigate_to_registration(self):
        # Functionalities 2: Navigate to Registration Page
        self.driver.get('http://localhost:5000/login')
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        time.sleep(1)  # Wait for navigation

        # Expectation: Registration page is displayed
        self.assertIn("Register", self.driver.title)

    def test_registration(self):
        # Functionalities 3: Register a new user
        self.driver.get('http://localhost:5000/register')
        self.driver.find_element(By.NAME, 'username').send_keys("newuser")
        self.driver.find_element(By.NAME, 'password').send_keys("newpassword")
        self.driver.find_element(By.NAME, 'confirm').send_keys("newpassword")
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)  # Wait for processing

        # Expectation: Registration redirects to login with a success message
        self.assertIn("Login", self.driver.title)
        self.assertTrue("Registration successful. Please log in." in self.driver.page_source)

    def test_view_current_daily_health_tip(self):
        # Functionalities 4: View current daily health tip
        self.login("testuser", "testpassword")

        # Expectation: Redirected to dashboard showing current tip
        self.assertNotIn("Login", self.driver.title)
        self.assertTrue(self.driver.find_elements(By.CLASS_NAME, 'card'))

    def test_navigate_tips(self):
        # Functionalities 5: Navigate between tips
        self.login("testuser", "testpassword")
        self.driver.get('http://localhost:5000/dashboard')  # Start on dashboard

        # Get initial tip title to compare later
        initial_tip = self.driver.find_element(By.CLASS_NAME, 'content').text

        # Click 'Next' button
        if self.driver.find_elements(By.LINK_TEXT, 'Next'):
            self.driver.find_element(By.LINK_TEXT, 'Next').click()
            time.sleep(1)

            # Validate new tip is different from initial tip
            next_tip = self.driver.find_element(By.CLASS_NAME, 'content').text
            self.assertNotEqual(initial_tip, next_tip)

            # Click 'Previous' button
            self.driver.find_element(By.LINK_TEXT, 'Previous').click()
            time.sleep(1)
            
            # Validate previous tip matches initial tip
            previous_tip = self.driver.find_element(By.CLASS_NAME, 'content').text
            self.assertEqual(initial_tip, previous_tip)

    def test_view_archive(self):
        # Functionalities 6: View historical tips archive
        self.login("testuser", "testpassword")
        self.driver.find_element(By.LINK_TEXT, 'Archive').click()
        time.sleep(1)  # Wait for page

        # Expectation: Archive page listing tips is displayed
        self.assertIn("Tips Archive", self.driver.page_source)

    def test_search_tips(self):
        # Functionalities 7: Search for tips
        self.login("testuser", "testpassword")
        self.driver.get('http://localhost:5000/archive')
        
        search_input = self.driver.find_element(By.NAME, 'q')
        search_input.send_keys("water")
        search_input.send_keys(Keys.RETURN)
        time.sleep(1)  # Wait for search results

        # Validate tips are shown
        self.assertTrue(self.driver.find_elements(By.CLASS_NAME, 'tips-list'))

    def test_submit_feedback(self):
        # Functionalities 8: Submit feedback
        self.login("testuser", "testpassword")
        self.driver.get('http://localhost:5000/tip/0')  # Assume tip with index 0 exists

        self.driver.find_element(By.LINK_TEXT, 'Submit Feedback').click()
        comment_box = self.driver.find_element(By.NAME, 'comment')
        comment_box.send_keys("Great tip!")
        self.driver.find_element(By.XPATH, '//button[text()="Submit Feedback"]').click()
        time.sleep(1)  # Wait for feedback

        # Validate feedback entry
        self.assertIn("Thank you for your feedback!", self.driver.page_source)

    def test_logout(self):
        # Functionalities 10: Logout
        self.login("testuser", "testpassword")
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        time.sleep(1)  # Wait for logout

        # Expectation: Returned to login page
        self.assertIn("Login", self.driver.title)

if __name__ == '__main__':
    unittest.main()
