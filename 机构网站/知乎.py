from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
import time

# 设置Microsoft Edge WebDriver的路径
edge_driver_path = r"C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe"  # 替换为你的实际路径

# 初始化WebDriver
service = Service(edge_driver_path)
driver = webdriver.Edge(service=service)

# 打开目标网页
url = "https://www.zhihu.com/knowledge-plan/hot-question/hot/0/hour"  # 替换为你需要爬取的网页地址
driver.get(url)

# 等待页面加载
time.sleep(5)  # 根据页面加载速度调整等待时间

# 模拟用户操作（例如滚动页面）
for _ in range(5):
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)  # 等待页面加载更多内容

# 获取页面内容
page_source = driver.page_source

# 使用BeautifulSoup解析页面内容
from bs4 import BeautifulSoup
soup = BeautifulSoup(page_source, 'html.parser')

# 提取问题和相关信息
questions = soup.find_all('div', class_='css-15kzvwj')  # 根据实际页面结构调整选择器
for question in questions:
    link = question.find('a', class_='css-2ietpx')
    if link:
        question_text = link.get_text(strip=True)
        question_url = link['href']
        print("知乎:")
        print(f"问题: {question_text}")
        print(f"链接: {question_url}")
        print("-" * 50)

# 关闭浏览器
driver.quit()