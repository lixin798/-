import time
import pymysql
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
from datetime import datetime


# 数据库配置
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "123456",
    "database": "Policydb",
    "charset": "utf8mb4"
}

# 设置 Edge 浏览器驱动路径
edge_driver_path = r'C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe'


def fetch_stock_data():
    """
    从网页抓取股票数据
    :return: 包含股票数据的列表
    """
    # 创建 Edge 浏览器服务对象
    service = Service(edge_driver_path)
    # 创建 Edge 浏览器选项对象
    options = Options()
    options.add_argument("--headless")
    # 创建 Edge 浏览器驱动对象
    driver = webdriver.Edge(service=service, options=options)

    url = 'https://vip.stock.finance.sina.com.cn/corp/view/vRPD_NewStockIssue.php?page=1&cngem=0&orderBy=NetDate&orderType=desc'
    driver.get(url)
    time.sleep(5)

    page_source = driver.page_source
    driver.quit()

    soup = BeautifulSoup(page_source, 'html.parser')
    table = soup.find('table', id='NewStockTable')
    if table is None:
        print("未找到指定表格，请检查网页结构是否发生变化。")
        return []

    headers = []
    header_row = table.find_all('tr')[2]
    for th in header_row.find_all(['th', 'td']):
        text = th.text.strip().replace('\n', ' ')
        headers.append(text)

    data = []
    rows = table.find_all('tr')[3:]
    for row in rows:
        row_data = []
        for idx, td in enumerate(row.find_all('td')):
            link = td.find('a')
            if link:
                if headers[idx] in ['中签号', '预测', '公告']:
                    row_data.append(link.get('href'))
                else:
                    row_data.append(link.text.strip())
            else:
                row_data.append(td.text.strip())
        data.append(row_data)

    return data


def create_table():
    """
    创建 newStock_Calendar 表
    """
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS newStock_Calendar (
            code VARCHAR(20) PRIMARY KEY,
            stockCode VARCHAR(20),
            stockName VARCHAR(100),
            priceChangeRate DATE,
            latestPrice DATE,
            tradeVolume FLOAT,
            circulatingMarket FLOAT,
            totalMarketValue FLOAT,
            turnoverRate FLOAT,
            sealBoardFunds FLOAT,
            firstSealTime TEXT,
            lastSealTime FLOAT,
            breakBoardCount TEXT,
            limitUpStatistics TEXT,
            consecutiveBoardCount TEXT
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """
        cursor.execute(create_table_sql)
        conn.commit()
        print("表创建成功")
    except pymysql.Error as err:
        print(f"创建表失败: {err}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()


def insert_data(data):
    """
    将抓取到的数据插入到 newStock_Calendar 表中
    :param data: 包含股票数据的列表
    """
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM newStock_Calendar")
        has_data = cursor.fetchone()[0] > 0

        if has_data:
            cursor.execute("DELETE FROM newStock_Calendar")
            print("删除旧数据成功")

        for row in data:
            # 处理日期字段
            price_change_rate = row[3] if row[3] else None
            latest_price = row[4] if row[4] else None

            if price_change_rate:
                price_change_rate = datetime.strptime(price_change_rate, '%Y-%m-%d').date()
            if latest_price:
                latest_price = datetime.strptime(latest_price, '%Y-%m-%d').date()

            # 处理数值字段
            trade_volume = float(row[5].replace('*', '')) if row[5] else None
            circulating_market = float(row[6].replace('*', '')) if row[6] else None
            total_market_value = float(row[7].replace('*', '')) if row[7] else None
            turnover_rate = float(row[8].replace('*', '')) if row[8] else None
            seal_board_funds = float(row[9].replace('*', '')) if row[9] else None

            # 处理 lastSealTime
            last_seal_time_str = row[11].replace('*', '')
            try:
                last_seal_time = float(last_seal_time_str)
            except ValueError:
                last_seal_time = None

            # 处理链接字段
            break_board_count = row[12]
            limit_up_statistics = row[13]
            consecutive_board_count = row[14]

            insert_data_tuple = (
                row[0],
                row[1],
                row[2],
                price_change_rate,
                latest_price,
                trade_volume,
                circulating_market,
                total_market_value,
                turnover_rate,
                seal_board_funds,
                row[10],
                last_seal_time,
                break_board_count,
                limit_up_statistics,
                consecutive_board_count
            )

            insert_sql = """
            INSERT INTO newStock_Calendar (
                code, stockCode, stockName, priceChangeRate, latestPrice, tradeVolume,
                circulatingMarket, totalMarketValue, turnoverRate, sealBoardFunds,
                firstSealTime, lastSealTime, breakBoardCount, limitUpStatistics, consecutiveBoardCount
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(insert_sql, insert_data_tuple)
        conn.commit()
        print("数据插入成功")
    except pymysql.Error as err:
        print(f"插入数据失败: {err}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()


if __name__ == "__main__":
    stock_data = fetch_stock_data()
    if stock_data:
        create_table()
        insert_data(stock_data)
