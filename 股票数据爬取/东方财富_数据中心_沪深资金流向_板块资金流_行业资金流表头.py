import pandas as pd
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options  # 导入Options
import pymysql
from pymysql.cursors import DictCursor

# 数据库配置
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "123456",
    "database": "Policydb",
    "charset": "utf8mb4",
    "cursorclass": DictCursor
}

# 设置 Edge 浏览器驱动路径
edge_driver_path = r'C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe'
service = Service(edge_driver_path)

# 创建 Edge 浏览器选项对象
options = Options()
options.add_argument("--headless")  # 添加无头模式参数

# 创建 Edge 浏览器实例
driver = webdriver.Edge(service=service, options=options)

# 打开网页
url = "https://data.eastmoney.com/bkzj/hy.html"
driver.get(url)

# 等待页面加载完成
driver.implicitly_wait(10)

# 定位表格元素
table = driver.find_element(By.CSS_SELECTOR, 'div.dataview-body table')

# 自定义列名
headers = [
    "serialNumber", "name", "related", "todayChange", "todayNetInflow", "todayNetInflowRatio",
    "todaySuperLargeNetInflow", "todaySuperLargeNetInflowRatio", "todayLargeNetInflow",
    "todayLargeNetInflowRatio", "todayMediumNetInflow", "todayMediumNetInflowRatio",
    "todaySmallNetInflow", "todaySmallNetInflowRatio", "todayMaxInflowStock",
    "detailLink", "stockForumLink"
]

# 获取表格数据
data = []
tbody = table.find_element(By.TAG_NAME, 'tbody')
rows = tbody.find_elements(By.TAG_NAME, 'tr')
for row in rows:
    cells = row.find_elements(By.TAG_NAME, 'td')
    row_data = [cell.text for cell in cells]

    # 提取大单详情和股吧链接
    links = row.find_elements(By.TAG_NAME, 'a')
    for link in links:
        href = link.get_attribute('href')
        if "大单详情" in link.text:
            row_data.append(href)
        elif "股吧" in link.text:
            row_data.append(href)

    # 如果没有链接，添加空字符串
    if len(row_data) < len(headers):
        row_data.extend([''] * (len(headers) - len(row_data)))

    data.append(row_data)

# 关闭浏览器
driver.quit()

# 将数据转换为 DataFrame
df = pd.DataFrame(data, columns=headers)

# 数据预处理
for col in df.columns:
    if "Change" in col or "Ratio" in col:
        df[col] = df[col].str.replace('%', '').astype(float) / 100
    if "Inflow" in col:
        def convert_amount(amount_str):
            if isinstance(amount_str, str):
                if '亿' in amount_str:
                    try:
                        return float(amount_str.replace('亿', '')) * 100000000
                    except ValueError:
                        return amount_str
                elif '万' in amount_str:
                    try:
                        return float(amount_str.replace('万', '')) * 10000
                    except ValueError:
                        return amount_str
            try:
                return float(amount_str)
            except ValueError:
                return amount_str

        df[col] = df[col].apply(convert_amount)

# 生成创建表的 SQL 语句
create_table_sql = f"""
CREATE TABLE IF NOT EXISTS `industry_sector` (
    id int(11) NOT NULL AUTO_INCREMENT PRIMARY KEY,
    serialNumber int(11),
    name varchar(255),
    related varchar(255),
    todayChange decimal(10, 4),
    todayNetInflow decimal(20, 2),
    todayNetInflowRatio decimal(10, 4),
    todaySuperLargeNetInflow decimal(20, 2),
    todaySuperLargeNetInflowRatio decimal(10, 4),
    todayLargeNetInflow decimal(20, 2),
    todayLargeNetInflowRatio decimal(10, 4),
    todayMediumNetInflow decimal(20, 2),
    todayMediumNetInflowRatio decimal(10, 4),
    todaySmallNetInflow decimal(20, 2),
    todaySmallNetInflowRatio decimal(10, 4),
    todayMaxInflowStock varchar(255),
    detailLink varchar(255),
    stockForumLink varchar(255)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
"""

try:
    # 连接到数据库
    connection = pymysql.connect(**DB_CONFIG)
    with connection.cursor() as cursor:
        # 创建表（如果不存在）
        cursor.execute(create_table_sql)
        connection.commit()

        # 检查表中是否有数据，如果有则删除所有旧数据
        check_data_sql = "SELECT COUNT(*) AS count FROM `industry_sector`;"
        cursor.execute(check_data_sql)
        result = cursor.fetchone()
        if result['count'] > 0:
            delete_data_sql = "DELETE FROM `industry_sector`;"
            cursor.execute(delete_data_sql)
            connection.commit()
            print("旧数据已删除，准备插入新数据。")

        # 插入数据
        placeholders = ', '.join(['%s'] * len(headers))
        insert_sql = f"""
        INSERT INTO `industry_sector` ({', '.join([f"`{col}`" for col in headers])})
        VALUES ({placeholders})
        ON DUPLICATE KEY UPDATE
        {', '.join([f"`{col}`=VALUES(`{col}`)" for col in headers])}
        """

        for row in df.values.tolist():
            cursor.execute(insert_sql, row)

        # 提交事务
        connection.commit()
        print("数据更新完成！")

except pymysql.Error as e:
    print(f"操作数据库时发生错误: {e}")

finally:
    if connection:
        connection.close()