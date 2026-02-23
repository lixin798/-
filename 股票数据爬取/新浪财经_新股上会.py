import pymysql
from pymysql.cursors import DictCursor
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from bs4 import BeautifulSoup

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
url = 'https://money.finance.sina.com.cn/corp/go.php/vRPD_NewStockMeeting/dpc/1.phtml?page=1&cngem=&orderBy=meetingdate&orderType=desc'

# 打开网页
driver.get(url)

# 获取网页源代码
page_source = driver.page_source

# 使用 BeautifulSoup 解析网页源代码
soup = BeautifulSoup(page_source, 'html.parser')

# 找到包含新股上会信息的表格
table = soup.find('table', id='NewStockTable')

# 提取表头信息
headers = []
header_row = table.find_all('tr')[1]  # 第二个 tr 是表头
for th in header_row.find_all('th') or header_row.find_all('td'):
    link = th.find('a')
    if link:
        headers.append(link.text.strip())
    else:
        headers.append(th.text.strip())

# 提取表格数据
data = []
rows = table.find_all('tr')[2:]  # 跳过前面的标题行和表头行
for row in rows:
    row_data = []
    for idx, td in enumerate(row.find_all('td')):
        link = td.find('a')
        if link:
            if headers[idx] == "公司名称":  # 如果是公司名称列，只提取文本
                row_data.append(link.text.strip())
            else:
                row_data.append(link.get('href'))  # 提取链接地址
        else:
            row_data.append(td.text.strip())
    data.append(row_data)

# 关闭浏览器
driver.quit()

# 连接数据库
connection = pymysql.connect(**DB_CONFIG)
cursor = connection.cursor()

# 创建表的 SQL 语句（表名改为 newstock_meeting）
create_table_sql = """
CREATE TABLE IF NOT EXISTS `newstock_meeting` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `serialNumber` VARCHAR(255) DEFAULT NULL,
    `name` VARCHAR(255) DEFAULT NULL,
    `applicationDate` VARCHAR(255) DEFAULT NULL,
    `status` VARCHAR(255) DEFAULT NULL,
    `reviewDate` VARCHAR(255) DEFAULT NULL,
    `applicationdates` VARCHAR(255) DEFAULT NULL,
    `listingDate` VARCHAR(255) DEFAULT NULL,
    `issueQuantity` VARCHAR(255) DEFAULT NULL,
    `sponsor` VARCHAR(255) DEFAULT NULL,
    `accountant` VARCHAR(255) DEFAULT NULL,
    `lawyer` VARCHAR(255) DEFAULT NULL,
    `prospectus` VARCHAR(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
"""

# 执行创建表的 SQL 语句
cursor.execute(create_table_sql)
connection.commit()

# 检查表中是否有数据，如果有则删除所有数据
check_data_sql = "SELECT COUNT(*) AS count FROM `newstock_meeting`;"
cursor.execute(check_data_sql)
result = cursor.fetchone()
if result['count'] > 0:
    delete_data_sql = "DELETE FROM `newstock_meeting`;"
    cursor.execute(delete_data_sql)
    connection.commit()

# 插入数据的 SQL 语句（表名改为 newstock_meeting）
insert_sql = """
INSERT INTO `newstock_meeting` (
    `serialNumber`, `name`, `applicationDate`, `status`, `reviewDate`, 
    `applicationdates`, `listingDate`, `issueQuantity`, `sponsor`, 
    `accountant`, `lawyer`, `prospectus`
) VALUES (
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
);
"""

# 插入数据
for row in data:
    cursor.execute(insert_sql, row)

# 提交事务
connection.commit()

# 关闭数据库连接
cursor.close()
connection.close()

print("数据已成功插入到数据库中，包含查看链接。")