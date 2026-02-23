import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 设置 URL
url = 'https://gk.mnr.gov.cn/'

# 发起请求获取网页内容
response = requests.get(url)
response.encoding = 'utf-8'

# 使用 BeautifulSoup 解析网页
soup = BeautifulSoup(response.text, 'html.parser')

# 定位到表格容器
table_container = soup.find('div', class_='table-wrap', id='table-wrap')

if table_container:
    # 查找表格
    table = table_container.find('table')

    # 查找表格中的所有行
    rows = table.find_all('tr')

    # 遍历表格行并提取数据
    for row in rows:
        # 提取序号
        xh = row.find('td', class_='xh-text')
        if xh:
            print(f"序号: {xh.text.strip()}")

        # 提取标题和链接
        bt = row.find('td', class_='bt-text')
        if bt:
            title = bt.find('a').text.strip()
            relative_link = bt.find('a')['href']
            # 将相对链接转换为绝对链接
            absolute_link = urljoin(url, relative_link)
            print("中华人民共和国自然资源部_最新政策:")
            print(f"标题: {title}")
            print(f"链接: {absolute_link}")

        # 提取下载链接
        xz = row.find('td', class_='xz-text')
        if xz:
            download_links = xz.find_all('a')
            for link in download_links:
                print(f"下载链接: {link['href']}")

        # 提取发布日期
        date = row.find('p', class_='date')
        if date:
            print(f"发布日期: {date.text.strip()}")

        print('-' * 40)
else:
    print("未找到表格容器。")