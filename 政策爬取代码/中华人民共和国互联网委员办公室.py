import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 目标URL，移除了错误的HTML实体
base_url = 'https://www.cac.gov.cn'
url = 'https://www.cac.gov.cn/yaowen/szyw/A093601index_1.htm'

# 设置请求头
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
}

# 发送HTTP请求
response = requests.get(url, headers=headers)
response.encoding = 'utf-8'  # 根据网页的实际编码进行调整

# 检查请求是否成功
if response.status_code == 200:
    # 使用BeautifulSoup解析HTML内容
    soup = BeautifulSoup(response.text, 'html.parser')

    # 根据网页结构提取时政要闻信息
    news_list = soup.find('div', id='loadingInfoPage')
    if news_list:
        news_items = news_list.find_all('li')
        for news_item in news_items:
            title = news_item.find('a').get_text(strip=True)  # 获取标题
            relative_link = news_item.find('a')['href']  # 获取相对链接
            full_link = urljoin(base_url, relative_link)  # 转换为完整URL
            date = news_item.find('div', class_='times').get_text(strip=True)  # 获取日期

            # 打印时政要闻信息
            print('中华人民共和国互联网委员办公室_时政要闻:')
            print("标题:", title)
            print("链接:", full_link)
            print("日期:", date)
            print('---')
    else:
        print('没有找到时政要闻列表。')
else:
    print('请求失败，状态码：', response.status_code)