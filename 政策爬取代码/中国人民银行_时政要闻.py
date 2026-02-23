import requests
from bs4 import BeautifulSoup

# 目标网页URL
url = 'http://www.pbc.gov.cn/goutongjiaoliu/113456/2164857/index.html'

# 发送HTTP请求
response = requests.get(url)
response.encoding = 'utf-8'

# 检查请求是否成功
if response.status_code == 200:
    # 使用BeautifulSoup解析HTML内容
    soup = BeautifulSoup(response.text, 'html.parser')

    # 找到特定的div标签
    div_content = soup.find('div', {'style': 'height:480px'})

    # 找到所有的table标签
    tables = div_content.find_all('table')

    # 遍历所有的table标签，提取信息
    for table in tables:
        # 找到所有的a标签（链接）
        links = table.find_all('a')
        for link in links:
            # 找到链接旁边的时间
            time_tag = link.find_next('span', class_='hui12')
            if time_tag:
                print('中国人民银行_时政要闻:')
                print(time_tag.text)
                print(link.text)
                print(link['href'])
                print('---------------------------------------')
            else:
                print(link.text, link['href'])
else:
    print('Failed to retrieve the webpage')



# from selenium import webdriver
# from selenium.webdriver.edge.service import Service
# from selenium.webdriver.common.by import By
# from webdriver_manager.microsoft import EdgeChromiumDriverManager
# from bs4 import BeautifulSoup
# import time
#
# # 设置Selenium WebDriver，使用Microsoft Edge
# service = Service(EdgeChromiumDriverManager().install())
# driver = webdriver.Edge(service=service)
#
# # 目标网页URL
# url = 'http://www.pbc.gov.cn/goutongjiaoliu/113456/2164857/index.html'
#
# try:
#     # 使用WebDriver访问网页
#     driver.get(url)
#
#     # 等待页面JavaScript加载完成
#     time.sleep(5)  # 根据实际情况调整等待时间
#
#     # 获取页面源代码
#     html = driver.page_source
#
#     # 使用BeautifulSoup解析HTML内容
#     soup = BeautifulSoup(html, 'html.parser')
#
#     # 找到特定的div标签
#     div_content = soup.find('div', {'style': 'height:480px'})
#
#     # 找到所有的table标签
#     tables = div_content.find_all('table')
#
#     # 遍历所有的table标签，提取信息
#     for table in tables:
#         # 找到所有的a标签（链接）
#         links = table.find_all('a')
#         for link in links:
#             # 找到链接文本
#             link_text = link.text.strip()
#             # 找到链接地址
#             link_href = link['href']
#             # 找到链接旁边的时间
#             time_tag = link.find_next('span', class_='hui12')
#             if time_tag:
#                 time_text = time_tag.text.strip()
#             else:
#                 time_text = 'No time provided'
#             # 打印链接文本、链接地址和时间
#             print('中国人民银行_时政要闻:')
#             print(f'标题: {link_text}')
#             print(f'链接: {link_href}')
#             print(f'时间: {time_text}')
#             print('---------------------------------------')
#
# except Exception as e:
#     print(f"An error occurred: {e}")
# finally:
#     # 关闭WebDriver
#     driver.quit()