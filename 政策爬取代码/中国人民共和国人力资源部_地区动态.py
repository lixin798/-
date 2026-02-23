import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 设置目标 URL
url = 'https://www.mohrss.gov.cn/SYrlzyhshbzb/dongtaixinwen/dfdt/'

# 发起请求获取网页内容
response = requests.get(url)
response.encoding = 'utf-8'

# 使用 BeautifulSoup 解析网页
soup = BeautifulSoup(response.text, 'html.parser')

# 定位到新闻条目容器
news_container = soup.find('div', class_='serviceMainListConType')

# 获取所有新闻条目
news_items = news_container.find_all('div', class_='serviceMainListTabCon')

# 遍历并提取信息
for item in news_items:
    # 提取标题
    title_tag = item.find('a')
    title = title_tag.get_text(strip=True) if title_tag else '未知标题'

    # 提取链接
    link = urljoin(url, title_tag['href']) if title_tag else '未知链接'

    # 提取发布日期
    date_tag = item.find('span', class_='organMenuTxtLink')
    date = date_tag.get_text(strip=True) if date_tag else '未知日期'

    # 打印结果
    print("中华人民共和国人力资源部_地方动态:")
    print(f"标题：{title}")
    print(f"链接：{link}")
    print(f"发布日期：{date}")
    print('-' * 40)