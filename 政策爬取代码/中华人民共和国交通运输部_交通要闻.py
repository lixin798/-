import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 定义基础 URL
base_url = "https://www.mot.gov.cn/jiaotongyaowen/"

# 构造目标 URL
url = f"{base_url}index.html"

# 获取网页内容
response = requests.get(url)
response.encoding = 'utf-8'
html_content = response.text

# 使用 BeautifulSoup 解析 HTML
soup = BeautifulSoup(html_content, 'html.parser')

# 找到新闻列表容器
news_containers = soup.find_all('div', class_='tab-pane active lb_180625_list')

# 存储新闻列表
all_news = []

for container in news_containers:
    news_items = container.find_all('a', class_='list-group-item')
    for item in news_items:
        title = item.get('title').strip()
        link = item.get('href').strip()
        # 拼接完整的链接
        full_link = urljoin(base_url, link)
        date = item.find('span', class_='badge').text.strip()
        all_news.append({
            '标题': title,
            '链接': full_link,
            '日期': date
        })

# 打印新闻列表
for news in all_news:
    print('中华人民共和国交通运输部_交通要闻:')
    print(f"标题: {news['标题']}")
    print(f"链接: {news['链接']}")
    print(f"日期: {news['日期']}")
    print('-' * 30)