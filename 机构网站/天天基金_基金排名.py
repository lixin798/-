from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
import time

# 配置日志（可选）
import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# 手动指定 Edge WebDriver 路径
EDGE_DRIVER_PATH = r"C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe"

# 初始化Selenium WebDriver
options = webdriver.EdgeOptions()
options.add_argument("--headless")  # 无头模式，不显示浏览器界面
options.add_argument("--disable-gpu")
options.add_argument("--log-level=3")  # 减少日志输出

# 初始化 WebDriver
service = Service(executable_path=EDGE_DRIVER_PATH)
driver = webdriver.Edge(service=service, options=options)

# 目标网页URL
url = "https://fund.eastmoney.com/data/fundranking.html#tall;c0;r;s1nzf;pn50;ddesc;qsd20240120;qed20250120;qdii;zq;gg;gzbd;gzfs;bbzt;sfbb"

# 打开网页
driver.get(url)

# 等待页面加载（可根据实际情况调整等待时间）
logging.info("等待页面加载...")
time.sleep(5)  # 等待5秒，确保页面加载完成

# 找到表格内容
try:
    # 定位表格
    logging.info("定位表格...")
    table = driver.find_element(By.ID, "dbtable")
    rows = table.find_elements(By.TAG_NAME, "tr")

    # 提取表头
    headers = [th.text.strip() for th in rows[0].find_elements(By.TAG_NAME, "th")]
    print("表头:", headers)

    # 提取表格数据
    for row in rows[1:]:  # 跳过表头
        cols = row.find_elements(By.TAG_NAME, "td")
        row_data = {headers[i]: col.text.strip() for i, col in enumerate(cols)}

        # 提取基金代码对应的链接
        fund_code_link = cols[2].find_element(By.TAG_NAME, "a").get_attribute("href") if cols[2].find_elements(By.TAG_NAME, "a") else "No link"
        row_data["基金代码链接"] = fund_code_link

        # 竖着输出每一行的数据
        for header, value in row_data.items():
            if header in ["比较","近2年", "近3年", "可购\n全部", "基金代码链接"]:
                continue  # 跳过“近2年”、“近3年”、“可购”、“全部”和“基金代码链接”字段
            if header == "基金简称":
                print("天天基金_基金排名:")
                print(f"{header}: {value} ({fund_code_link})")  # 输出基金简称和链接
            else:
                print(f"{header}: {value}")
        print("-" * 40)  # 分隔线，方便区分不同行

except Exception as e:
    logging.error(f"发生错误：{e}")

finally:
    # 关闭浏览器
    logging.info("关闭浏览器...")
    driver.quit()