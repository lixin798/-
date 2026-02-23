import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 目标URL
base_url = 'https://www.mofcom.gov.cn'
url = 'https://www.mofcom.gov.cn/zcfb/index.html'

# 发送HTTP请求
response = requests.get(url)
response.encoding = 'utf-8'  # 根据网页的实际编码进行调整

# 检查请求是否成功
if response.status_code == 200:
    # 使用BeautifulSoup解析HTML内容
    soup = BeautifulSoup(response.text, 'html.parser')

    # 根据网页结构提取最新政策信息
    policy_list = soup.find('ul', class_='policy-list f-mt20')
    if policy_list:
        policies = policy_list.find_all('li')
        for policy in policies:
            policy_title = policy.find('a').get_text(strip=True)  # 获取政策标题
            policy_link = policy.find('a')['href']  # 获取政策链接
            policy_date = policy.find('span').get_text(strip=True)  # 获取政策日期

            # 将相对链接转换为绝对链接
            full_policy_link = urljoin(base_url, policy_link)

            # 打印政策信息
            print("中国人民共和国商务部:")
            print(f'政策标题: {policy_title}')
            print(f'政策链接: {full_policy_link}')
            print(f'政策日期: {policy_date}')
            print('---')
    else:
        print('没有找到政策列表。')
else:
    print('请求失败，状态码：', response.status_code)