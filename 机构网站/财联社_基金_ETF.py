from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from datetime import datetime

# 目标URL
url = "https://www.cls.cn/depth?id=1110"

# 设置Selenium WebDriver
service = Service(executable_path=r"C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe")
options = Options()
options.add_argument("start-maximized")  # 设置窗口最大化
options.add_argument("--disable-blink-features=AutomationControlled")  # 防止检测

# 初始化WebDriver
driver = webdriver.Edge(service=service, options=options)

# 打开目标网页
driver.get(url)

# 等待页面加载
time.sleep(5)

# 加载更多新闻条目
try:
    while True:
        load_more_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CLASS_NAME, "list-more-button"))
        )
        load_more_button.click()
        time.sleep(2)  # 等待加载
except Exception as e:
    print("没有更多新闻条目或加载更多按钮不可点击。")

# 获取页面源码
html = driver.page_source

# 使用BeautifulSoup解析HTML
from bs4 import BeautifulSoup

soup = BeautifulSoup(html, 'html.parser')

# 找到包含新闻条目的容器
news_items = soup.find_all('div', class_='subject-interest-list')

# 获取当前日期
today = datetime.now().strftime("%Y-%m-%d")

# 检查是否找到新闻条目
if news_items:
    news_list = []
    # 遍历每个新闻条目
    for item in news_items:
        # 提取发布时间
        time_tag = item.find('div', class_='f-r f-s-12 c-999 subject-interest-time')
        if time_tag:
            time_info = time_tag.text.strip()
            # 提取时间部分
            time_part = time_info.split('阅')[0].strip()
            # 检查是否为当天
            if "小时前" in time_part or "分钟前" in time_part:
                # 提取标题和链接
                title_tag = item.find('a', class_='f-w-b c-222 link-hover')
                if title_tag:
                    title = title_tag.text.strip()
                    link = title_tag['href']

                # 提取简介
                brief_tag = item.find('div', class_='f-s-14 c-666 line2 subject-interest-brief')
                if brief_tag:
                    brief = brief_tag.text.strip()

                # 提取阅读量并转换为整数
                views = int(''.join(filter(str.isdigit, time_info.split('阅')[1])))

                news_list.append({
                    'title': title,
                    'link': f"https://www.cls.cn{link}",
                    'brief': brief,
                    'views': views,
                    'time_info': time_info
                })

    # 按阅读量从高到低排序
    news_list_sorted = sorted(news_list, key=lambda x: x['views'], reverse=True)

    # 输出排序后的新闻条目
    for idx, news in enumerate(news_list_sorted, start=1):
        print("财联社_基金_ETF:")
        print(f"排名 {idx}:")
        print(f"标题: {news['title']}")
        print(f"链接: {news['link']}")
        print(f"简介: {news['brief']}")
        print(f"发布时间和阅读量: {news['time_info']}")
        print("-" * 50)
else:
    print("未找到新闻条目")
    # 打印页面的HTML内容，以便检查
    print(soup.prettify())

# 关闭WebDriver
driver.quit()