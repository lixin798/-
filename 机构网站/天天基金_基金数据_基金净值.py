import requests
from bs4 import BeautifulSoup

# 目标网页URL
url = 'https://www.1234567.com.cn/'

# 发送GET请求
response = requests.get(url)
response.encoding = 'utf-8'

# 检查请求是否成功
if response.status_code == 200:
    # 解析HTML内容
    soup = BeautifulSoup(response.text, 'html.parser')

    # 提取基金列表
    fund_table = soup.find('div', class_='001_TB tableContent')
    if fund_table:
        # 提取表格内容
        table = fund_table.find('table')
        rows = table.find_all('tr')

        # 跳过表头
        for row in rows[1:]:
            cells = row.find_all('td')
            if len(cells) == 13:
                seq = cells[0].text.strip()
                fund_code = cells[1].find('a').text.strip()
                fund_name = cells[2].find('a').text.strip()
                fund_bar_links = [a['href'] for a in cells[3].find_all('a') if 'href' in a.attrs]
                net_value_1 = cells[4].text.strip()
                net_value_2 = cells[5].text.strip()
                net_value_3 = cells[6].text.strip()
                net_value_4 = cells[7].text.strip()
                daily_increase = cells[8].text.strip()
                daily_increase_rate = cells[9].text.strip()
                purchase_status = cells[10].text.strip()
                fee = cells[11].find('a').text.strip()
                operation = cells[12].find('a').text.strip()

                # 提取日期信息
                date_cells = cells[4].find_all('span', class_='ui-table-gray')
                if date_cells:
                    date_1 = date_cells[0].text.strip()
                    date_2 = date_cells[1].text.strip()
                else:
                    date_1 = '2025-01-17'
                    date_2 = '2025-01-16'
                print("天天基金_基金数据_基金净值:")
                print(f'序号: {seq}')
                print(f'基金代码: {fund_code}')
                print(f'简称: {fund_name}')
                print(f'相关链接:基金吧 档案 {", ".join(fund_bar_links)}')
                print(f'{date_1} 单位净值: {net_value_1}')
                print(f'{date_1} 累计净值: {net_value_2}')
                print(f'{date_2} 单位净值: {net_value_3}')
                print(f'{date_2} 累计净值: {net_value_4}')
                print(f'日增长值: {daily_increase}')
                print(f'日增长率: {daily_increase_rate}')
                print(f'申购状态: {purchase_status}')
                print(f'手续费: {fee}')
                print('---')
    else:
        print('未找到基金列表')
else:
    print('请求失败，状态码:', response.status_code)