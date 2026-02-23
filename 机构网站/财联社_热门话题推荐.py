from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
import time

# 目标URL
url = "https://www.cls.cn/subject"

# 设置Selenium WebDriver
service = Service(executable_path=r'C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe')
options = Options()
options.add_argument("start-maximized")  # 设置窗口最大化
options.add_argument("--disable-blink-features=AutomationControlled")  # 防止检测

# 初始化WebDriver
driver = webdriver.Edge(service=service, options=options)

# 打开目标网页
driver.get(url)

# 等待页面加载
time.sleep(5)

# 获取页面源码
html = driver.page_source

# 使用BeautifulSoup解析HTML
from bs4 import BeautifulSoup

soup = BeautifulSoup(html, 'html.parser')

# 找到包含话题推荐的容器
recommend_items = soup.find_all('div', class_='home-recommend-item')

# 检查是否找到话题推荐
if recommend_items:
    print(f"找到 {len(recommend_items)} 个话题推荐")
    # 遍历每个话题推荐
    for item in recommend_items:
        # 提取话题名称和链接
        topic_name_tag = item.find('a', class_='home-subject-list-title')
        if topic_name_tag:
            topic_name = topic_name_tag.text.strip()
            topic_link = topic_name_tag['href']
            print(f"话题名称: {topic_name}")
            print(f"话题链接: https://www.cls.cn{topic_link}")

        # 提取关注数量
        follow_count_tag = item.find('div', class_='home-subject-list-number')
        if follow_count_tag:
            follow_count = follow_count_tag.text.strip()
            print(f"关注数量: {follow_count}")

        # 提取推荐文章
        articles = item.find_all('li', class_='home-subject-list-article-right')
        if articles:
            print("推荐文章:")
            for article in articles:
                article_tag = article.find('a')
                if article_tag:
                    article_title = article_tag.text.strip()
                    article_link = article_tag['href']
                    print(f"财联社_热门话题推荐:")
                    print(f"  - 标题: {article_title}")
                    print(f"    链接: https://www.cls.cn{article_link}")

        print("-" * 50)
else:
    print("未找到话题推荐")
    # 打印页面的HTML内容，以便检查
    print(soup.prettify())

# 关闭WebDriver
driver.quit()