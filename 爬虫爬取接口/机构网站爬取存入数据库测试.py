import pymysql
from pymysql.cursors import DictCursor
import requests
from datetime import datetime
from selenium.webdriver.edge.options import Options
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import threading
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import logging
import time
from webdriver_manager.microsoft import EdgeChromiumDriverManager

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# 数据库配置
DB_CONFIG = {
    "host": "localhost",  # 数据库主机地址
    "user": "root",    # 数据库用户名
    "password": "123456",  # 数据库密码
    "database": "Policydb",  # 数据库名称
    "charset": "utf8mb4",  # 字符集
    "cursorclass": DictCursor  # 返回字典格式的结果
}

# 创建数据库和表
def create_database_and_tables():
    try:
        # 创建数据库连接
        connection = pymysql.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            charset=DB_CONFIG["charset"],
            cursorclass=DB_CONFIG["cursorclass"]
        )
        cursor = connection.cursor()

        # 创建数据库
        cursor.execute("CREATE DATABASE IF NOT EXISTS Policydb")
        cursor.execute("USE Policydb")

        # 创建表：fund_ranking
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS fund_ranking (
                id INT AUTO_INCREMENT PRIMARY KEY,
                fund_name VARCHAR(255),
                fund_code VARCHAR(50),
                fund_code_link VARCHAR(255),
                net_value_1 VARCHAR(50),
                net_value_2 VARCHAR(50),
                net_value_3 VARCHAR(50),
                net_value_4 VARCHAR(50),
                daily_increase VARCHAR(50),
                daily_increase_rate VARCHAR(50),
                purchase_status VARCHAR(50),
                fee VARCHAR(50),
                operation VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)

        # 创建表：news
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS news (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(255),
                link VARCHAR(255),
                time VARCHAR(50),
                category VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)

        # 创建表：stock_data
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_data (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255),
                link VARCHAR(255),
                latest_price VARCHAR(50),
                change_amount VARCHAR(50),
                change_rate VARCHAR(50),
                open_price VARCHAR(50),
                highest_price VARCHAR(50),
                lowest_price VARCHAR(50),
                previous_close VARCHAR(50),
                amplitude VARCHAR(50),
                latest_time VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)

        # 创建stock_finance
        cursor.execute("""
                CREATE TABLE stock_finance (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    stock_name VARCHAR(255) NOT NULL,
                    stock_code VARCHAR(20) NOT NULL,
                    stock_link VARCHAR(255) NOT NULL,
                    current_price DECIMAL(10, 2) NOT NULL,
                    change_rate DECIMAL(10, 2) NOT NULL,
                    consecutive_limit_ups INT NOT NULL,
                    reason TEXT,
                    latest_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        print("数据库和表创建成功！")
    except Exception as e:
        print(f"数据库操作失败：{e}")
    finally:
        if connection:
            cursor.close()
            connection.close()

# 手动指定 Edge WebDriver 路径
EDGE_DRIVER_PATH = r"C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe"

# 数据库插入函数
def insert_fund_ranking(data):
    connection = pymysql.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
        charset=DB_CONFIG["charset"],
        cursorclass=DB_CONFIG["cursorclass"]
    )
    cursor = connection.cursor()

    try:
        # 检查是否已经存在相同的记录
        check_sql = """
        SELECT COUNT(*) FROM fund_ranking
        WHERE fund_code = %s
        """
        cursor.execute(check_sql, (data["fund_code"],))
        result = cursor.fetchone()

        if result["COUNT(*)"] > 0:
            # 如果记录已存在，删除旧记录
            delete_sql = """
            DELETE FROM fund_ranking
            WHERE fund_code = %s
            """
            cursor.execute(delete_sql, (data["fund_code"],))
            connection.commit()
            logging.info(f"删除旧记录：基金代码 {data['fund_code']}")

        # 插入新数据
        sql = """
        INSERT INTO fund_ranking (
            fund_name, fund_code, fund_code_link, net_value_1, net_value_2, net_value_3, net_value_4,
            daily_increase, daily_increase_rate, purchase_status, fee, operation
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (
            data["fund_name"], data["fund_code"], data["fund_code_link"],
            data["net_value_1"], data["net_value_2"], data["net_value_3"], data["net_value_4"],
            data["daily_increase"], data["daily_increase_rate"], data["purchase_status"], data["fee"], data["operation"]
        ))
        connection.commit()
        logging.info(f"插入新记录：基金代码 {data['fund_code']}")
    except pymysql.MySQLError as e:
        connection.rollback()
        logging.error(f"插入数据失败：{e}")
    finally:
        cursor.close()
        connection.close()


def insert_news(data):
    connection = pymysql.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
        charset=DB_CONFIG["charset"],
        cursorclass=DB_CONFIG["cursorclass"]
    )
    cursor = connection.cursor()

    try:
        # 检查是否已经存在相同的记录
        check_sql = """
        SELECT COUNT(*) FROM news
        WHERE title = %s AND link = %s
        """
        cursor.execute(check_sql, (data["title"], data["link"]))
        result = cursor.fetchone()

        if result["COUNT(*)"] > 0:
            # 如果记录已存在，删除旧记录
            delete_sql = """
            DELETE FROM news
            WHERE title = %s AND link = %s
            """
            cursor.execute(delete_sql, (data["title"], data["link"]))
            connection.commit()
            logging.info(f"删除旧记录：{data['title']} - {data['link']}")

        # 插入新数据
        sql = """
        INSERT INTO news (title, link, time, category) VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (data["title"], data["link"], data["time"], data["category"]))
        connection.commit()
        logging.info(f"插入新记录：{data['title']} - {data['link']}")
    except pymysql.MySQLError as e:
        connection.rollback()
        logging.error(f"插入数据失败：{e}")
    finally:
        cursor.close()
        connection.close()


def insert_stock_data(data):
    connection = pymysql.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
        charset=DB_CONFIG["charset"],
        cursorclass=DB_CONFIG["cursorclass"]
    )
    cursor = connection.cursor()

    try:
        # 检查是否已经存在相同的记录
        check_sql = """
        SELECT COUNT(*) FROM stock_data
        WHERE name = %s AND link = %s
        """
        cursor.execute(check_sql, (data["name"], data["link"]))
        result = cursor.fetchone()

        if result["COUNT(*)"] > 0:
            # 如果记录已存在，删除旧记录
            delete_sql = """
            DELETE FROM stock_data
            WHERE name = %s AND link = %s
            """
            cursor.execute(delete_sql, (data["name"], data["link"]))
            connection.commit()
            logging.info(f"删除旧记录：股票名称 {data['name']} - {data['link']}")

        # 插入新数据
        sql = """
        INSERT INTO stock_data (
            name, link, latest_price, change_amount, change_rate, open_price, highest_price, lowest_price,
            previous_close, amplitude, latest_time
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (
            data["name"], data["link"], data["latest_price"], data["change_amount"], data["change_rate"],
            data["open_price"], data["highest_price"], data["lowest_price"], data["previous_close"],
            data["amplitude"], data["latest_time"]
        ))
        connection.commit()
        logging.info(f"插入新记录：股票名称 {data['name']} - {data['link']}")
    except pymysql.MySQLError as e:
        connection.rollback()
        logging.error(f"插入数据失败：{e}")
    finally:
        cursor.close()
        connection.close()


