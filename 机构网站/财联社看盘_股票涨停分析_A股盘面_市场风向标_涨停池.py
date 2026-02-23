from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import logging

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