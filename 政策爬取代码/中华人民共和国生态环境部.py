import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 目标URL
base_url = 'https://www.mee.gov.cn'
target_url = 'https://www.mee.gov.cn/zcwj/gwywj/'

# 发送HTTP请求
response = requests.get(target_url)
response.encoding = 'utf-8'

# 检查请求是否成功
if response.status_code == 200:
    soup = BeautifulSoup(response.text, 'html.parser')

    # 找到包含列表的div
    list_div = soup.find('div', class_='bd mobile_list')

    # 提取列表内容
    if list_div:
        list_items = list_div.find('ul').find_all('li')
        for item in list_items:
            date = item.find('span', class_='date').text.strip()
            title_link = item.find('a')
            title = title_link.text.strip()
            relative_link = title_link['href']
            # 将相对链接转换为完整链接
            link = urljoin(base_url, relative_link)

            # 打印提取的数据
            print("中华人民共和国生态环境部:")
            print(f'日期: {date}')
            print(f'标题: {title}')
            print(f'链接: {link}')
            print('---')

            # 检查链接是否有效
            try:
                link_response = requests.head(link, allow_redirects=True)
                print(f"链接状态码：{link_response.status_code}")  # 打印状态码检查链接是否有效
            except Exception as e:
                print(f"检查链接时出错: {e}")
    else:
        print('没有找到指定的div')
else:
    print('请求失败，状态码：', response.status_code)