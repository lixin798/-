import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 目标网页 URL
url = 'https://www.yicai.com/topic/'

# 发送 HTTP 请求获取网页内容
response = requests.get(url)

# 检查请求是否成功
if response.status_code == 200:
    # 使用 BeautifulSoup 解析页面源代码
    soup = BeautifulSoup(response.text, 'html.parser')

    # 查找图集内容部分的 HTML 元素
    topic_list = soup.find('div', id='newslist').find_all('a', class_='f-db')

    # 遍历图集列表，提取图集标题、链接、图片链接和热度
    for topic in topic_list:
        link = urljoin(url, topic['href'])
        title = topic.find('h2').text.strip()
        content = topic.find('p').text.strip()
        images = [img['src'] for img in topic.find_all('img')]
        hotnum = topic.find('span', class_='news_hot').text.strip()
        print("第一财经_专题:")
        print(f'标题:{title}')
        print(f'链接:{link}')
        print(f'内容:{content}')
        print(f'图片链接:')
        for img in images:
            print(f'  {img}')
        print(f'热度:{hotnum}')
        print('---')
else:
    print('请求失败，状态码：', response.status_code)