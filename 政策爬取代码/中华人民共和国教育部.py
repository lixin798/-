import requests
from bs4 import BeautifulSoup

# 目标URL
url = 'http://www.moe.gov.cn/was5/web/search?channelid=239993'

# 请求头
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
}

# 发送HTTP请求
response = requests.get(url, headers=headers)

# 检查请求是否成功
if response.status_code == 200:
    # 使用BeautifulSoup解析HTML内容
    soup = BeautifulSoup(response.text, 'html.parser')

    # 找到所有的新闻条目
    news_list = soup.find('div', class_='scy_lbsj-right-nr').find('ul').find_all('li')

    # 遍历新闻条目，提取信息
    for news in news_list:
        # 提取新闻标题
        title = news.find('a').get_text(strip=True)
        # 提取新闻链接
        link = news.find('a')['href']
        # 提取发布日期
        date = news.find('span').get_text(strip=True)

        # 打印提取的信息
        print('中华人民共和国教育部:')
        print(f'日期: {date}')
        print(f'标题: {title}')
        print(f'链接: {link}')

        print('---')
else:
    print('请求失败，状态码：', response.status_code)