from urllib.parse import urljoin
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from bs4 import BeautifulSoup
import time

# 设置 Selenium WebDriver
service = Service(EdgeChromiumDriverManager().install())
driver = webdriver.Edge(service=service)

# 打开目标网页
driver.get('https://www.yicai.com/brief/')

# 等待页面加载（根据需要调整等待时间）
time.sleep(5)

# 获取页面源代码
page_source = driver.page_source

# 使用 BeautifulSoup 解析页面源代码
soup = BeautifulSoup(page_source, 'html.parser')

# 查找快讯内容部分的 HTML 元素
brief_list = soup.find('div', id='onlist').find_all('li', class_='m-brief')

# 遍历快讯列表，提取快讯时间、标题、内容、链接、股票信息和热度
for brief in brief_list:
    time_element = brief.find('span').text.strip()
    title_element = brief.find('b').text.strip()

    # 提取内容，确保内容存在
    content_p = brief.find('p')
    if content_p and content_p.text:
        content_element = content_p.text.replace(time_element, '').replace(title_element, '').strip()
    else:
        content_element = '无内容信息'

    # 提取链接
    link_element = brief.find('a')
    if link_element and link_element['href']:
        link = urljoin('https://www.yicai.com', link_element['href'])
    else:
        link = '无链接信息'

    # 提取股票信息
    stock_info = []
    stock_elements = brief.find_all('li', class_='stockinfo')
    for stock in stock_elements:
        stock_market = stock.find('i', class_='img3').text.strip()
        stock_name = stock.find('span', class_='stockname').text.strip()
        stock_change = stock.find('span', class_='updownper').text.strip()
        stock_info.append(f'{stock_market} {stock_name} {stock_change}')

    # 提取热度信息
    hotnum_element = brief.find('span', class_='hotnum').text.strip()
    print(f"第一财经_快讯:")
    print(f'时间:{time_element}')
    print(f'标题:{title_element}')
    print(f'内容:{content_element}')
    print(f'链接:{link}')
    if stock_info:
        print('股票信息:')
        for stock in stock_info:
            print(f'  {stock}')
    print(f'热度:{hotnum_element}')
    print('---')

# 关闭浏览器
driver.quit()