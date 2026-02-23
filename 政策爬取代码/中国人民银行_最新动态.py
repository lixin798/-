import requests
from bs4 import BeautifulSoup

# 目标网页URL
url = 'http://www.pbc.gov.cn/'

# 发送HTTP请求
response = requests.get(url)
response.encoding = 'utf-8'

# 检查请求是否成功
if response.status_code == 200:
    # 使用BeautifulSoup解析HTML内容
    soup = BeautifulSoup(response.text, 'html.parser')

    # 找到特定的div标签，包含行领导及最新动态区的内容
    hang_ld_div = soup.find('div', {'class': 'hangld'})

    # 检查是否找到了该div标签
    if hang_ld_div:
        # 找到所有的table标签
        tables = hang_ld_div.find_all('table')

        # 遍历所有的table标签，提取信息
        for table in tables:
            # 找到所有的a标签（链接）
            links = table.find_all('a')
            for link in links:
                # 打印链接文本和链接地址
                title = link.text.strip()
                href = link['href']
                print('中国人民银行_最新动态:')
                print(f'标题: {title}')
                print(f'链接: {url}{href}')  # 注意：这里假设链接是相对路径，所以需要拼接基础URL
else:
    print('Failed to retrieve the webpage')