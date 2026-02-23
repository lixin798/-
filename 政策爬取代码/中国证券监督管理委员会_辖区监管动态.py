from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
import time

def scrape_dynamic_content_with_selenium(url):
    # 设置Selenium浏览器驱动为Microsoft Edge
    service = Service(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service)

    # 访问网页
    driver.get(url)

    # 等待页面加载，这里等待5秒，根据实际情况调整
    time.sleep(5)  # 可能需要调整等待时间

    # 根据网页结构提取辖区监管动态信息
    try:
        news_list = driver.find_element(By.CSS_SELECTOR, 'ul.list')  # 根据CSS选择器找到新闻列表
        news_items = news_list.find_elements(By.TAG_NAME, 'li')  # 查找所有的li标签

        for news_item in news_items:
            jurisdiction = news_item.find_element(By.TAG_NAME, 'span').text  # 获取辖区
            news_title = news_item.find_element(By.TAG_NAME, 'a').text  # 获取新闻标题
            news_link = news_item.find_element(By.TAG_NAME, 'a').get_attribute('href')  # 获取新闻链接
            news_date = news_item.find_element(By.CLASS_NAME, 'date').text  # 获取新闻日期

            # 打印新闻信息
            print('中国证券监督管理委员会_辖区监管动态:')
            print("辖区:", jurisdiction)
            print("新闻标题:", news_title)
            print("新闻链接:", news_link)
            print("新闻日期:", news_date)
            print('---')

    except Exception as e:
        print("爬取过程中发生错误:", e)

    # 关闭浏览器
    driver.quit()

# 目标URL
url = 'http://www.csrc.gov.cn/csrc/c100030/common_xq_list.shtml'

# 调用函数
scrape_dynamic_content_with_selenium(url)