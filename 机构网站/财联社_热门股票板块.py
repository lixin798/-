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
url = "https://www.cls.cn/hotPlate"

# 打开网页
driver.get(url)

# 使用 WebDriverWait 确保页面加载完成
logging.info("等待页面加载...")
try:
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CLASS_NAME, "watch-table"))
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

        # 提取板块名称和链接
        sector_name = cols[0].find_element(By.TAG_NAME, "a").text.strip()
        sector_link = cols[0].find_element(By.TAG_NAME, "a").get_attribute("href")

        # 提取涨跌幅
        change_rate = cols[1].text.strip()

        # 提取领涨龙头和链接
        leader_name = cols[2].find_element(By.TAG_NAME, "p").text.strip()
        leader_link = cols[2].find_element(By.TAG_NAME, "a").get_attribute("href")
        leader_change_rate = cols[2].find_element(By.CLASS_NAME, "c-de0422").text.strip()

        # 提取资金流向
        fund_flow = cols[3].text.strip()

        # 提取涨跌比
        rise_fall_ratio = cols[4].text.strip()

        # 输出每一行的数据
        print(f"财联社_热门股票板块:")
        print(f"板块名称: {sector_name}")
        print(f"板块链接: {sector_link}")
        print(f"涨跌幅: {change_rate}")
        print(f"领涨龙头: {leader_name} ({leader_change_rate})")
        print(f"领涨龙头链接: {leader_link}")
        print(f"资金流向: {fund_flow}")
        print(f"涨跌比: {rise_fall_ratio}")
        print("-" * 40)  # 分隔线

except Exception as e:
    logging.error(f"解析表格时发生错误：{e}")

finally:
    # 关闭浏览器
    logging.info("关闭浏览器...")
    driver.quit()