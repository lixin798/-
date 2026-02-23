from urllib.parse import urljoin
from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time

# 设置 Selenium WebDriver
options = Options()
options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3")
driver = webdriver.Edge(options=options)

# 打开目标网页
driver.get('https://www.yicai.com/brief/')

# 等待页面加载（根据需要调整等待时间）
time.sleep(5)

# 使用 WebDriverWait 等待页面中的特定元素加载完成
try:
    element = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "onlist"))
    )
finally:
    # 获取页面源代码
    page_source = driver.page_source

    # 使用 BeautifulSoup 解析页面源代码
    soup = BeautifulSoup(page_source, 'html.parser')

    # 查找快讯内容部分的 HTML 元素
    brief_list = soup.find('div', id='onlist').find_all('li', class_='m-brief')

    # 遍历快讯列表，提取快讯时间、标题、内容、链接、股票信息和热度
    for brief in brief_list:
        time_element = brief.find('span', class_='f-fl').text.strip() if brief.find('span', class_='f-fl') else '无时间信息'
        title_element = brief.find('b').text.strip() if brief.find('b') else '无标题信息'
        content_p = brief.find('p')
        content_element = content_p.text.strip() if content_p and content_p.text else '无内容信息'
        link_element = brief.find('a')
        link = urljoin('https://www.yicai.com', link_element['href']) if link_element and link_element[
            'href'] else '无链接信息'
        stock_info = []
        stock_elements = brief.find_all('li', class_='stockinfo')
        for stock in stock_elements:
            stock_market = stock.find('i', class_='img3').text.strip() if stock.find('i', class_='img3') else ''
            stock_name = stock.find('span', class_='stockname').text.strip() if stock.find('span',
                                                                                           class_='stockname') else ''
            stock_change = stock.find('span', class_='updownper').text.strip() if stock.find('span',
                                                                                             class_='updownper') else ''
            stock_info.append(f'{stock_market} {stock_name} {stock_change}')
        hotnum_element = brief.find('span', class_='hotnum').text.strip() if brief.find('span',
                                                                                        class_='hotnum') else '0'
        print("第一财经_盯盘:")
        print(f'标题:{title_element}')
        print(f'内容:{content_element}')
        if stock_info:
            print('股票信息:')
            for stock in stock_info:
                print(f'  {stock}')
        print(f'热度:{hotnum_element}')
        print('---')

    # 关闭浏览器
    driver.quit()