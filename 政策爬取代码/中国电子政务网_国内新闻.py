import requests
from bs4 import BeautifulSoup

# 目标网页URL
url = 'http://www.e-gov.org.cn/cat-2.html'

# 发送HTTP请求
response = requests.get(url)

# 检查请求是否成功
if response.status_code == 200:
    # 使用BeautifulSoup解析HTML内容
    soup = BeautifulSoup(response.text, 'html.parser')

    # 找到特定的div标签
    search_list_div = soup.find('div', id='search_list')

    # 找到所有的table标签
    tables = search_list_div.find_all('table')

    # 遍历所有的table标签，提取信息
    for table in tables:
        # 找到所有的tr标签
        tr_tags = table.find_all('tr')
        for tr in tr_tags:
            # 找到所有的td标签
            td_tags = tr.find_all('td')
            for i, td in enumerate(td_tags):
                # 找到a标签（链接）
                if i % 2 == 0:  # 假设链接在奇数位置
                    a_tag = td.find('a')
                    if a_tag:
                        # 获取链接文本和链接地址
                        title = a_tag.text.strip()
                        href = a_tag['href']
                        # 获取发布日期，假设日期在下一个td标签的align="right"
                        date_tag = td_tags[i + 1] if (i + 1) < len(td_tags) else None
                        date = date_tag.text.strip() if date_tag else ''

                        # 打印链接文本、链接地址和发布日期
                        print('中国电子政务网_国内新闻:')
                        print(f'标题: {title}')
                        print(f'链接: http://www.e-gov.org.cn{href}')
                        print(f'日期: {date}')
                        print('---')  # 分隔线，用于区分不同的新闻条目
else:
    print('Failed to retrieve the webpage')