import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 设置 URL
url = 'https://www.gov.cn/zhengce/zuixin/'

# 发起请求获取网页内容
response = requests.get(url)
response.encoding = 'utf-8'

# 使用 BeautifulSoup 解析网页
soup = BeautifulSoup(response.text, 'html.parser')

# 定位到需要爬取的 div（修正后的 CSS 类名）
news_list = soup.find('div', class_='list list_1 list_2')

# 检查是否找到新闻列表
if news_list:
    # 获取所有新闻条目
    news_items = news_list.find_all('li')

    # 遍历并提取信息
    for item in news_items:
        title_tag = item.find('a')
        date_tag = item.find('span', class_='date')

        if title_tag and date_tag:
            # 获取标题
            title = title_tag.get_text(strip=True)

            # 获取链接并转换为绝对路径
            link = title_tag['href']
            absolute_link = urljoin(url, link) if not link.startswith('http') else link

            # 获取发布日期
            date = date_tag.get_text(strip=True)

            # 打印结果
            print(f"标题: {title}")
            print(f"链接: {absolute_link}")
            print(f"发布日期: {date}")
            print('-' * 40)
else:
    print("未找到新闻条目列表。")