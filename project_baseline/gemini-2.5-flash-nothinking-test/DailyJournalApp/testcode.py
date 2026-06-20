import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestDailyJournalApp(unittest.TestCase):

    def setUp(self):
        # Start the application
        self.process = subprocess.Popen(['python', 'app.py'])
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:5000/')

    def tearDown(self):
        # Close the web driver session and terminate the app process
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method to perform login
        self.driver.find_element(By.ID, 'username').send_keys(username)
        self.driver.find_element(By.ID, 'password').send_keys(password)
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
        self.driver.find_element(By.ID, 'username').send_keys(new_username)
        self.driver.find_element(By.ID, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify the user is redirected to the dashboard
        self.assertIn("Dashboard", self.driver.title)

    def test_4_view_journal_entries(self):
        # Functionalities 4: Test viewing journal entries after logging in
        self.login("user1", "pass1")

        # Verify that the Dashboard Page shows entries
        entries = self.driver.find_elements(By.CLASS_NAME, 'entry-item')
        self.assertGreater(len(entries), 0, "No journal entries found.")

    def test_5_create_new_entry(self):
        # Functionalities 5: Test creating a new journal entry
        self.login("user1", "pass1")

        # Navigate to New Entry Page
        self.driver.find_element(By.LINK_TEXT, 'Create New Entry').click()
        time.sleep(1)  # Wait for the next page to load

        entry_title = "My New Journal Entry"
        entry_content = "This is the content of my new journal entry."

        # Fill out the new entry form
        self.driver.find_element(By.ID, 'title').send_keys(entry_title)
        self.driver.find_element(By.ID, 'content').send_keys(entry_content)
        self.driver.find_element(By.XPATH, '//button[text()="Save Entry"]').click()
        time.sleep(1)  # Wait for saving the entry

        # Verify that the new entry is displayed on the Dashboard
        self.assertIn(entry_title, self.driver.page_source)

    def test_6_save_journal_entry(self):
        # Functionalities 6: Test saving a journal entry
        self.login("user1", "pass1")

        # Navigate to New Entry Page
        self.driver.find_element(By.LINK_TEXT, 'Create New Entry').click()
        time.sleep(1)  # Wait for the next page to load

        entry_title = "Test Save Entry"
        entry_content = "Testing save functionality."

        # Fill out the new entry form
        self.driver.find_element(By.ID, 'title').send_keys(entry_title)
        self.driver.find_element(By.ID, 'content').send_keys(entry_content)
        self.driver.find_element(By.XPATH, '//button[text()="Save Entry"]').click()
        time.sleep(1)  # Wait for saving the entry

        # Verify that the new entry is displayed on the Dashboard
        self.assertIn(entry_title, self.driver.page_source)

    def test_7_logout(self):
        # Functionalities 7: Test logging out
        self.login("user1", "pass1")

        # Click the Logout button
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the user is redirected to the Login Page
        self.assertIn("Login", self.driver.title)

    def test_8_data_storage(self):
        # Functionalities 8: Test data storage for journal entries
        self.login("user1", "pass1")

        # Navigate to New Entry Page
        self.driver.find_element(By.LINK_TEXT, 'Create New Entry').click()
        time.sleep(1)  # Wait for the next page to load

        entry_title = "Data Storage Test"
        entry_content = "Testing data storage functionality."

        # Fill out the new entry form
        self.driver.find_element(By.ID, 'title').send_keys(entry_title)
        self.driver.find_element(By.ID, 'content').send_keys(entry_content)
        self.driver.find_element(By.XPATH, '//button[text()="Save Entry"]').click()
        time.sleep(1)  # Wait for saving the entry

        # Verify that the entry is saved in the entries.txt file
        with open('entries.txt', 'r') as f:
            entries = f.read()
            self.assertIn(entry_title, entries)
            self.assertIn(entry_content, entries)

if __name__ == '__main__':
    unittest.main()
