import requests
from bs4 import BeautifulSoup

# 目标URL
url = 'http://www.mof.gov.cn/zhengwuxinxi/zhengcefabu/'

# 发送HTTP请求
response = requests.get(url)
response.encoding = 'utf-8'  # 根据网页的实际编码进行调整

# 检查请求是否成功
if response.status_code == 200:
    # 使用BeautifulSoup解析HTML内容
    soup = BeautifulSoup(response.text, 'html.parser')

    # 根据网页结构提取政策信息
    policy_sections = soup.find_all('div', class_='xwfb_listerji')
    for policy_section in policy_sections:
        policy_lists = policy_section.find_all('ul', class_='xwfb_listbox')
        for policy_list in policy_lists:
            policies = policy_list.find_all('li')
            for policy in policies:
                policy_title = policy.find('a').get_text(strip=True)  # 获取政策标题
                policy_link = policy.find('a')['href']  # 获取政策链接
                policy_date = policy.find('span').get_text(strip=True)  # 获取政策日期

                # 打印政策信息
                print("中华人民共和国财政部:")
                print(f'政策标题: {policy_title}')
                print(f'政策链接: {policy_link}')
                print(f'政策日期: {policy_date}')
                print('---')
else:
    print('请求失败，状态码：', response.status_code)