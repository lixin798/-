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
url = "https://www.cls.cn/"

# 打开网页
driver.get(url)

# 使用 WebDriverWait 确保页面加载完成
logging.info("等待页面加载...")
try:
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CLASS_NAME, "home-article-ranking-box"))
    )
except Exception as e:
    logging.error(f"页面加载失败：{e}")
    driver.quit()
    exit()

# 定位新闻排行榜
logging.info("定位新闻排行榜...")
try:
    ranking_box = driver.find_element(By.CLASS_NAME, "home-article-ranking-box")
    news_items = ranking_box.find_elements(By.CLASS_NAME, "home-article-ranking-list")

    # 提取新闻数据
    for item in news_items:
        rank = item.find_element(By.CLASS_NAME, "article-serial").text.strip()
        title = item.find_element(By.CLASS_NAME, "home-article-ranking-title").find_element(By.TAG_NAME, "a").text.strip()
        link = item.find_element(By.CLASS_NAME, "home-article-ranking-title").find_element(By.TAG_NAME, "a").get_attribute("href")

        # 输出新闻数据
        print(f"财联社_热门文章排行榜:")
        print(f"排名: {rank}")
        print(f"标题: {title}")
        print(f"链接: {link}")
        print("-" * 40)  # 分隔线

except Exception as e:
    logging.error(f"解析新闻排行榜时发生错误：{e}")

finally:
    # 关闭浏览器
    logging.info("关闭浏览器...")
    driver.quit()