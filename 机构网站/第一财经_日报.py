import requests
from bs4 import BeautifulSoup

# 基础URL
base_url = 'https://www.yicai.com/epaper/pc/202501/16/'

# 页面编号
page_numbers = [f'node_A{i:02d}.html' for i in range(1, 13)]

# 循环爬取每个页面
for page in page_numbers:
    url = base_url + page
    print(f'正在爬取: {url}')

    # 发送GET请求
    response = requests.get(url)
    response.encoding = 'utf-8'

    # 检查请求是否成功
    if response.status_code == 200:
        # 解析HTML内容
        soup = BeautifulSoup(response.text, 'html.parser')

        # 提取新闻列表
        news_list = soup.find('div', class_='newslist')
        if news_list:
            news_items = news_list.find_all('li')

            # 遍历新闻列表，提取新闻标题和内容
            for item in news_items:
                title = item.find('h3').text.strip()
                link = item.find('a')['href']
                content = item.find('p').text.strip()
                print("第一财经_日报:")
                print(f'标题: {title}  ')
                print(f'链接:{link}')
                print(f'内容: {content}')
                print('---')
        else:
            print('未找到新闻列表')
    else:
        print(f'请求失败，状态码: {response.status_code}')