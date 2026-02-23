from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
import time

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

        # 打印提取的信息
        print("新浪财经_新股滚动新闻:")
        print(f"标题: {title}")
        print(f"链接: {link}")
        print(f"摘要: {summary}")
        print(f"发布时间: {time_posted}")
        print(f"标签: {', '.join(tags)}")
        print("-" * 50)

except Exception as e:
    print(f"发生错误: {e}")

finally:
    # 关闭浏览器
    driver.quit()