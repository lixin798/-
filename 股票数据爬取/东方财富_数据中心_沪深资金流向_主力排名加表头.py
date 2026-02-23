import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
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

# 数据库连接函数
def connect_db():
    return pymysql.connect(**DB_CONFIG)

# 创建数据库表
def create_table():
    db = connect_db()
    cursor = db.cursor()
    sql = """
    CREATE TABLE IF NOT EXISTS main_ranking (
        id INT PRIMARY KEY,
        stockCode VARCHAR(10),
        stockName VARCHAR(50),
        relatedNews TEXT,
        latestPrice DECIMAL(10, 2),
        todayMainForceRatio DECIMAL(5, 2),
        todayRank INT,
        todayPriceChange DECIMAL(5, 2),
        fiveDayMainForceRatio DECIMAL(5, 2),
        fiveDayRank INT,
        fiveDayPriceChange DECIMAL(5, 2),
        tenDayMainForceRatio DECIMAL(5, 2),
        tenDayRank INT,
        tenDayPriceChange DECIMAL(5, 2),
        sector VARCHAR(50),
        detail_link TEXT,
        data_link TEXT,
        stockForumLink TEXT,
        researchReportLink TEXT
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """
    cursor.execute(sql)
    db.commit()
    cursor.close()
    db.close()

# 插入数据到数据库
def insert_data(data):
    db = connect_db()
    cursor = db.cursor()
    columns = [
        'id', 'stockCode', 'stockName', 'relatedNews', 'latestPrice', 'todayMainForceRatio', 'todayRank', 'todayPriceChange',
        'fiveDayMainForceRatio', 'fiveDayRank', 'fiveDayPriceChange', 'tenDayMainForceRatio', 'tenDayRank', 'tenDayPriceChange',
        'sector', 'detail_link', 'data_link', 'stockForumLink', 'researchReportLink'
    ]
    sql = f"""
    INSERT INTO main_ranking ({', '.join(columns)})
    VALUES ({', '.join(['%s'] * len(columns))})
    ON DUPLICATE KEY UPDATE
        {', '.join([f"{col}=VALUES({col})" for col in columns])}
    """
    cursor.executemany(sql, data)
    db.commit()
    cursor.close()
    db.close()

# 处理百分比数据
def process_percentage(value):
    if isinstance(value, str) and "%" in value:
        return float(value.strip("%")) / 100
    return value

# 爬取数据并存入数据库
def crawl_and_store():
    # 设置Edge浏览器的驱动路径
    edge_driver_path = r'C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe'

    # 配置Edge浏览器选项
    edge_options = Options()
    edge_options.add_argument("--headless")  # 无头模式，不显示浏览器界面

    # 初始化Edge浏览器驱动
    service = Service(edge_driver_path)
    driver = webdriver.Edge(service=service, options=edge_options)

    # 打开目标网页
    url = "https://data.eastmoney.com/zjlx/list.html"
    driver.get(url)

    # 等待页面加载完成
    time.sleep(5)  # 等待5秒，确保页面加载完成

    # 定位表格内容
    try:
        # 找到表格的tbody部分
        table_body = driver.find_element(By.XPATH, "//div[@class='dataview-body']//tbody")
        rows = table_body.find_elements(By.TAG_NAME, "tr")  # 获取所有行

        # 初始化数据列表
        data = []

        # 遍历每一行，提取数据
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")  # 获取单元格
            row_data = [process_percentage(cell.text) for cell in cells]  # 提取单元格文本并处理百分比

            # 提取链接
            links = row.find_elements(By.TAG_NAME, "a")
            for link in links:
                href = link.get_attribute('href')
                if "详情" in link.text:
                    row_data.append(href)
                elif "数据" in link.text:
                    row_data.append(href)
                elif "股吧" in link.text:
                    row_data.append(href)
                elif "研报" in link.text:
                    row_data.append(href)

            # 如果没有链接，添加空字符串
            if len(row_data) < 19:  # 15个基础字段 + 4个链接字段
                row_data.extend([''] * (19 - len(row_data)))

            data.append(row_data)

        # 关闭浏览器
        driver.quit()

        # 插入数据到数据库
        insert_data(data)
        print("数据已成功存入数据库。")

    except Exception as e:
        print(f"发生错误：{e}")
        driver.quit()

# 主程序
if __name__ == "__main__":
    create_table()  # 创建数据库表
    crawl_and_store()  # 爬取数据并存入数据库