import requests
from bs4 import BeautifulSoup

# 目标URL
url = 'http://www.csrc.gov.cn/csrc/c100027/common_list.shtml'

# 发送HTTP请求
response = requests.get(url)
response.encoding = 'utf-8'  # 根据网页的实际编码进行调整

# 检查请求是否成功
if response.status_code == 200:
    # 使用BeautifulSoup解析HTML内容
    soup = BeautifulSoup(response.text, 'html.parser')

    # 根据网页结构提取时政要闻信息
    news_list = soup.find('ul', class_='list')  # 根据class找到新闻列表的ul
    if news_list:
        news_items = news_list.find_all('li')  # 查找所有的li标签
        for news_item in news_items:
            news_title = news_item.find('a').get_text(strip=True)  # 获取新闻标题
            news_link = news_item.find('a')['href']  # 获取新闻链接
            news_date = news_item.find('span', class_='date').get_text(strip=True)  # 获取新闻日期

            # 打印新闻信息
            print("中国证券监督管理委员会_新闻发布:")
            print(f'新闻标题: {news_title}')
            print(f'新闻链接: {news_link}')
            print(f'新闻日期: {news_date}')
            print('---')
    else:
        print('没有找到新闻列表。')
else:
    print('请求失败，状态码：', response.status_code)