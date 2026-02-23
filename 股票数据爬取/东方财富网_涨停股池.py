import pymysql
from pymysql.cursors import DictCursor
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from bs4 import BeautifulSoup
import time

# 数据库配置
DB_CONFIG = {
    "host": "localhost",  # 数据库主机地址
    "user": "root",    # 数据库用户名
    "password": "123456",  # 数据库密码
    "database": "policydb",  # 数据库名称
    "charset": "utf8mb4",  # 字符集
    "cursorclass": DictCursor  # 返回字典格式的结果
}

# 设置 Edge 浏览器驱动的路径
edge_driver_path = r'C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe'  # 请替换为你自己的 Edge 驱动路径

# 创建 Edge 浏览器服务对象
service = Service(edge_driver_path)

# 创建 Edge 浏览器选项对象
options = webdriver.EdgeOptions()
options.add_argument("--headless")  # 无头模式，不显示浏览器界面（可选）
# 创建 Edge 浏览器驱动对象
driver = webdriver.Edge(service=service, options=options)

# 要爬取的网页 URL
url = 'https://quote.eastmoney.com/ztb/detail#type=ztgc'

# 打开网页
driver.get(url)

# 等待页面加载完成，可以根据实际情况调整等待时间
time.sleep(5)

# 获取网页源代码
page_source = driver.page_source

# 使用 BeautifulSoup 解析网页源代码
soup = BeautifulSoup(page_source, 'html.parser')

# 找到包含股票信息的表格
table = soup.find('table', id='zrzttable')
if table is None:
    print("未找到指定表格，请检查网页结构是否发生变化。")
    driver.quit()
    exit(1)

# 提取表头信息
headers = []
header_row = table.find('thead', class_='originhead').find('tr')
for th in header_row.find_all('th'):
    link = th.find('a')
    if link:
        text = link.text.strip().replace('\n', ' ')
        headers.append(text)
    else:
        text = th.text.strip().replace('\n', ' ')
        headers.append(text)

# 提取表格数据
data = []
rows = table.find('tbody').find_all('tr')
for row in rows:
    row_data = []
    for td in row.find_all('td'):
        link = td.find('a')
        if link:
            row_data.append((link.text.strip(), link.get('href')))
        else:
            row_data.append(td.text.strip())
    data.append(row_data)

# 关闭浏览器
driver.quit()

# 连接数据库
connection = pymysql.connect(**DB_CONFIG)
cursor = connection.cursor()

# 创建表的 SQL 语句（与数据库表结构一致）
create_table_sql = """
CREATE TABLE IF NOT EXISTS `limit_up_stock_pool` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `serialNumber` VARCHAR(255) DEFAULT NULL,
    `stockCode` VARCHAR(255) DEFAULT NULL,
    `stockName` VARCHAR(255) DEFAULT NULL,
    `priceChangeRate` VARCHAR(255) DEFAULT NULL,
    `latestPrice` VARCHAR(255) DEFAULT NULL,
    `tradeVolume` VARCHAR(255) DEFAULT NULL,
    `circulatingMarket` VARCHAR(255) DEFAULT NULL,
    `totalMarketValue` VARCHAR(255) DEFAULT NULL,
    `turnoverRate` VARCHAR(255) DEFAULT NULL,
    `sealBoardFunds` VARCHAR(255) DEFAULT NULL,
    `firstSealTime` VARCHAR(255) DEFAULT NULL,
    `lastSealTime` VARCHAR(255) DEFAULT NULL,
    `breakBoardCount` VARCHAR(255) DEFAULT NULL,
    `limitUpStatistics` VARCHAR(255) DEFAULT NULL,
    `consecutiveBoardCount` VARCHAR(255) DEFAULT NULL,
    `industrySector` VARCHAR(255) DEFAULT NULL,
    `zixuan` VARCHAR(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
"""

# 执行创建表的 SQL 语句
cursor.execute(create_table_sql)
connection.commit()

# 检查表中是否有数据
check_data_sql = "SELECT COUNT(*) AS count FROM `limit_up_stock_pool`;"
cursor.execute(check_data_sql)
result = cursor.fetchone()
if result['count'] > 0:
    # 如果有数据，则删除表中的所有数据
    delete_data_sql = "DELETE FROM `limit_up_stock_pool`;"
    cursor.execute(delete_data_sql)
    connection.commit()

# 插入数据的 SQL 语句（与数据库表结构一致）
insert_sql = """
INSERT INTO `limit_up_stock_pool` (
    `serialNumber`, `stockCode`, `stockName`, `priceChangeRate`, `latestPrice`, 
    `tradeVolume`, `circulatingMarket`, `totalMarketValue`, `turnoverRate`, 
    `sealBoardFunds`, `firstSealTime`, `lastSealTime`, `breakBoardCount`, 
    `limitUpStatistics`, `consecutiveBoardCount`, `industrySector`, `zixuan`
) VALUES (
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
);
"""

# 插入数据
for row in data:
    row_values = []
    for item in row:
        if isinstance(item, tuple):
            row_values.append(item[0])  # 只插入文本内容
        else:
            row_values.append(item)
    cursor.execute(insert_sql, row_values)

# 提交事务
connection.commit()

# 关闭数据库连接
cursor.close()
connection.close()

print("数据已成功插入到数据库中。")