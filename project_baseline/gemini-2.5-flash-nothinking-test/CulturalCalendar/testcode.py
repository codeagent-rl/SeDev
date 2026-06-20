import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess

class TestCulturalCalendarApp(unittest.TestCase):

    def setUp(self):
        # Initialize the webdriver and open the login page
        self.process = subprocess.Popen(['python', 'app.py'])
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

    def test_1user_registration(self):
        # Functionality 1: User Registration
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()

        # Verify registration form is displayed
        self.assertIn("Register", self.driver.title)

        # Register a new user
        new_username = "new_user"
        new_password = "new_password"
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()

        # Verify registration success
        self.assertIn("Login", self.driver.title)

        # Attempt to register with an existing username
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()

        # Verify error message for existing username
        self.assertIn("Username already exists", self.driver.page_source)

    def test_2user_login(self):
        # Functionality 2: User Login
        self.driver.find_element(By.LINK_TEXT, 'Login').click()

        # Verify login form is displayed
        self.assertIn("Login", self.driver.title)

        # Login with valid credentials
        self.login("testuser", "testpass")

        # Verify successful login
        self.assertIn("Dashboard", self.driver.title)

        # Attempt login with invalid credentials
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        self.driver.find_element(By.LINK_TEXT, 'Login').click()
        self.login("invaliduser", "invalidpass")

        # Verify error message for invalid credentials
        self.assertIn("Invalid username or password", self.driver.page_source)

    def test_3view_upcoming_events(self):
        # Functionality 3: View Upcoming Cultural Events on the Dashboard Page
        self.login("testuser", "testpass")

        # Verify list of upcoming events is displayed
        events = self.driver.find_elements(By.CLASS_NAME, 'event-list')
        self.assertGreater(len(events), 0, "No upcoming events found.")

    def test_4view_event_details(self):
        # Functionality 4: View Event Details
        self.login("testuser", "testpass")

        # Click on an event to view details
        self.driver.find_element(By.LINK_TEXT, 'Harbin Ice and Snow Festival').click()

        # Verify event details page is displayed
        self.assertIn("Harbin Ice and Snow Festival", self.driver.title)
        self.assertIn("Harbin, China", self.driver.page_source)
        self.assertIn("Celebrates winter and ice art", self.driver.page_source)

    def test_5search_events(self):
        # Functionality 5: Search for Events
        self.login("testuser", "testpass")

        # Search by keyword
        self.driver.find_element(By.NAME, 'query').send_keys("Festival")
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()

        # Verify filtered events are displayed
        self.assertIn("Harbin Ice and Snow Festival", self.driver.page_source)

        # Search by category
        self.driver.find_element(By.NAME, 'category').send_keys("Celebration")
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()

        # Verify filtered events are displayed
        self.assertIn("Mardi Gras", self.driver.page_source)

    def test_6set_reminder(self):
        # Functionality 6: Set Reminder for an Event
        self.login("testuser", "testpass")

        # Navigate to event details and set reminder
        self.driver.find_element(By.LINK_TEXT, 'Harbin Ice and Snow Festival').click()
        self.driver.find_element(By.LINK_TEXT, 'Set Reminder').click()

        # Verify reminder set confirmation
        self.assertIn("Reminder set successfully", self.driver.page_source)

    def test_7view_manage_reminders(self):
        # Functionality 7: View and Manage Reminders
        self.login("testuser", "testpass")

        # Navigate to reminders page
        self.driver.find_element(By.LINK_TEXT, 'My Reminders').click()

        # Verify reminders are displayed
        reminders = self.driver.find_elements(By.CLASS_NAME, 'event-list')
        self.assertGreater(len(reminders), 0, "No reminders found.")

        # Remove a reminder
        self.driver.find_element(By.LINK_TEXT, 'Remove Reminder').click()

        # Verify reminder removal confirmation
        self.assertIn("Reminder removed successfully", self.driver.page_source)

    def test_8user_logout(self):
        # Functionality 8: User Logout
        self.login("testuser", "testpass")

        # Logout
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()

        # Verify redirection to login page
        self.assertIn("Login", self.driver.title)

        # Attempt to access dashboard after logout
        self.driver.get('http://localhost:5000/dashboard')
        self.assertIn("Login", self.driver.title)

    def test_9local_data_storage(self):
        # Functionality 9: Local Data Storage
        self.login("testuser", "testpass")

        # Add a new event to local storage
        new_event = {'id': 6, 'name': 'New Cultural Event', 'date': '2024-12-01', 'location': 'City F', 'category': 'Festival', 'description': 'A new cultural event.'}
        events = load_data(EVENTS_FILE)
        events.append(new_event)
        save_data(EVENTS_FILE, events)

        # Refresh dashboard and verify new event is displayed
        self.driver.get('http://localhost:5000/dashboard')
        self.assertIn("New Cultural Event", self.driver.page_source)

        # Remove the event from local storage
        events = [e for e in events if e['id'] != 6]
        save_data(EVENTS_FILE, events)

        # Refresh dashboard and verify event is removed
        self.driver.get('http://localhost:5000/dashboard')
        self.assertNotIn("New Cultural Event", self.driver.page_source)

if __name__ == '__main__':
    unittest.main()