def insert_stock_finance(data):
    connection = pymysql.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
        charset=DB_CONFIG["charset"],
        cursorclass=DB_CONFIG["cursorclass"]
    )
    cursor = connection.cursor()

    try:
        # 检查 stock_name 和 stock_code 是否为空
        if not data.get("stock_name") or not data.get("stock_code"):
            logging.warning(f"跳过无效数据：stock_name={data.get('stock_name')}, stock_code={data.get('stock_code')}")
            return

        # 检查是否已经存在相同的记录
        check_sql = """
        SELECT COUNT(*) FROM stock_finance
        WHERE stock_name = %s AND stock_link = %s
        """
        cursor.execute(check_sql, (data["stock_name"], data["stock_link"]))
        result = cursor.fetchone()

        if result["COUNT(*)"] > 0:
            # 如果记录已存在，删除旧记录
            delete_sql = """
            DELETE FROM stock_finance
            WHERE stock_name = %s AND stock_link = %s
            """
            cursor.execute(delete_sql, (data["stock_name"], data["stock_link"]))
            connection.commit()
            logging.info(f"删除旧记录：股票名称 {data['stock_name']} - {data['stock_link']}")

        # 转换数据类型
        current_price = float(data["current_price"].replace(',', '')) if data["current_price"] else 0.0
        change_rate = float(data["change_rate"].strip('%')) if data["change_rate"] else 0.0
        consecutive_limit_ups = int(data["consecutive_limit_ups"]) if data["consecutive_limit_ups"] else 0

        # 插入新数据
        sql = """
        INSERT INTO stock_finance (
            stock_name, stock_code, stock_link, current_price, change_rate, 
            consecutive_limit_ups, reason, latest_time
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (
            data["stock_name"], data["stock_code"], data["stock_link"],
            current_price, change_rate, consecutive_limit_ups,
            data["reason"], data["latest_time"]
        ))
        connection.commit()
        logging.info(f"插入新记录：股票名称 {data['stock_name']} - {data['stock_link']}")
    except pymysql.MySQLError as e:
        connection.rollback()
        logging.error(f"插入数据失败：{e}")
    finally:
        cursor.close()
        connection.close()


# 爬虫脚本
def run_script_1():
    logging.info("开始运行脚本1")
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")

    service = Service(executable_path=EDGE_DRIVER_PATH)
    driver = webdriver.Edge(service=service, options=options)

    url = "https://fund.eastmoney.com/data/fundranking.html#tall;c0;r;s1nzf;pn50;ddesc;qsd20240120;qed20250120;qdii;zq;gg;gzbd;gzfs;bbzt;sfbb"
    driver.get(url)

    logging.info("等待页面加载...")
    time.sleep(5)

    try:
        table = driver.find_element(By.ID, "dbtable")
        rows = table.find_elements(By.TAG_NAME, "tr")
        headers = [th.text.strip() for th in rows[0].find_elements(By.TAG_NAME, "th")]

        for row in rows[1:]:
            cols = row.find_elements(By.TAG_NAME, "td")
            row_data = {headers[i]: col.text.strip() for i, col in enumerate(cols)}
            fund_code_link = cols[2].find_element(By.TAG_NAME, "a").get_attribute("href") if cols[2].find_elements(By.TAG_NAME, "a") else "No link"
            row_data["基金代码链接"] = fund_code_link

            # 插入数据到数据库
            insert_fund_ranking({
                "fund_name": row_data["基金简称"],
                "fund_code": row_data["基金代码"],
                "fund_code_link": fund_code_link,
                "net_value_1": row_data["近1月"],
                "net_value_2": row_data["近3月"],
                "net_value_3": row_data["近6月"],
                "net_value_4": row_data["近1年"],
                "daily_increase": row_data["日增长值"],
                "daily_increase_rate": row_data["日增长率"],
                "purchase_status": row_data["申购状态"],
                "fee": row_data["手续费"],
                "operation": row_data["操作"]
            })

        logging.info("数据插入完成！")
    except Exception as e:
        logging.error(f"发生错误：{e}")
    finally:
        logging.info("关闭浏览器...")
        driver.quit()


def run_script_2():
    logging.info("开始运行脚本2")
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")


    # 设置Edge浏览器的驱动路径
    edge_driver_path = r"C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe"  # 替换为你的Edge驱动路径

    # 配置Edge浏览器选项
    edge_options = Options()
    edge_options.add_argument("--headless")  # 无头模式，不显示浏览器界面
    edge_options.add_argument("--disable-gpu")  # 禁用GPU加速

    # 初始化Edge浏览器驱动
    driver = webdriver.Edge(service=Service(edge_driver_path), options=edge_options)

    # 目标网页URL
    url = "https://finance.sina.com.cn/stock/newstock/"

    try:
        # 打开网页
        driver.get(url)
        time.sleep(5)  # 等待页面加载完成

        # 查找新闻卡片
        news_cards = driver.find_elements(By.CSS_SELECTOR, ".feed-card-item")

        # 提取新闻信息
        for card in news_cards:
            title = card.find_element(By.CSS_SELECTOR, "h2 a").text  # 新闻标题
            link = card.find_element(By.CSS_SELECTOR, "h2 a").get_attribute("href")  # 新闻链接
            summary = card.find_element(By.CSS_SELECTOR, ".feed-card-txt-summary").text  # 新闻摘要
            time_posted = card.find_element(By.CSS_SELECTOR, ".feed-card-time").text  # 发布时间
            tags = [tag.text for tag in card.find_elements(By.CSS_SELECTOR, ".feed-card-tags a")]  # 新闻标签



            # 插入数据到数据库
            insert_news({
                "title": title,
                "link": link,
                "time": time_posted,
                "category": tags
            })

    except Exception as e:
        print(f"发生错误: {e}")

    finally:
        # 关闭浏览器
        driver.quit()



def run_script_3():
    logging.info("开始运行脚本3")
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")

    service = Service(executable_path=EDGE_DRIVER_PATH)
    driver = webdriver.Edge(service=service, options=options)

    url = "https://quote.eastmoney.com/center/gridlist.html#global_asia"
    driver.get(url)

    logging.info("等待页面加载...")
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "quotetable"))
        )
    except Exception as e:
        logging.error(f"页面加载失败：{e}")
        driver.quit()
        return

    try:
        table = driver.find_element(By.CLASS_NAME, "quotetable")
        rows = table.find_elements(By.TAG_NAME, "tr")
        headers = [th.text.strip() for th in rows[0].find_elements(By.TAG_NAME, "th")]
        logging.info(f"表头字段: {headers}")

        for row in rows[1:]:
            cols = row.find_elements(By.TAG_NAME, "td")
            row_data = {headers[i]: col.text.strip() for i, col in enumerate(cols)}
            name_col = cols[1]
            name = name_col.text.strip()
            link = name_col.find_element(By.TAG_NAME, "a").get_attribute("href") if name_col.find_elements(By.TAG_NAME, "a") else "No link"

            # 插入数据到数据库
            insert_stock_data({
                "name": name,
                "link": link,
                "latest_price": row_data["最新价"],
                "change_amount": row_data["涨跌额"],
                "change_rate": row_data["涨跌幅"],
                "open_price": row_data["开盘价"],
                "highest_price": row_data["最高价"],
                "lowest_price": row_data["最低价"],
                "previous_close": row_data["昨收价"],
                "amplitude": row_data["振幅"],
                "latest_time": row_data["最新行情时间"]
            })

        logging.info("数据插入完成！")
    except Exception as e:
        logging.error(f"解析表格时发生错误：{e}")
    finally:
        logging.info("关闭浏览器...")
        driver.quit()

def run_script_4():
    logging.info("开始运行脚本4")
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")

    service = Service(executable_path=EDGE_DRIVER_PATH)
    driver = webdriver.Edge(service=service, options=options)

    url = "https://roll.eastmoney.com/fund.html"
    driver.get(url)

    logging.info("等待页面加载...")
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "artList"))
        )
    except Exception as e:
        logging.error(f"页面加载失败：{e}")
        driver.quit()
        return

    try:
        news_list = driver.find_element(By.ID, "artList")
        news_items = news_list.find_elements(By.TAG_NAME, "li")

        for item in news_items:
            time_span = item.find_element(By.TAG_NAME, "span").text.strip()
            category = item.find_element(By.TAG_NAME, "a").text.strip()
            title_link = item.find_elements(By.TAG_NAME, "a")[1]
            title = title_link.text.strip()
            link = title_link.get_attribute("href")

            # 插入数据到数据库
            insert_news({
                "title": title,
                "link": link,
                "time": time_span,
                "category": category
            })

        logging.info("数据插入完成！")
    except Exception as e:
        logging.error(f"解析新闻列表时发生错误：{e}")
    finally:
        logging.info("关闭浏览器...")
        driver.quit()

def run_script_5():

    url = "https://www.1234567.com.cn/"
    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        fund_table = soup.find('div', class_='001_TB tableContent')
        if fund_table:
            table = fund_table.find('table')
            rows = table.find_all('tr')

            for row in rows[1:]:
                cells = row.find_all('td')
                if len(cells) == 13:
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

                    # 插入数据到数据库
                    insert_fund_ranking({
                        "fund_name": fund_name,
                        "fund_code": fund_code,
                        "fund_code_link": fund_bar_links[0],
                        "net_value_1": net_value_1,
                        "net_value_2": net_value_2,
                        "net_value_3": net_value_3,
                        "net_value_4": net_value_4,
                        "daily_increase": daily_increase,
                        "daily_increase_rate": daily_increase_rate,
                        "purchase_status": purchase_status,
                        "fee": fee,
                        "operation": operation
                    })

            logging.info("数据插入完成！")
        else:
            logging.error("未找到基金列表")
    else:
        logging.error(f"请求失败，状态码: {response.status_code}")

def run_script_6():
    logging.info("开始运行脚本6")
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")

    service = Service(executable_path=EDGE_DRIVER_PATH)
    driver = webdriver.Edge(service=service, options=options)

    url = "https://fund.eastmoney.com/a/cjjyw.html"
    driver.get(url)

    logging.info("等待页面加载...")
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "infos"))
        )
    except Exception as e:
        logging.error(f"页面加载失败：{e}")
        driver.quit()
        exit()

    try:
        news_list = driver.find_element(By.CLASS_NAME, "infos")
        items = news_list.find_elements(By.TAG_NAME, "li")

        for item in items:
            time = item.find_element(By.TAG_NAME, "span").text.strip()
            title = item.find_element(By.TAG_NAME, "a").text.strip()
            link = item.find_element(By.TAG_NAME, "a").get_attribute("href")

            # 插入数据到数据库
            insert_news({
                "title": title,
                "link": link,
                "time": time,
                "category": "基金要闻"
            })

        logging.info("数据插入完成！")
    except Exception as e:
        logging.error(f"解析新闻数据时发生错误：{e}")
    finally:
        logging.info("关闭浏览器...")
        driver.quit()

def run_script_7():
    logging.info("开始运行脚本7")
    base_url = "https://finance.sina.com.cn/roll/index.d.html?cid=56588"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
    }
    response = requests.get(base_url, headers=headers)
    response.encoding = response.apparent_encoding

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, "html.parser")
        news_list = soup.find("ul", class_="list_009", id="listcontent")
        if news_list:
            for item in news_list.find_all("li"):
                link = item.find("a")
                if link:
                    title = link.get_text(strip=True)
                    href = link.get("href")
                    time = item.find("span").get_text(strip=True) if item.find("span") else "未知时间"

                    # 插入数据到数据库
                    insert_news({
                        "title": title,
                        "link": href,
                        "time": time,
                        "category": "个股点评"
                    })

            logging.info("数据插入完成！")
        else:
            logging.error("未找到新闻列表，请检查页面结构是否发生变化！")
    else:
        logging.error(f"请求失败，状态码：{response.status_code}")

def run_script_8():
    logging.info("开始运行脚本8")
    base_url = "https://stock.finance.sina.com.cn"
    url = f"{base_url}/stock/go.php/vReport_List/kind/company/index.phtml"
    response = requests.get(url)

    if response.status_code != 200:
        logging.error(f"请求失败，状态码：{response.status_code}")
        exit()

    soup = BeautifulSoup(response.content, 'html.parser')
    table = soup.find('table', class_='tb_01')
    if not table:
        logging.error("未找到表格内容")
        exit()

    rows = table.find_all('tr')[1:]
    for row in rows:
        cells = row.find_all('td')
        if len(cells) < 6:
            continue
        try:
            seq = cells[0].text.strip()
            title = cells[1].find('a').text.strip()
            report_type = cells[2].text.strip()
            publish_date = cells[3].text.strip()
            org = cells[4].find('span').text.strip() if cells[4].find('span') else cells[4].text.strip()
            analyst = cells[5].find('span').text.strip() if cells[5].find('span') else cells[5].text.strip()
            link = cells[1].find('a')['href'] if cells[1].find('a') else None

            if link and not link.startswith('http'):
                link = base_url + link

            # 插入数据到数据库
            insert_news({
                "title": title,
                "link": link,
                "time": publish_date,
                "category": "公司研究研究报告"
            })

        except Exception as e:
            logging.error(f"解析数据时发生错误：{e}")

    logging.info("数据提取完成！")

def run_script_9():
    logging.info("开始运行脚本9")
    base_url = "https://finance.sina.com.cn"
    start_url = f"{base_url}/roll/index.d.html?cid=56907&page=1"

    def fetch_page(url):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except requests.RequestException as e:
            logging.error(f"请求失败：{e}")
            return None

    def extract_news(soup):
        news_list = []
        news_items = soup.select("ul.list_009 li")
        for item in news_items:
            title = item.find('a').text.strip() if item.find('a') else "无标题"
            link = item.find('a')['href'] if item.find('a') else "无链接"
            time = item.find('span').text.strip() if item.find('span') else "无时间"
            news_list.append({
                "标题": title,
                "链接": link,
                "发布时间": time
            })
        return news_list

    def main():
        logging.info("开始爬取数据...")
        soup = fetch_page(start_url)
        if not soup:
            logging.error("无法获取网页内容，请检查链接的合法性或网络连接。")
            return

        news_list = extract_news(soup)
        for news in news_list:
            # 插入数据到数据库
            insert_news({
                "title": news["标题"],
                "link": news["链接"],
                "time": news["发布时间"],
                "category": "基金"
            })

        logging.info("数据插入完成！")

    if __name__ == "__main__":
        main()

def run_script_10():
    logging.info("开始运行脚本10")
    url = "https://finance.sina.com.cn/topnews/#2"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.159 Safari/537.36"
    }
    response = requests.get(url, headers=headers)
    html = response.text

    soup = BeautifulSoup(html, "html.parser")
    news_data = []
    table = soup.find("table", {"cellspacing": "0"})
    if table:
        rows = table.find_all("tr")[1:]
        for row in rows:
            columns = row.find_all("td")
            if len(columns) >= 5:
                news = {
                    "title": columns[1].get_text(strip=True),
                    "url": columns[1].find("a")["href"],
                    "media": columns[2].get_text(strip=True),
                    "time": columns[3].get_text(strip=True),
                    "comment_url": columns[4].find("a")["href"]
                }
                news_data.append(news)

    for news in news_data:
        # 插入数据到数据库
        insert_news({
            "title": news["title"],
            "link": news["url"],
            "time": news["time"],
            "category": "热门新闻排行"
        })

    logging.info("数据插入完成！")

def run_script_11():
    logging.info("开始运行脚本11")
    url = "https://finance.sina.com.cn/roll/index.d.html?cid=56589&page=1"

    def fetch_page(url):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except requests.RequestException as e:
            logging.error(f"请求失败：{e}")
            return None

    def extract_news(soup):
        news_list = []
        news_items = soup.select("ul.list_009 li")
        for item in news_items:
            title = item.find('a').text.strip() if item.find('a') else "无标题"
            link = item.find('a')['href'] if item.find('a') else "无链接"
            time = item.find('span').text.strip() if item.find('span') else "无时间"
            news_list.append({
                "标题": title,
                "链接": link,
                "发布时间": time
            })
        return news_list

    def main():
        logging.info("开始爬取数据...")
        soup = fetch_page(url)
        if not soup:
            logging.error("无法获取网页内容，请检查链接的合法性或网络连接。")
            return

        news_list = extract_news(soup)
        for news in news_list:
            # 插入数据到数据库
            insert_news({
                "title": news["标题"],
                "link": news["链接"],
                "time": news["发布时间"],
                "category": "股市及时雨"
            })

        logging.info("数据插入完成！")

    if __name__ == "__main__":
        main()

def run_script_12():
    logging.info("开始运行脚本12")
    url = "https://finance.sina.com.cn/"
    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        headlines = []

        for headline in soup.find_all('h3', {'data-client': 'headline'}):
            title_tag = headline.find('a')
            if title_tag:
                title = title_tag.get_text()
                link = title_tag['href']
                headlines.append({'title': title, 'link': link})

        additional_links = []
        for ul_tag in soup.find_all('ul', {'class': 'm-list'}):
            for li_tag in ul_tag.find_all('li'):
                a_tag = li_tag.find('a')
                if a_tag:
                    title = a_tag.get_text()
                    link = a_tag['href']
                    additional_links.append({'title': title, 'link': link})

        for headline in headlines:
            # 插入数据到数据库
            insert_news({
                "title": headline["title"],
                "link": headline["link"],
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "category": "主要新闻"
            })

        for additional in additional_links:
            # 插入数据到数据库
            insert_news({
                "title": additional["title"],
                "link": additional["link"],
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "category": "更多新闻"
            })

        logging.info("数据插入完成！")
    else:
        logging.error(f"请求失败，状态码: {response.status_code}")

def run_script_13():
    logging.info("开始运行脚本13")
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")

    service = Service(executable_path=EDGE_DRIVER_PATH)
    driver = webdriver.Edge(service=service, options=options)

    url = "https://finance.sina.com.cn/stock/usstock/sector.shtml"
    driver.get(url)

    logging.info("等待页面加载...")
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "data"))
        )
    except Exception as e:
        logging.error(f"页面加载失败：{e}")
        driver.quit()
        exit()

    try:
        table = driver.find_element(By.ID, "data")
        rows = table.find_elements(By.TAG_NAME, "tr")

        headers = [th.text.strip() for th in rows[0].find_elements(By.TAG_NAME, "th")]
        logging.info(f"表头字段: {headers}")

        for row in rows[1:]:
            cols = row.find_elements(By.TAG_NAME, "td")
            row_data = {headers[i]: col.text.strip() for i, col in enumerate(cols)}

            name_col = cols[0]
            name = name_col.text.strip()
            name_link = name_col.find_element(By.TAG_NAME, "a").get_attribute("href") if name_col.find_elements(By.TAG_NAME, "a") else "No link"

            # 插入数据到数据库
            insert_stock_data({
                "name": name,
                "link": name_link,
                "latest_price": row_data["最新价"],
                "change_amount": row_data["涨跌额"],
                "change_rate": row_data["涨跌幅"],
                "open_price": row_data["开盘价"],
                "highest_price": row_data["最高价"],
                "lowest_price": row_data["最低价"],
                "previous_close": row_data["昨收价"],
                "amplitude": row_data["振幅"],
                "latest_time": row_data["最新行情时间"]
            })

        logging.info("数据插入完成！")
    except Exception as e:
        logging.error(f"解析表格时发生错误：{e}")
    finally:
        logging.info("关闭浏览器...")
        driver.quit()

def run_script_14():
    logging.info("开始运行脚本14")
    # 配置Edge浏览器选项
    edge_options = Options()
    edge_options.add_argument("--headless")  # 无头模式，不显示浏览器界面
    edge_options.add_argument("--disable-gpu")  # 禁用GPU加速

    edge_driver_path = r"C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe"
    service = Service(edge_driver_path)
    driver = webdriver.Edge(service=service)

    url = "https://www.zhihu.com/knowledge-plan/hot-question/hot/0/hour"
    driver.get(url)

    time.sleep(5)
    for _ in range(5):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

    page_source = driver.page_source
    soup = BeautifulSoup(page_source, 'html.parser')
    questions = soup.find_all('div', class_='css-15kzvwj')

    for question in questions:
        link = question.find('a', class_='css-2ietpx')
        if link:
            question_text = link.get_text(strip=True)
            question_url = link['href']

            # 插入数据到数据库
            insert_news({
                "title": question_text,
                "link": question_url,
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "category": "知乎热榜"
            })

    logging.info("数据插入完成！")
    driver.quit()

# 爬虫脚本15-29
def run_script_15():
    logging.info("开始运行脚本15")
    url = "https://www.yicai.com/topic/"
    response = requests.get(url)

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        topic_list = soup.find('div', id='newslist').find_all('a', class_='f-db')

        for topic in topic_list:
            link = urljoin(url, topic['href'])
            title = topic.find('h2').text.strip()
            content = topic.find('p').text.strip()
            images = [img['src'] for img in topic.find_all('img')]
            hotnum = topic.find('span', class_='news_hot').text.strip()

            # 插入数据到数据库
            insert_news({
                "title": title,
                "link": link,
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "category": "第一财经专题"
            })

        logging.info("数据插入完成！")
    else:
        logging.error(f"请求失败，状态码：{response.status_code}")

def run_script_16():
    logging.info("开始运行脚本16")
    url = "https://www.yicai.com/feed/1148"
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")
    driver = webdriver.Edge(options=options)
    driver.get(url)

    try:
        element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, 'newslist'))
        )
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')
        news_list = soup.find('div', id='newslist')
        if news_list:
            news_items = news_list.find_all('a', class_='f-db')
            for item in news_items:
                link = item['href']
                if not link.startswith('http'):
                    link = "https://www.yicai.com" + link
                title = item.find('h2').text.strip()
                content = item.find('p').text.strip()
                hotnum_tag = item.find('span', class_='news_hot')
                hotnum = hotnum_tag.text.strip() if hotnum_tag else '未找到热度'
                time_tag = item.find('div', class_='rightspan').find_all('span')[-1]
                time = time_tag.text.strip() if time_tag else '未找到时间'

                # 插入数据到数据库
                insert_news({
                    "title": title,
                    "link": link,
                    "time": time,
                    "category": "第一财经主题前瞻"
                })

        logging.info("数据插入完成！")
    finally:
        driver.quit()

def run_script_17():
    logging.info("开始运行脚本17")
    url = "https://www.yicai.com/image/"
    response = requests.get(url)

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        image_list = soup.find('div', id='newslist').find_all('a', class_='f-db')

        for image in image_list:
            link = urljoin(url, image['href'])
            title = image.find('h2').text.strip()
            content = image.find('p').text.strip()
            images = [img['src'] for img in image.find_all('img')]
            hotnum = image.find('span', class_='news_hot').text.strip()

            # 插入数据到数据库
            insert_news({
                "title": title,
                "link": link,
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "category": "第一财经图集"
            })

        logging.info("数据插入完成！")
    else:
        logging.error(f"请求失败，状态码：{response.status_code}")

def run_script_18():
    logging.info("开始运行脚本18")
    url = "https://www.yicai.com/brief/"
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")
    driver = webdriver.Edge(options=options)
    driver.get(url)

    try:
        brief_list = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, 'm-brief'))
        )
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')
        brief_list = soup.find('div', id='onlist').find_all('li', class_='m-brief')

        for brief in brief_list:
            time_element = brief.find('span').text.strip()
            title = brief.find('b').text.strip()
            content_p = brief.find('p')
            content = content_p.text.strip() if content_p and content_p.text else '无内容信息'
            link_element = brief.find('a')
            link = urljoin("https://www.yicai.com", link_element['href']) if link_element and link_element['href'] else '无链接信息'

            # 插入数据到数据库
            insert_news({
                "title": title,
                "link": link,
                "time": time_element,
                "category": "第一财经快讯"
            })

        logging.info("数据插入完成！")
    finally:
        driver.quit()

def run_script_19():
    logging.info("开始运行脚本19")
    url = "https://www.yicai.com/video/"
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")
    driver = webdriver.Edge(options=options)
    driver.get(url)

    try:
        video_list = WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'div.m-con.m-list5 li'))
        )
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')
        video_list = soup.find('div', class_='m-con m-list5').find_all('li')

        for video in video_list:
            rank = video.find('span').text
            title = video.find('a').text
            link = video.find('a')['href']
            full_link = urljoin("https://www.yicai.com", link)

            driver.get(full_link)
            time.sleep(2)
            video_page_source = driver.page_source
            video_soup = BeautifulSoup(video_page_source, 'html.parser')

            hot_element = video_soup.find('a', class_='hashot f-fr')
            hot_count = hot_element.find('sup').text if hot_element and hot_element.find('sup') else '无热度信息'
            time_element = video_soup.find('em', class_='f-fl')
            publish_time = time_element.text if time_element else '无发布时间信息'

            # 插入数据到数据库
            insert_news({
                "title": title,
                "link": full_link,
                "time": publish_time,
                "category": "第一财经视频"
            })

        logging.info("数据插入完成！")
    finally:
        driver.quit()

def run_script_20():
    logging.info("开始运行脚本20")
    base_url = "https://www.yicai.com/epaper/pc/202501/16/"
    page_numbers = [f'node_A{i:02d}.html' for i in range(1, 13)]

    for page in page_numbers:
        url = base_url + page
        logging.info(f"正在爬取: {url}")
        response = requests.get(url)
        response.encoding = 'utf-8'

        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            news_list = soup.find('div', class_='newslist')
            if news_list:
                news_items = news_list.find_all('li')

                for item in news_items:
                    title = item.find('h3').text.strip()
                    link = item.find('a')['href']
                    content = item.find('p').text.strip()

                    # 插入数据到数据库
                    insert_news({
                        "title": title,
                        "link": link,
                        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "category": "第一财经日报"
                    })

                logging.info("数据插入完成！")
            else:
                logging.error("未找到新闻列表")
        else:
            logging.error(f"请求失败，状态码: {response.status_code}")

def run_script_21():
    logging.info("开始运行脚本21")
    url = "https://www.yicai.com/feed/1129"
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")
    driver = webdriver.Edge(options=options)
    driver.get(url)

    try:
        element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, 'newslist'))
        )
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')
        news_list = soup.find('div', id='newslist')
        if news_list:
            news_items = news_list.find_all('a', class_='f-db')
            for item in news_items:
                link = item['href']
                if not link.startswith('http'):
                    link = "https://www.yicai.com" + link
                title = item.find('h2').text.strip()
                content = item.find('p').text.strip()
                hotnum_tag = item.find('span', class_='news_hot')
                hotnum = hotnum_tag.text.strip() if hotnum_tag else '未找到热度'
                time_tag = item.find('div', class_='rightspan').find_all('span')[-1]
                time = time_tag.text.strip() if time_tag else '未找到时间'

                # 插入数据到数据库
                insert_news({
                    "title": title,
                    "link": link,
                    "time": time,
                    "category": "第一财经晚间公告"
                })

        logging.info("数据插入完成！")
    finally:
        driver.quit()

def run_script_22():
    logging.info("开始运行脚本22")
    url = "https://www.yicai.com/brief/"
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")
    driver = webdriver.Edge(options=options)
    driver.get(url)

    try:
        brief_list = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, 'm-brief'))
        )
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')
        brief_list = soup.find('div', id='onlist').find_all('li', class_='m-brief')

        for brief in brief_list:
            time_element = brief.find('span', class_='f-fl').text.strip() if brief.find('span', class_='f-fl') else '无时间信息'
            title = brief.find('b').text.strip() if brief.find('b') else '无标题信息'
            content_p = brief.find('p')
            content = content_p.text.strip() if content_p and content_p.text else '无内容信息'
            link_element = brief.find('a')
            link = urljoin("https://www.yicai.com", link_element['href']) if link_element and link_element['href'] else '无链接信息'

            # 插入数据到数据库
            insert_news({
                "title": title,
                "link": link,
                "time": time_element,
                "category": "第一财经盯盘"
            })

        logging.info("数据插入完成！")
    finally:
        driver.quit()

def run_script_23():
    logging.info("开始运行脚本23")
    url = "https://www.cls.cn/depth?id=1005"
    service = Service(executable_path=EDGE_DRIVER_PATH)
    options = Options()
    options.add_argument("start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    driver = webdriver.Edge(service=service, options=options)
    driver.get(url)

    time.sleep(5)
    html = driver.page_source
    soup = BeautifulSoup(html, 'html.parser')
    news_items = soup.find_all('div', class_='subject-interest-list')

    if news_items:
        for item in news_items:
            time_tag = item.find('div', class_='f-r f-s-12 c-999 subject-interest-time')
            if time_tag:
                time_info = time_tag.text.strip()
                time_part = time_info.split('阅')[0].strip()
                if "小时前" in time_part or "分钟前" in time_part:
                    title_tag = item.find('a', class_='f-w-b c-222 link-hover')
                    if title_tag:
                        title = title_tag.text.strip()
                        link = title_tag['href']
                    brief_tag = item.find('div', class_='f-s-14 c-666 line2 subject-interest-brief')
                    if brief_tag:
                        brief = brief_tag.text.strip()
                    views = int(''.join(filter(str.isdigit, time_info.split('阅')[1])))

                    # 插入数据到数据库
                    insert_news({
                        "title": title,
                        "link": link,
                        "time": time_info,
                        "category": "财联社公司"
                    })

        logging.info("数据插入完成！")
    else:
        logging.error("未找到新闻条目")

    driver.quit()

def run_script_24():
    logging.info("开始运行脚本24")
    url = "https://www.cls.cn/depth?id=1006"
    service = Service(executable_path=EDGE_DRIVER_PATH)
    options = Options()
    options.add_argument("start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    driver = webdriver.Edge(service=service, options=options)
    driver.get(url)

    time.sleep(5)
    try:
        while True:
            load_more_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CLASS_NAME, "list-more-button"))
            )
            load_more_button.click()
            time.sleep(2)
    except Exception as e:
        logging.error("没有更多新闻条目或加载更多按钮不可点击。")

    html = driver.page_source
    soup = BeautifulSoup(html, 'html.parser')
    news_items = soup.find_all('div', class_='subject-interest-list')

    if news_items:
        for item in news_items:
            time_tag = item.find('div', class_='f-r f-s-12 c-999 subject-interest-time')
            if time_tag:
                time_info = time_tag.text.strip()
                time_part = time_info.split('阅')[0].strip()
                if "小时前" in time_part or "分钟前" in time_part:
                    title_tag = item.find('a', class_='f-w-b c-222 link-hover')
                    if title_tag:
                        title = title_tag.text.strip()
                        link = title_tag['href']
                    brief_tag = item.find('div', class_='f-s-14 c-666 line2 subject-interest-brief')
                    if brief_tag:
                        brief = brief_tag.text.strip()
                    views = int(''.join(filter(str.isdigit, time_info.split('阅')[1])))

                    # 插入数据到数据库
                    insert_news({
                        "title": title,
                        "link": link,
                        "time": time_info,
                        "category": "财联社地产"
                    })

        logging.info("数据插入完成！")
    else:
        logging.error("未找到新闻条目")

    driver.quit()

def run_script_25():
    logging.info("开始运行脚本25")
    url = "https://www.cls.cn/depth?id=1110"
    service = Service(executable_path=EDGE_DRIVER_PATH)
    options = Options()
    options.add_argument("start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    driver = webdriver.Edge(service=service, options=options)
    driver.get(url)

    time.sleep(5)
    try:
        while True:
            load_more_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CLASS_NAME, "list-more-button"))
            )
            load_more_button.click()
            time.sleep(2)
    except Exception as e:
        logging.error("没有更多新闻条目或加载更多按钮不可点击。")

    html = driver.page_source
    soup = BeautifulSoup(html, 'html.parser')
    news_items = soup.find_all('div', class_='subject-interest-list')

    if news_items:
        for item in news_items:
            time_tag = item.find('div', class_='f-r f-s-12 c-999 subject-interest-time')
            if time_tag:
                time_info = time_tag.text.strip()
                time_part = time_info.split('阅')[0].strip()
                if "小时前" in time_part or "分钟前" in time_part:
                    title_tag = item.find('a', class_='f-w-b c-222 link-hover')
                    if title_tag:
                        title = title_tag.text.strip()
                        link = title_tag['href']
                    brief_tag = item.find('div', class_='f-s-14 c-666 line2 subject-interest-brief')
                    if brief_tag:
                        brief = brief_tag.text.strip()
                    views = int(''.join(filter(str.isdigit, time_info.split('阅')[1])))

                    # 插入数据到数据库
                    insert_news({
                        "title": title,
                        "link": link,
                        "time": time_info,
                        "category": "财联社基金ETF"
                    })

        logging.info("数据插入完成！")
    else:
        logging.error("未找到新闻条目")

    driver.quit()

def run_script_26():
    logging.info("开始运行脚本26")
    url = "https://www.cls.cn/"
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")
    driver = webdriver.Edge(options=options)
    driver.get(url)

    try:
        ranking_box = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CLASS_NAME, "home-article-ranking-box"))
        )
        news_items = ranking_box.find_elements(By.CLASS_NAME, "home-article-ranking-list")

        for item in news_items:
            rank = item.find_element(By.CLASS_NAME, "article-serial").text.strip()
            title = item.find_element(By.CLASS_NAME, "home-article-ranking-title").find_element(By.TAG_NAME, "a").text.strip()
            link = item.find_element(By.CLASS_NAME, "home-article-ranking-title").find_element(By.TAG_NAME, "a").get_attribute("href")

            # 插入数据到数据库
            insert_news({
                "title": title,
                "link": link,
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "category": "财联社热门文章排行榜"
            })

        logging.info("数据插入完成！")
    finally:
        driver.quit()

def run_script_27():
    logging.info("开始运行脚本27")
    url = "https://www.cls.cn/hotPlate"
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")
    driver = webdriver.Edge(options=options)
    driver.get(url)

    try:
        table = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CLASS_NAME, "watch-table"))
        )
        rows = table.find_elements(By.TAG_NAME, "tr")

        headers = [th.text.strip() for th in rows[0].find_elements(By.TAG_NAME, "th")]

        for row in rows[1:]:
            cols = row.find_elements(By.TAG_NAME, "td")
            if len(cols) < len(headers):
                continue

            sector_name = cols[0].find_element(By.TAG_NAME, "a").text.strip()
            sector_link = cols[0].find_element(By.TAG_NAME, "a").get_attribute("href")
            change_rate = cols[1].text.strip()
            leader_name = cols[2].find_element(By.TAG_NAME, "p").text.strip()
            leader_link = cols[2].find_element(By.TAG_NAME, "a").get_attribute("href")
            leader_change_rate = cols[2].find_element(By.CLASS_NAME, "c-de0422").text.strip()
            fund_flow = cols[3].text.strip()
            rise_fall_ratio = cols[4].text.strip()

            # 插入数据到数据库
            insert_news({
                "title": sector_name,
                "link": sector_link,
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "category": "财联社热门股票板块"
            })

        logging.info("数据插入完成！")
    finally:
        driver.quit()

def run_script_28():
    logging.info("开始运行脚本28")
    url = "https://www.cls.cn/subject"
    service = Service(executable_path=EDGE_DRIVER_PATH)
    options = Options()
    options.add_argument("start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    driver = webdriver.Edge(service=service, options=options)
    driver.get(url)

    time.sleep(5)
    html = driver.page_source
    soup = BeautifulSoup(html, 'html.parser')
    recommend_items = soup.find_all('div', class_='home-recommend-item')

    if recommend_items:
        for item in recommend_items:
            topic_name_tag = item.find('a', class_='home-subject-list-title')
            if topic_name_tag:
                topic_name = topic_name_tag.text.strip()
                topic_link = topic_name_tag['href']
                follow_count_tag = item.find('div', class_='home-subject-list-number')
                follow_count = follow_count_tag.text.strip() if follow_count_tag else '无关注数量'

                # 插入数据到数据库
                insert_news({
                    "title": topic_name,
                    "link": topic_link,
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "category": "财联社热门话题推荐"
                })

        logging.info("数据插入完成！")
    else:
        logging.error("未找到话题推荐")

    driver.quit()

def run_script_29():
    logging.info("开始运行脚本29")
    # 配置日志
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    # 手动指定 WebDriver 路径
    WEBDRIVER_PATH = r"C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe"

    # 初始化 Selenium WebDriver
    options = webdriver.EdgeOptions()
    options.add_argument("--headless")  # 无头模式
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")  # 减少日志输出

    # 初始化 WebDriver
    service = webdriver.EdgeService(executable_path=WEBDRIVER_PATH)
    driver = webdriver.Edge(service=service, options=options)

    # 目标网页 URL
    url = "https://www.cls.cn/finance"

    # 打开网页
    driver.get(url)

    # 使用 WebDriverWait 确保页面加载完成
    logging.info("等待页面加载...")
    try:
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CLASS_NAME, "watch-table-box"))
        )
    except Exception as e:
        logging.error(f"页面加载失败：{e}")
        driver.quit()
        exit()

    # 定位表格
    logging.info("定位表格...")
    try:
        table = driver.find_element(By.CLASS_NAME, "watch-table")
        rows = table.find_elements(By.TAG_NAME, "tr")

        # 提取表头
        headers = [th.text.strip() for th in rows[0].find_elements(By.TAG_NAME, "th")]
        logging.info(f"表头字段: {headers}")

        # 提取表格数据
        for row in rows[1:]:  # 跳过表头
            cols = row.find_elements(By.TAG_NAME, "td")
            if len(cols) < len(headers):  # 跳过空行或不完整的行
                continue

            # 提取股票名称、代码和链接
            stock_link = cols[0].find_element(By.TAG_NAME, "a").get_attribute("href")
            stock_name = cols[0].find_element(By.TAG_NAME, "a").find_element(By.CLASS_NAME, "f-w-b").text.strip()
            stock_code = cols[0].find_element(By.TAG_NAME, "a").find_element(By.CLASS_NAME, "f-s-12").text.strip()
            current_price = cols[1].text.strip()
            change_rate = cols[2].text.strip()
            consecutive_limit_ups = cols[3].text.strip()
            reason = cols[4].text.strip()

            # 插入数据到数据库
            insert_stock_finance({
                "stock_name": stock_name,
                "stock_code": stock_code,
                "stock_link": stock_link,
                "current_price": current_price,
                "change_rate": change_rate,
                "consecutive_limit_ups": consecutive_limit_ups,
                "reason": reason,
                "latest_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

    except Exception as e:
        logging.error(f"解析表格时发生错误：{e}")

    finally:
        # 关闭浏览器
        logging.info("关闭浏览器...")
        driver.quit()





# 创建线程
threads = [
    threading.Thread(target=run_script_1),
    threading.Thread(target=run_script_2),
    threading.Thread(target=run_script_3),
    threading.Thread(target=run_script_4),
    threading.Thread(target=run_script_5),
    threading.Thread(target=run_script_6),
    threading.Thread(target=run_script_7),
    threading.Thread(target=run_script_8),
    threading.Thread(target=run_script_9),
    threading.Thread(target=run_script_10),
    threading.Thread(target=run_script_11),
    threading.Thread(target=run_script_12),
    threading.Thread(target=run_script_13),
    threading.Thread(target=run_script_14),
    threading.Thread(target=run_script_15),
    threading.Thread(target=run_script_16),
    threading.Thread(target=run_script_17),
    threading.Thread(target=run_script_18),
    threading.Thread(target=run_script_19),
    threading.Thread(target=run_script_20),
    threading.Thread(target=run_script_21),
    threading.Thread(target=run_script_22),
    threading.Thread(target=run_script_23),
    threading.Thread(target=run_script_24),
    threading.Thread(target=run_script_25),
    threading.Thread(target=run_script_26),
    threading.Thread(target=run_script_27),
    threading.Thread(target=run_script_28),
    threading.Thread(target=run_script_29)
]

# 启动线程
for thread in threads:
    thread.start()

# 等待所有线程完成
for thread in threads:
    thread.join()

logging.info("所有脚本运行完成")