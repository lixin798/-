import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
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

# 设置Edge浏览器的驱动路径
edge_driver_path = r'C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe'

# 配置Edge浏览器选项
edge_options = Options()
edge_options.add_argument('--headless')  # 无头模式，不显示浏览器界面
edge_options.add_argument('--disable-gpu')  # 禁用GPU加速

# 初始化Edge浏览器驱动
service = Service(edge_driver_path)
driver = webdriver.Edge(service=service, options=edge_options)

# 打开目标网页
url = "https://data.eastmoney.com/zjlx/detail.html"
driver.get(url)

# 等待页面加载（根据需要调整等待时间）
time.sleep(5)

# 数据预处理：将包含单位的字符串转换为纯数字
def preprocess_data(df):
    def convert_to_numeric(value):
        if '亿' in value:
            return float(value.replace('亿', '')) * 1e8
        elif '万' in value:
            return float(value.replace('万', '')) * 1e4
        else:
            return float(value)

    columns_to_convert = [
        'today_net_inflow', 'today_super_large_net_inflow', 'today_large_net_inflow',
        'today_medium_net_inflow', 'today_small_net_inflow'
    ]
    for col in columns_to_convert:
        df[col] = df[col].apply(convert_to_numeric)
    return df

# 创建数据库表
def create_table():
    sql = """
    CREATE TABLE IF NOT EXISTS gegu (
        id INT PRIMARY KEY,
        code VARCHAR(10),
        name VARCHAR(50),
        related VARCHAR(255),
        latest_price FLOAT,
        today_change FLOAT,
        today_net_inflow DECIMAL(20, 2),
        today_net_inflow_amount FLOAT,
        today_super_large_net_inflow DECIMAL(20, 2),
        today_super_large_net_inflow_ratio FLOAT,
        today_large_net_inflow DECIMAL(20, 2),
        today_large_net_inflow_ratio FLOAT,
        today_medium_net_inflow DECIMAL(20, 2),
        today_medium_net_inflow_ratio FLOAT,
        today_small_net_inflow DECIMAL(20, 2),
        today_small_net_inflow_ratio FLOAT,
        detail_link TEXT,
        data_link TEXT,
        stock_lorum_link TEXT
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """
    with pymysql.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql)
            conn.commit()

# 插入数据到数据库
def insert_data(df):
    columns = [
        'id', 'code', 'name', 'related', 'latest_price', 'today_change',
        'today_net_inflow', 'today_net_inflow_amount',
        'today_super_large_net_inflow', 'today_super_large_net_inflow_ratio',
        'today_large_net_inflow', 'today_large_net_inflow_ratio',
        'today_medium_net_inflow', 'today_medium_net_inflow_ratio',
        'today_small_net_inflow', 'today_small_net_inflow_ratio',
        'detail_link', 'data_link', 'stock_lorum_link'
    ]
    sql = f"""
    INSERT INTO gegu ({', '.join(columns)})
    VALUES ({', '.join(['%s'] * len(columns))})
    ON DUPLICATE KEY UPDATE
        {', '.join([f"{col}=VALUES({col})" for col in columns])}
    """
    with pymysql.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cursor:
            for _, row in df.iterrows():
                try:
                    cursor.execute(sql, tuple(row))
                except pymysql.DataError as e:
                    print(f"数据错误：{e}, 数据：{row}")
            conn.commit()

# 主程序
try:
    # 定位表格元素并提取数据
    table = driver.find_element(By.CSS_SELECTOR, 'div.dataview-body table')
    rows = table.find_elements(By.TAG_NAME, 'tr')  # 获取表格的所有行

    # 提取主标题
    main_headers = [th.text.strip() for th in rows[0].find_elements(By.TAG_NAME, 'th')]
    sub_headers = [th.text.strip() for th in rows[1].find_elements(By.TAG_NAME, 'th')]

    # 合并主标题和子标题
    combined_headers = []
    for main in main_headers:
        if main in ["今日主力净流入", "今日超大单净流入", "今日大单净流入", "今日中单净流入", "今日小单净流入"]:
            combined_headers.append(f"{main}\n净额")
            combined_headers.append(f"{main}\n净占比")
        else:
            combined_headers.append(main)

    # 提取数据行
    data = []
    for row in rows[2:]:
        cells = row.find_elements(By.TAG_NAME, 'td')
        row_data = [cell.text.strip() for cell in cells]

        # 提取链接
        links = row.find_elements(By.TAG_NAME, 'a')
        link_data = [''] * 3  # 初始化链接数据为3个空字符串
        for link in links:
            href = link.get_attribute('href')
            if "详情" in link.text:
                link_data[0] = href
            elif "数据" in link.text:
                link_data[1] = href
            elif "股吧" in link.text:
                link_data[2] = href

        # 合并数据
        row_data.extend(link_data)
        data.append(row_data)

    # 将数据转换为DataFrame
    df = pd.DataFrame(data, columns=combined_headers + ["详情链接", "数据链接", "股吧链接"])


    # 直接替换列名
    df.columns = [
        'id', 'code', 'name', 'related', 'latest_price', 'today_change',
        'today_net_inflow', 'today_net_inflow_amount',
        'today_super_large_net_inflow', 'today_super_large_net_inflow_ratio',
        'today_large_net_inflow', 'today_large_net_inflow_ratio',
        'today_medium_net_inflow', 'today_medium_net_inflow_ratio',
        'today_small_net_inflow', 'today_small_net_inflow_ratio',
        'detail_link', 'data_link', 'stock_lorum_link'
    ]


    # 数据预处理：将百分比转换为浮点数
    df['today_change'] = df['today_change'].str.rstrip('%').astype('float') / 100
    df['today_net_inflow_amount'] = df['today_net_inflow_amount'].str.rstrip('%').astype('float') / 100
    df['today_super_large_net_inflow_ratio'] = df['today_super_large_net_inflow_ratio'].str.rstrip('%').astype('float') / 100
    df['today_large_net_inflow_ratio'] = df['today_large_net_inflow_ratio'].str.rstrip('%').astype('float') / 100
    df['today_medium_net_inflow_ratio'] = df['today_medium_net_inflow_ratio'].str.rstrip('%').astype('float') / 100
    df['today_small_net_inflow_ratio'] = df['today_small_net_inflow_ratio'].str.rstrip('%').astype('float') / 100

    # 数据预处理：将包含单位的字符串转换为纯数字
    df = preprocess_data(df)

    # 创建表
    create_table()

    # 插入数据
    insert_data(df)

    print("数据已成功存入数据库。")

except Exception as e:
    print(f"发生错误：{e}")

finally:
    # 关闭浏览器
    driver.quit()