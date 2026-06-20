import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestBookWormSearch(unittest.TestCase):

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
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="Log In"]').click()
        time.sleep(1)  # Wait for the next page to load

    def test_1user_registration(self):
        # Navigate to the Registration Page
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify that the Registration Page is displayed
        self.assertIn("Register", self.driver.title)

        # Enter a valid username and password, then click the "Register" button
        new_username = "new_user"
        new_password = "new_password"
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify the user is redirected to the login page with a success message
        self.assertIn("Login", self.driver.title)
        self.assertIn("Registration successful! Please log in.", self.driver.page_source)

        # Attempt to register with an already existing username
        self.driver.find_element(By.LINK_TEXT, 'Register here').click()
        time.sleep(1)  # Wait for the next page to load
        self.driver.find_element(By.NAME, 'username').send_keys(new_username)
        self.driver.find_element(By.NAME, 'password').send_keys(new_password)
        self.driver.find_element(By.XPATH, '//button[text()="Register"]').click()
        time.sleep(1)  # Wait for the next page to load

        # Verify an error message is displayed
        self.assertIn("Username already exists.", self.driver.page_source)

    def test_2user_login(self):
        # Navigate to the Login Page
        self.assertIn("Login", self.driver.title)

        # Enter a valid username and password
        self.login("user1", "pass1")

        # Verify access is granted and the user is redirected to the Dashboard Page
        self.assertIn("Dashboard", self.driver.title)

        # Enter an invalid username or password
        self.driver.get('http://localhost:5000/')
        self.login("invalid_user", "invalid_pass")

        # Verify an error message is displayed
        self.assertIn("Invalid username or password.", self.driver.page_source)

    def test_3book_search(self):
        # Login successfully and navigate to the Dashboard Page
        self.login("user1", "pass1")
        self.assertIn("Dashboard", self.driver.title)

        # Enter a valid book title in the search bar and click the "Search" button
        self.driver.find_element(By.NAME, 'query').send_keys("1984")
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()
        time.sleep(1)  # Wait for the search results to load

        # Verify a list of matching book results is displayed
        self.assertIn("1984", self.driver.page_source)

        # Enter a keyword that does not match any book titles or authors
        self.driver.find_element(By.NAME, 'query').clear()
        self.driver.find_element(By.NAME, 'query').send_keys("nonexistent book")
        self.driver.find_element(By.XPATH, '//button[text()="Search"]').click()
        time.sleep(1)  # Wait for the search results to load

        # Verify a message is displayed indicating no results were found
        self.assertIn("No books found. Try a different search query.", self.driver.page_source)

    def test_4view_book_details(self):
        # Login and navigate to the Dashboard Page
        self.login("user1", "pass1")
        self.assertIn("Dashboard", self.driver.title)

        # Click on a book from the search results
        self.driver.find_element(By.LINK_TEXT, "1984").click()
        time.sleep(1)  # Wait for the Book Details Page to load

        # Verify the Book Details Page is displayed with detailed information
        self.assertIn("1984 - BookWorm Search", self.driver.title)
        self.assertIn("George Orwell", self.driver.page_source)
        self.assertIn("A dystopian social science fiction novel.", self.driver.page_source)

    def test_5add_book_to_reading_list(self):
        # Login and navigate to the Book Details Page
        self.login("user1", "pass1")
        self.driver.find_element(By.LINK_TEXT, "1984").click()
        time.sleep(1)  # Wait for the Book Details Page to load

        # Click the "Add to Reading List" button
        self.driver.find_element(By.XPATH, '//button[text()="Add to Reading List"]').click()
        time.sleep(1)  # Wait for the Reading List Page to load

        # Verify the book appears in the reading list
        self.assertIn("My Reading List", self.driver.title)
        self.assertIn("1984", self.driver.page_source)

    def test_6view_and_manage_reading_list(self):
        # Login and navigate to the Reading List Page
        self.login("user1", "pass1")
        self.driver.find_element(By.LINK_TEXT, "Reading List").click()
        time.sleep(1)  # Wait for the Reading List Page to load

        # Verify the Reading List Page displays the user's current reading list
        self.assertIn("My Reading List", self.driver.title)
        self.assertIn("The Hitchhiker's Guide to the Galaxy", self.driver.page_source)

        # Remove a book from the reading list
        self.driver.find_element(By.XPATH, '//button[text()="Remove"]').click()
        time.sleep(1)  # Wait for the updated reading list to load

        # Verify the book is removed successfully
        self.assertNotIn("The Hitchhiker's Guide to the Galaxy", self.driver.page_source)

    def test_7user_logout(self):
        # Login and navigate to the Dashboard Page
        self.login("user1", "pass1")
        self.assertIn("Dashboard", self.driver.title)

        # Click the Logout button
        self.driver.find_element(By.LINK_TEXT, 'Log Out').click()
        time.sleep(1)  # Wait for the Login Page to load

        # Verify the user is redirected to the Login Page
        self.assertIn("Login", self.driver.title)

        # Attempt to navigate back to the Dashboard Page
        self.driver.get('http://localhost:5000/dashboard')
        time.sleep(1)  # Wait for the page to load

        # Verify access to the Dashboard is denied
        self.assertIn("Login", self.driver.title)

    def test_8local_data_storage(self):
        # Login and add a book to the reading list
        self.login("user1", "pass1")
        self.driver.find_element(By.LINK_TEXT, "1984").click()
        time.sleep(1)  # Wait for the Book Details Page to load
        self.driver.find_element(By.XPATH, '//button[text()="Add to Reading List"]').click()
        time.sleep(1)  # Wait for the Reading List Page to load

        # Log out
        self.driver.find_element(By.LINK_TEXT, 'Log Out').click()
        time.sleep(1)  # Wait for the Login Page to load

        # Log back in with the same account
        self.login("user1", "pass1")
        self.driver.find_element(By.LINK_TEXT, "Reading List").click()
        time.sleep(1)  # Wait for the Reading List Page to load

        # Verify the previously added book appears in the reading list
        self.assertIn("1984", self.driver.page_source)

        # Modify the reading list by adding and removing books
        self.driver.find_element(By.LINK_TEXT, "Dashboard").click()
        time.sleep(1)  # Wait for the Dashboard Page to load
        self.driver.find_element(By.LINK_TEXT, "Pride and Prejudice").click()
        time.sleep(1)  # Wait for the Book Details Page to load
        self.driver.find_element(By.XPATH, '//button[text()="Add to Reading List"]').click()
        time.sleep(1)  # Wait for the Reading List Page to load
        self.driver.find_element(By.XPATH, '//button[text()="Remove"]').click()
        time.sleep(1)  # Wait for the updated reading list to load

        # Verify the changes are reflected correctly
        self.assertIn("Pride and Prejudice", self.driver.page_source)
        self.assertNotIn("1984", self.driver.page_source)

if __name__ == '__main__':
    unittest.main()
