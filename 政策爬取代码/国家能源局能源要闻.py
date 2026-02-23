from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
import time

def scrape_nea_news_with_selenium(url):
    # 设置Selenium浏览器驱动为Microsoft Edge
    service = Service(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service)

    # 访问网页
    driver.get(url)

    # 等待页面加载，这里等待5秒，根据实际情况调整
    time.sleep(5)

    try:
        # 找到包含新闻列表的ul元素
        news_list_ul = driver.find_element(By.CSS_SELECTOR, 'div.box01 ul#showData0')
        if news_list_ul:
            # 提取新闻信息
            for li in news_list_ul.find_elements(By.TAG_NAME, 'li'):
                title = li.find_element(By.TAG_NAME, 'a').text
                link = li.find_element(By.TAG_NAME, 'a').get_attribute('href')
                date = li.find_element(By.CLASS_NAME, 'sj').text

                # 打印新闻信息
                print('中国能源局_要闻:')
                print(f'标题: {title}')
                print(f'链接: {link}')
                print(f'日期: {date}')
                print('---')
        else:
            print('没有找到新闻列表ul')
    except Exception as e:
        print(f'在爬取过程中发生错误: {e}')

    # 关闭浏览器
    driver.quit()

# 目标URL
url = 'https://www.nea.gov.cn/xwzx/nyyw.htm'

# 调用函数
scrape_nea_news_with_selenium(url)