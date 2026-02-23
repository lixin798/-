import requests
from bs4 import BeautifulSoup

# 目标网页URL
url = 'http://www.pbc.gov.cn/rmyh/3963412/3963426/index.html'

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
            # 打印链接文本和链接地址
            print('中国人民银行_政策解读_答记者问:')
            print(f'标题:{link.text.strip()}')
            print(f'链接:{link['href']}')
            # 找到链接旁边的时间
            time_tag = link.find_next('span', class_='hui12')
            if time_tag:
                print(f'时间:{time_tag.text.strip()}')
                print('------------------------------')
else:
    print('Failed to retrieve the webpage')