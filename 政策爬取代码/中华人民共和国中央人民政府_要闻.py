import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 目标URL
url = 'https://www.gov.cn/yaowen/'

# 发送HTTP请求
response = requests.get(url)
response.encoding = 'utf-8'  # 根据网页的实际编码进行调整

# 检查请求是否成功
if response.status_code == 200:
    # 使用BeautifulSoup解析HTML内容
    soup = BeautifulSoup(response.text, 'html.parser')

    # 根据网页结构提取最新政策信息
    news_box = soup.find('div', class_='news_box show')  # 根据class找到新闻部分
    if news_box:
        policy_list = news_box.find_all('li')  # 找到所有的li标签
        for policy in policy_list:
            # 获取政策标题和链接
            link = policy.find('a')
            if link:
                policy_title = link.get_text(strip=True)  # 获取政策标题
                policy_url = urljoin(url, link['href'])  # 拼接完整的URL

                # 获取成文日期
                publish_date_span = policy.find('span', class_='date')  # 查找成文日期
                publish_date = publish_date_span.get_text(strip=True) if publish_date_span else '未知成文日期'

                print('中华人民共和国中央人民政府_要闻:')
                print(f'政策标题: {policy_title}')
                print(f'政策链接: {policy_url}')
                print(f'成文日期: {publish_date}')
                print('---')
    else:
        print('没有找到新闻部分。')
else:
    print('请求失败，状态码：', response.status_code)