import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
import subprocess
import time

class TestDigitalStorytellingPlatform(unittest.TestCase):

    def setUp(self):
        # Launch the web application
        self.process = subprocess.Popen(['python', 'app.py'])
        # time.sleep(2)  # Allow time for the server to start

        # Initialize the webdriver and open the login page
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:5000/login')  # Adjust the port as necessary

    def tearDown(self):
        # Close the web driver and terminate the process
        self.driver.quit()
        self.process.terminate()

    def login(self, username, password):
        # Helper method to perform login
        self.driver.find_element(By.ID, 'username').send_keys(username)
        self.driver.find_element(By.ID, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="登录"]').click()
        time.sleep(1)

    def test_user_login(self):
        # Functionalities 1: Test user login functionality
        self.login("valid_username", "valid_password")

        # Expectation: Redirection to Story Creation Page
        self.assertIn("欢迎", self.driver.page_source)

    def test_navigate_to_registration_page(self):
        # Functionalities 2: Test navigation to the Registration Page
        self.driver.find_element(By.LINK_TEXT, '立即注册').click()
        time.sleep(1)

        # Expectation: Registration Page loaded
        self.assertIn("注册", self.driver.page_source)

    def test_user_registration(self):
        # Functionalities 3: Test user registration functionality
        self.driver.find_element(By.LINK_TEXT, '立即注册').click()
        time.sleep(1)

        # Enter registration details
        self.driver.find_element(By.ID, 'username').send_keys("new_user")
        self.driver.find_element(By.ID, 'email').send_keys("new_user@example.com")
        self.driver.find_element(By.ID, 'password').send_keys("new_password")
        self.driver.find_element(By.XPATH, '//button[text()="注册"]').click()
        time.sleep(1)

        # Expectation: Confirmation message
        self.assertIn("注册成功", self.driver.page_source)

    def test_creating_a_new_story(self):
        # Functionalities 4: Test creating a new story
        self.login("valid_username", "valid_password")
        
        # Enter story details
        self.driver.find_element(By.ID, 'title').send_keys("My Story Title")
        self.driver.find_element(By.ID, 'content').send_keys("This is the content of my story.")
        self.driver.find_element(By.XPATH, '//button[text()="保存故事"]').click()
        time.sleep(1)

        # Expectation: Story is saved
        self.assertIn("故事已保存", self.driver.page_source)

    def test_saving_a_story(self):
        # Functionalities 5: Test saving a story
        self.login("valid_username", "valid_password")
        
        # Enter story details
        self.driver.find_element(By.ID, 'title').send_keys("Another Story Title")
        self.driver.find_element(By.ID, 'content').send_keys("Story content goes here.")
        self.driver.find_element(By.XPATH, '//button[text()="保存故事"]').click()
        time.sleep(1)

        # Expectation: Story save confirmation
        self.assertIn("故事已保存", self.driver.page_source)

    def test_editing_a_story(self):
        # Functionalities 6: Test editing a story
        self.login("valid_username", "valid_password")

        # Edit existing story
        self.driver.find_element(By.LINK_TEXT, '编辑').click()
        self.driver.find_element(By.ID, 'title').clear()
        self.driver.find_element(By.ID, 'title').send_keys("Updated Story Title")
        self.driver.find_element(By.ID, 'content').clear()
        self.driver.find_element(By.ID, 'content').send_keys("Updated content of my story.")
        self.driver.find_element(By.XPATH, '//button[text()="保存故事"]').click()
        time.sleep(1)

        # Expectation: Story edited confirmation
        self.assertIn("故事已更新", self.driver.page_source)

    def test_navigating_the_application(self):
        # Functionalities 7: Test navigating the application
        self.driver.find_element(By.LINK_TEXT, '立即注册').click()
        time.sleep(1)

        # Expectation: Registration Page loaded successfully
        self.assertIn("注册", self.driver.page_source)

if __name__ == '__main__':
    unittest.main()
