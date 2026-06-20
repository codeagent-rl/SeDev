import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import subprocess
import time

class TestEcoFriendlyLivingTipsApp(unittest.TestCase):

    def setUp(self):
        self.process = subprocess.Popen(['python', 'D:/Project/Datasets/SD-bench/codebase/website/EcoFriendlyLivingTips/src/app.py'])
        # time.sleep(2)  # Wait for the server to start
        self.driver = webdriver.Chrome()
        self.driver.get('http://localhost:5000/')

    def tearDown(self):
        self.driver.quit()
        self.process.terminate()
        self.process.wait()

    def login(self, username, password):
        self.driver.get('http://localhost:5000/login')
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.XPATH, '//button[text()="登录"]').click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/dashboard'))

    def test_user_login(self):
        self.login("test_user", "test_password")
        self.assertIn("欢迎", self.driver.page_source)

    def test_navigate_to_registration(self):
        self.driver.get('http://localhost:5000/login')
        self.driver.find_element(By.LINK_TEXT, "创建新账号").click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/register'))
        self.assertIn("注册", self.driver.page_source)

    def test_1user_registration(self):
        self.driver.get('http://localhost:5000/register')
        self.driver.find_element(By.NAME, 'username').send_keys("new_user")
        self.driver.find_element(By.NAME, 'email').send_keys("new_user@example.com")
        self.driver.find_element(By.NAME, 'password').send_keys("new_password")
        self.driver.find_element(By.NAME, 'confirm').send_keys("new_password")
        self.driver.find_element(By.XPATH, '//button[text()="注册"]').click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/login'))
        self.assertIn("注册成功，请登录", self.driver.page_source)

    def test_view_introduction(self):
        self.login("test_user", "test_password")
        self.driver.find_element(By.LINK_TEXT, "介绍").click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/intro'))
        self.assertIn("环保生活简介", self.driver.page_source)

    def test_view_and_submit_tips(self):
        self.login("test_user", "test_password")
        self.driver.find_element(By.LINK_TEXT, "小贴士").click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/tips'))
        self.assertIn("环保小贴士", self.driver.page_source)
        
        # Submit a new tip
        self.driver.find_element(By.NAME, 'title').send_keys("Test Tip")
        self.driver.find_element(By.NAME, 'content').send_keys("This is a test tip.")
        self.driver.find_element(By.XPATH, '//button[text()="提交小贴士"]').click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/tips'))
        self.assertIn("小贴士已提交", self.driver.page_source)

    def test_access_and_add_resources(self):
        self.login("test_user", "test_password")
        self.driver.find_element(By.LINK_TEXT, "资源").click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/resources'))
        self.assertIn("外部资源", self.driver.page_source)
        
        # Add a new resource
        self.driver.find_element(By.NAME, 'title').send_keys("Test Resource")
        self.driver.find_element(By.NAME, 'link').send_keys("http://example.com")
        self.driver.find_element(By.XPATH, '//button[text()="添加资源"]').click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/resources'))
        self.assertIn("资源已添加", self.driver.page_source)

    def test_participate_in_forum(self):
        self.login("test_user", "test_password")
        self.driver.find_element(By.LINK_TEXT, "社区").click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/forum'))
        self.assertIn("社区论坛", self.driver.page_source)
        
        # Submit a new forum post
        self.driver.find_element(By.NAME, 'subject').send_keys("Test Forum Post")
        self.driver.find_element(By.NAME, 'message').send_keys("This is a test forum post.")
        self.driver.find_element(By.XPATH, '//button[text()="发布帖子"]').click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/forum'))
        self.assertIn("帖子已发布", self.driver.page_source)

    def test_profile_management(self):
        self.login("test_user", "test_password")
        self.driver.find_element(By.LINK_TEXT, "个人资料").click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/profile'))
        self.assertIn("个人资料", self.driver.page_source)
        
        # Update profile information
        self.driver.find_element(By.NAME, 'full_name').send_keys("Test User")
        self.driver.find_element(By.NAME, 'bio').send_keys("This is a test bio.")
        self.driver.find_element(By.XPATH, '//button[text()="保存"]').click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/profile'))
        self.assertIn("个人信息已更新", self.driver.page_source)

    def test_user_logout(self):
        self.login("test_user", "test_password")
        self.driver.find_element(By.LINK_TEXT, "登出").click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/login'))
        self.assertIn("登录", self.driver.page_source)

    def test_contact_support(self):
        self.login("test_user", "test_password")
        self.driver.find_element(By.LINK_TEXT, "联系支持").click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/contact'))
        self.assertIn("联系支持", self.driver.page_source)
        
        # Submit a contact support message
        self.driver.find_element(By.NAME, 'subject').send_keys("Test Subject")
        self.driver.find_element(By.NAME, 'message').send_keys("This is a test message.")
        self.driver.find_element(By.XPATH, '//button[text()="发送给支持团队"]').click()
        WebDriverWait(self.driver, 10).until(EC.url_contains('/contact'))
        self.assertIn("已发送给支持团队", self.driver.page_source)

if __name__ == '__main__':
    unittest.main()
