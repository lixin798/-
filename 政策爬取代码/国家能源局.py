from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
import time

def scrape_nea_files_with_selenium(url):
    # 设置Selenium浏览器驱动为Microsoft Edge
    service = Service(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service)

    # 访问网页
    driver.get(url)

    # 等待页面加载，这里等待5秒，根据实际情况调整
    time.sleep(5)

    try:
        # 找到包含文件列表的ul元素
        file_list_ul = driver.find_element(By.CSS_SELECTOR, 'div.content ul#showData0')
        if file_list_ul:
            # 提取文件信息
            for li in file_list_ul.find_elements(By.TAG_NAME, 'li'):
                file_link = li.find_element(By.TAG_NAME, 'a').get_attribute('href')
                file_name = li.find_element(By.TAG_NAME, 'a').text
                publish_date = li.find_element(By.CLASS_NAME, 'sj').text

                # 打印文件信息
                print('中国能源局_最新文件:')
                print(f'文件链接: {file_link}')
                print(f'文件名称: {file_name}')
                print(f'发布日期: {publish_date}')
                print('---')
        else:
            print('没有找到文件列表ul')
    except Exception as e:
        print(f'在爬取过程中发生错误: {e}')

    # 关闭浏览器
    driver.quit()

# 目标URL
url = 'https://www.nea.gov.cn/policy/zxwj.htm'

# 调用函数
scrape_nea_files_with_selenium(url)