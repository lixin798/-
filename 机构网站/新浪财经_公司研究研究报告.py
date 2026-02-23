import requests
from bs4 import BeautifulSoup
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# 目标网页 URL
base_url = "https://stock.finance.sina.com.cn"
url = f"{base_url}/stock/go.php/vReport_List/kind/company/index.phtml"

# 发送 HTTP 请求
logging.info("发送 HTTP 请求...")
response = requests.get(url)

# 检查请求是否成功
if response.status_code != 200:
    logging.error(f"请求失败，状态码：{response.status_code}")
    exit()

# 解析 HTML 内容
logging.info("解析 HTML 内容...")
soup = BeautifulSoup(response.content, 'html.parser')

# 定位表格内容
table = soup.find('table', class_='tb_01')
if not table:
    logging.error("未找到表格内容")
    exit()

# 提取表格中的数据
rows = table.find_all('tr')[1:]  # 跳过表头
for row in rows:
    cells = row.find_all('td')
    if len(cells) < 6:
        continue  # 跳过空行
    try:
        seq = cells[0].text.strip()
        title = cells[1].find('a').text.strip()
        report_type = cells[2].text.strip()
        publish_date = cells[3].text.strip()
        org = cells[4].find('span').text.strip() if cells[4].find('span') else cells[4].text.strip()
        analyst = cells[5].find('span').text.strip() if cells[5].find('span') else cells[5].text.strip()
        link = cells[1].find('a')['href'] if cells[1].find('a') else None

        # 将相对路径转换为绝对路径
        if link and not link.startswith('http'):
            link = base_url + link

        # 分别输出内容
        print("新浪财经_公司研究研究报告:")
        print(f"序号: {seq}")
        print(f"标题: {title}")
        print(f"报告类型: {report_type}")
        print(f"发布日期: {publish_date}")
        print(f"机构: {org}")
        print(f"研究员: {analyst}")
        print(f"链接: {link}")
        print("-" * 50)  # 分隔线，便于区分不同记录
    except Exception as e:
        logging.error(f"解析数据时发生错误：{e}")

logging.info("数据提取完成！")