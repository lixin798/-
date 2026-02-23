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

# 初始化 Selenium WebDriver
options = webdriver.EdgeOptions()
options.add_argument("--headless")  # 无头模式
options.add_argument("--disable-gpu")
options.add_argument("--log-level=3")  # 减少日志输出

# 初始化 WebDriver
service = Service(executable_path=EDGE_DRIVER_PATH)
driver = webdriver.Edge(service=service, options=options)

# 目标网页 URL
url = "https://fund.eastmoney.com/ztjj/#!syl/D"

# 打开网页
driver.get(url)

# 使用 WebDriverWait 确保页面加载完成
logging.info("等待页面加载...")
try:
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "ulContent"))
    )
except Exception as e:
    logging.error(f"页面加载失败：{e}")
    driver.quit()
    exit()

# 定位数据列表
logging.info("定位数据列表...")
try:
    list_data = driver.find_element(By.ID, "ulContent")
    items = list_data.find_elements(By.TAG_NAME, "li")

    # 提取数据
    for item in items:
        name = item.find_element(By.CLASS_NAME, "spanwz").text.strip()
        change_rate = item.find_element(By.CLASS_NAME, "spanzzl").text.strip()
        print('天天基金_主题基金_热门主题:')
        print(f"板块名称: {name}, 涨跌幅: {change_rate}")

except Exception as e:
    logging.error(f"解析数据时发生错误：{e}")

finally:
    # 关闭浏览器
    logging.info("关闭浏览器...")
    driver.quit()