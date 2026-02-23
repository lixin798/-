from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# 手动指定 Edge WebDriver 路径
EDGE_DRIVER_PATH = r"C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe"

# 初始化Selenium WebDriver
options = webdriver.EdgeOptions()
options.add_argument("--headless")  # 无头模式
options.add_argument("--disable-gpu")
options.add_argument("--log-level=3")  # 减少日志输出

# 初始化 WebDriver
service = Service(executable_path=EDGE_DRIVER_PATH)
driver = webdriver.Edge(service=service, options=options)

# 目标网页URL
url = "https://quote.eastmoney.com/center/gridlist.html#global_asia"

# 打开网页
driver.get(url)

# 使用 WebDriverWait 确保页面加载完成
logging.info("等待页面加载...")
try:
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CLASS_NAME, "quotetable"))
    )
except Exception as e:
    logging.error(f"页面加载失败：{e}")
    driver.quit()
    exit()

# 定位表格
logging.info("定位表格...")
try:
    table = driver.find_element(By.CLASS_NAME, "quotetable")
    rows = table.find_elements(By.TAG_NAME, "tr")

    # 提取表头
    headers = [th.text.strip() for th in rows[0].find_elements(By.TAG_NAME, "th")]
    logging.info(f"表头字段: {headers}")

    # 提取表格数据
    for row in rows[1:]:  # 跦过表头
        cols = row.find_elements(By.TAG_NAME, "td")
        row_data = {headers[i]: col.text.strip() for i, col in enumerate(cols)}

        # 提取名称和链接
        name_col = cols[1]  # 第二列是名称
        name = name_col.text.strip()
        link = name_col.find_element(By.TAG_NAME, "a").get_attribute("href") if name_col.find_elements(By.TAG_NAME, "a") else "No link"

        # 输出每一行的数据
        print("东方财富_行情中心_全球指数_亚洲股市:")
        print(f"序号: {row_data['序号']}")
        print(f"名称: {name} (链接: {link})")
        print(f"最新价: {row_data['最新价']}")
        print(f"涨跌额: {row_data['涨跌额']}")
        print(f"涨跌幅: {row_data['涨跌幅']}")
        print(f"开盘价: {row_data['开盘价']}")
        print(f"最高价: {row_data['最高价']}")
        print(f"最低价: {row_data['最低价']}")
        print(f"昨收价: {row_data['昨收价']}")
        print(f"振幅: {row_data['振幅']}")
        print(f"最新行情时间: {row_data['最新行情时间']}")
        print("-" * 40)  # 分隔线

except Exception as e:
    logging.error(f"解析表格时发生错误：{e}")

finally:
    # 关闭浏览器
    logging.info("关闭浏览器...")
    driver.quit()