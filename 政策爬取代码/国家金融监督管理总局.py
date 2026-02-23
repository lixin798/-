from selenium import webdriver
from selenium.common import TimeoutException, NoSuchElementException
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import re

# 设置Edge浏览器驱动路径
edge_driver_path = r"C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe"  # 替换为你的Edge驱动路径

# 初始化Edge浏览器
service = Service(edge_driver_path)
driver = webdriver.Edge(service=service)

# 打开目标网页
url = "https://www.nfra.gov.cn/cn/view/pages/zhengwuxinxi/zhengfuxinxi.html?signIndex=4#1"
driver.get(url)

try:
    # 显式等待页面加载完成
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CLASS_NAME, "zhengce-gz-ul"))
    )

    # 获取所有政策文件列表项
    policy_items = driver.find_elements(By.CLASS_NAME, "up-down-list")

    # 遍历每个政策文件列表项
    for item in policy_items:
        try:
            # 显式等待标题元素加载完成
            title_element = WebDriverWait(item, 5).until(
                EC.presence_of_element_located((By.CLASS_NAME, "titile"))
            )
            title = title_element.text.strip()
            link = title_element.find_element(By.TAG_NAME, "a").get_attribute("href")

            # 获取发布时间
            publish_time = item.find_element(By.CLASS_NAME, "tz-set").text.strip()

            # 提取“自”后面的时间部分，并去掉“起施行”字样
            match = re.search(r"自(\d{4}年\d{1,2}月\d{1,2}日)", publish_time)
            if match:
                effective_date = match.group(1)  # 提取匹配的时间部分
            else:
                effective_date = "未找到有效日期"

            # 打印结果
            print("标题:", title)
            print("链接:", link)
            print("发布时间:", publish_time)
            print("生效时间:", effective_date)
            print("-" * 50)

        except TimeoutException:
            print("未找到标题元素，跳过当前项")
        except NoSuchElementException:
            print("未找到子元素，跳过当前项")

except Exception as e:
    print("发生错误:", e)

finally:
    # 关闭浏览器
    driver.quit()