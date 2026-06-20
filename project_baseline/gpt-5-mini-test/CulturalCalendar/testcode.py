import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import subprocess
import time


class TestCulturalCalendar(unittest.TestCase):

    def setUp(self):
        # Start the application
        self.process = subprocess.Popen(['python', 'D:/Project/Datasets/SD-bench/codebase/website/CulturalCalendar/src/app.py'])
        time.sleep(2)  # Allow the server to start
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:5000/')

    def tearDown(self):
        # Close the browser and stop the application
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method to perform login
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Log In"]').click()
        time.sleep(1)  # Wait for the next page to load

    def test_1user_registration(self):
        # Test user registration functionality
        self.driver.find_element(By.LINK_TEXT, "Register here").click()
        time.sleep(1)

        # Enter valid username and password
        self.driver.find_element(By.NAME, 'username').send_keys("testuser")
        self.driver.find_element(By.NAME, 'password').send_keys("password123")
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)

        # Verify successful registration
        self.assertIn("Login", self.driver.title)
        self.assertIn("Registration successful", self.driver.page_source)

        # Attempt to register with the same username
        self.driver.find_element(By.LINK_TEXT, "Register here").click()
        time.sleep(1)
        self.driver.find_element(By.NAME, 'username').send_keys("testuser")
        self.driver.find_element(By.NAME, 'password').send_keys("password123")
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)

        # Verify error message
        self.assertIn("Username already exists", self.driver.page_source)

    def test_user_login(self):
        # Test user login functionality
        self.login("testuser", "password123")

        # Verify successful login
        self.assertIn("Dashboard", self.driver.title)
        self.assertIn("Welcome, testuser!", self.driver.page_source)

        # Test invalid login
        self.driver.find_element(By.LINK_TEXT, "Logout").click()
        time.sleep(1)
        self.login("invaliduser", "wrongpassword")

        # Verify error message
        self.assertIn("Invalid username or password", self.driver.page_source)

    def test_view_upcoming_events(self):
        # Test viewing upcoming cultural events on the dashboard
        self.login("testuser", "password123")

        # Verify events are displayed
        events = self.driver.find_elements(By.CLASS_NAME, 'events')
        self.assertGreater(len(events), 0, "No events found on the dashboard.")

    def test_view_event_details(self):
        # Test viewing event details
        self.login("testuser", "password123")

        # Click on the first event
        self.driver.find_element(By.LINK_TEXT, "View Details").click()
        time.sleep(1)

        # Verify event details are displayed
        self.assertIn("Event Details", self.driver.page_source)

    def test_search_events(self):
        # Test searching for events
        self.login("testuser", "password123")

        # Search by keyword
        search_box = self.driver.find_element(By.NAME, 'q')
        search_box.send_keys("Festival")
        search_box.send_keys(Keys.RETURN)
        time.sleep(1)

        # Verify filtered results
        self.assertIn("Festival", self.driver.page_source)

    def test_set_reminder(self):
        # Test setting a reminder for an event
        self.login("testuser", "password123")

        # Navigate to an event's details page
        self.driver.find_element(By.LINK_TEXT, "View Details").click()
        time.sleep(1)

        # Set a reminder
        self.driver.find_element(By.XPATH, '//button[text()="Set Reminder"]').click()
        time.sleep(1)

        # Verify reminder is set
        self.assertIn("Reminder set successfully", self.driver.page_source)

    def test_view_and_manage_reminders(self):
        # Test viewing and managing reminders
        self.login("testuser", "password123")

        # Navigate to reminders page
        self.driver.find_element(By.LINK_TEXT, "Reminders").click()
        time.sleep(1)

        # Verify reminders are displayed
        reminders = self.driver.find_elements(By.CLASS_NAME, 'events')
        self.assertGreater(len(reminders), 0, "No reminders found.")

        # Remove a reminder
        self.driver.find_element(By.XPATH, '//button[text()="Remove"]').click()
        time.sleep(1)

        # Verify reminder is removed
        self.assertIn("Reminder removed", self.driver.page_source)

    def test_user_logout(self):
        # Test user logout functionality
        self.login("testuser", "password123")

        # Logout
        self.driver.find_element(By.LINK_TEXT, "Logout").click()
        time.sleep(1)

        # Verify redirection to login page
        self.assertIn("Login", self.driver.title)

        # Attempt to access dashboard after logout
        self.driver.get('http://localhost:5000/dashboard')
        self.assertIn("Login", self.driver.title)


if __name__ == '__main__':
    unittest.main()
