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
url = "https://roll.eastmoney.com/fund.html"

# 打开网页
driver.get(url)

# 使用 WebDriverWait 确保页面加载完成
logging.info("等待页面加载...")
try:
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "artList"))
    )
except Exception as e:
    logging.error(f"页面加载失败：{e}")
    driver.quit()
    exit()

# 定位新闻列表
logging.info("定位新闻列表...")
try:
    news_list = driver.find_element(By.ID, "artList")
    news_items = news_list.find_elements(By.TAG_NAME, "li")

    # 提取新闻信息
    for item in news_items:
        # 提取发布时间
        time_span = item.find_element(By.TAG_NAME, "span").text.strip()

        # 提取新闻类别
        category = item.find_element(By.TAG_NAME, "a").text.strip()

        # 提取新闻标题和链接
        title_link = item.find_elements(By.TAG_NAME, "a")[1]  # 第二个 <a> 标签是新闻标题
        title = title_link.text.strip()
        link = title_link.get_attribute("href")

        # 输出结果
        print("东方财富_滚动新闻:")
        print(f"发布时间: {time_span}")
        print(f"类别: {category}")
        print(f"标题: {title}")
        print(f"链接: {link}")
        print("-" * 40)  # 分隔线

except Exception as e:
    logging.error(f"解析新闻列表时发生错误：{e}")

finally:
    # 关闭浏览器
    logging.info("关闭浏览器...")
    driver.quit()