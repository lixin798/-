from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
import time

def scrape_news_with_selenium(url):
    # 设置Selenium浏览器驱动为Microsoft Edge
    service = Service(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service)

    # 访问网页
    driver.get(url)

    # 等待页面加载
    time.sleep(5)  # 可能需要调整等待时间

    # 根据网页结构提取新闻信息
    news_items = driver.find_elements(By.CSS_SELECTOR, 'ul.list li')
    for news_item in news_items:
        news_title = news_item.find_element(By.TAG_NAME, 'a').text
        news_link = news_item.find_element(By.TAG_NAME, 'a').get_attribute('href')
        news_date = news_item.find_element(By.CLASS_NAME, 'date').text

        # 打印新闻信息
        print("中国证券监督管理委员会_证券会要闻:")
        print(f'新闻标题: {news_title}')
        print(f'新闻链接: {news_link}')
        print(f'新闻日期: {news_date}')
        print('---')

    # 关闭浏览器
    driver.quit()

# 目标URL
url = 'http://www.csrc.gov.cn/csrc/c100028/common_xq_list.shtml'

# 调用函数
scrape_news_with_selenium(url)