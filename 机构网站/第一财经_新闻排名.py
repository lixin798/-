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
driver.get('https://www.yicai.com/video/')

# 等待页面加载（根据需要调整等待时间）
time.sleep(5)

# 获取页面源代码
page_source = driver.page_source

# 使用 BeautifulSoup 解析页面源代码
soup = BeautifulSoup(page_source, 'html.parser')

# 查找视频排行部分的 HTML 元素
video_list = soup.find('div', class_='m-con m-list5').find_all('li')

# 遍历视频列表，提取视频标题、链接、热度和发布时间
for video in video_list:
    rank = video.find('span').text
    title = video.find('a').text
    link = video.find('a')['href']
    full_link = urljoin('https://www.yicai.com', link)

    # 打开每个视频页面
    driver.get(full_link)
    time.sleep(2)  # 等待页面加载

    # 获取视频页面的源代码
    video_page_source = driver.page_source

    # 使用 BeautifulSoup 解析视频页面的源代码
    video_soup = BeautifulSoup(video_page_source, 'html.parser')

    # 查找热度相关的元素
    hot_element = video_soup.find('a', class_='hashot f-fr')
    if hot_element and hot_element.find('sup'):
        hot_count = hot_element.find('sup').text
    else:
        hot_count = '无热度信息'

    # 查找发布时间相关的元素
    time_element = video_soup.find('em', class_='f-fl')
    if time_element:
        publish_time = time_element.text
    else:
        publish_time = '无发布时间信息'
    print("第一财经_新闻排名:")
    print(f'序列:{rank}')
    print(f'标题:{title}')
    print(f'链接:{full_link}')
    print(f'热度:{hot_count}')
    print(f'发布时间:{publish_time}')
    print('---')

# 关闭浏览器
driver.quit()