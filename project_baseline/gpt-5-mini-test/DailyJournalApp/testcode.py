import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestDailyJournalApp(unittest.TestCase):

    def setUp(self):
        # Execute main.py to start the app
        self.process = subprocess.Popen(['python', 'D:/Project/Datasets/SD-bench/codebase/website/DailyJournalApp/src/app.py'])
        time.sleep(2)  # Wait for server to start

        # Initialize the webdriver and open the login page
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:5000/')

    def tearDown(self):
        # Close the web driver session and terminate the app process
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method to perform login using given credentials
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Login"]').click()
        time.sleep(1)  # Wait for the next page to load

    def test_user_login(self):
        # Functionalities 1: Test user login functionality
        # Assuming 'test_user' and 'test_password' are valid credentials in data storage
        self.login("test_user", "test_password")
        
        # Verify that the user is redirected to the dashboard
        self.assertIn("Dashboard", self.driver.page_source)

    def test_navigate_to_registration(self):
        # Functionalities 2: Test navigation to the registration page
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        time.sleep(1)  # Wait for the registration page to load

        # Verify that the user is redirected to the registration page
        self.assertIn("Register", self.driver.page_source)

    def test_1user_registration(self):
        # Functionalities 3: Test user registration functionality
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        time.sleep(1)  # Wait for the registration page to load

        new_username = "new_test_user"
        new_password = "new_test_password"

        # Fill the registration form
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.NAME, 'confirm').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)  # Wait for completion

        # Verify the user is redirected to the login page
        self.assertIn("Login", self.driver.page_source)

    def test_view_journal_entries(self):
        # Functionalities 4: Test viewing journal entries after logging in
        self.login("test_user", "test_password")

        # Verify that the Dashboard shows user's journal entries
        entries = self.driver.find_elements(By.CLASS_NAME, 'entry')
        self.assertGreater(len(entries), 0, "No journal entries found.")

    def test_create_new_entry(self):
        # Functionalities 5: Test creating a new journal entry
        self.login("test_user", "test_password")

        # Navigate to New Entry page
        self.driver.find_element(By.LINK_TEXT, 'New Entry').click()
        time.sleep(1)  # Wait for the new entry page to load

        entry_title = "My New Journal Entry"
        entry_content = "This is the content of my new journal entry."

        # Fill out the new entry form
        self.driver.find_element(By.NAME, 'title').send_keys(entry_title)
        self.driver.find_element(By.NAME, 'content').send_keys(entry_content)
        self.driver.find_element(By.XPATH, '//button[text()="Save Entry"]').click()
        time.sleep(1)  # Wait for completion

        # Verify that the new entry is displayed on the dashboard
        self.assertIn(entry_title, self.driver.page_source)

    def test_logout(self):
        # Functionalities 7: Test logging out
        self.login("test_user", "test_password")

        # Click the Logout button
        self.driver.find_element(By.LINK_TEXT, 'Logout').click()
        time.sleep(1)  # Wait for the login page to load

        # Verify that the user is redirected to the login page
        self.assertIn("Login", self.driver.page_source)

    def test_data_storage(self):
        # Functionalities 8: Test data storage
        self.login("test_user", "test_password")

        # Navigate to New Entry page
        self.driver.find_element(By.LINK_TEXT, 'New Entry').click()
        time.sleep(1)  # Wait for the new entry page to load

        entry_title = "Storage Test Entry"
        entry_content = "This is a test for storage mechanism."

        self.driver.find_element(By.NAME, 'title').send_keys(entry_title)
        self.driver.find_element(By.NAME, 'content').send_keys(entry_content)
        self.driver.find_element(By.XPATH, '//button[text()="Save Entry"]').click()

        # Wait for the entry to be saved in a file
        time.sleep(1)

        # Read entries from the file
        entries_file_path = 'D:/Project/Datasets/SD-bench/codebase/website/DailyJournalApp/src/data/entries.txt'
        with open(entries_file_path, 'r', encoding='utf-8') as f:
            entry_lines = f.readlines()

        # Check if the entry is saved correctly
        entry_found = any(entry_title in line for line in entry_lines)
        self.assertTrue(entry_found, "Journal entry not correctly written to the designated text file.")

if __name__ == '__main__':
    unittest.main()
