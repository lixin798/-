from selenium import webdriver
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from bs4 import BeautifulSoup
import time

# 设置Selenium WebDriver，使用Microsoft Edge
service = Service(EdgeChromiumDriverManager().install())
driver = webdriver.Edge(service=service)

# 目标网页URL
url = 'https://fgk.chinatax.gov.cn/zcfgk/c100006/listflfg.html'

try:
    # 使用WebDriver访问网页
    driver.get(url)

    # 等待页面JavaScript加载完成
    time.sleep(5)  # 根据实际情况调整等待时间

    # 获取页面源代码
    html = driver.page_source

    # 使用BeautifulSoup解析HTML内容
    soup = BeautifulSoup(html, 'html.parser')

    # 找到特定的div标签
    list_div = soup.find('div', class_='list')

    # 检查是否找到了该div标签
    if list_div:
        # 找到所有的li标签
        li_tags = list_div.find_all('li')

        # 遍历所有的li标签，提取信息
        for li in li_tags:
            # 找到序号所在的p标签（class为'xh'）
            xh_tag = li.find('p', class_='xh')
            xh = xh_tag.text.strip() if xh_tag else ""
            # 找到a标签（链接）获取标题
            a_tag = li.find('a')
            if a_tag:
                title = a_tag.text.strip()
                href = a_tag['href']
                # 构建完整的URL
                full_url = 'https://fgk.chinatax.gov.cn' + href
                # 找到发文字号所在的p标签（class为'fwzh'）
                fwzh_tag = li.find('p', class_='fwzh')
                fwzh = fwzh_tag.text.strip() if fwzh_tag else ""
                # 找到成文日期所在的p标签（class为'cwrq'）
                cwrq_tag = li.find('p', class_='cwrq')
                cwrq = cwrq_tag.text.strip() if cwrq_tag else ""
                # 打印相关信息
                print(f'序号: {xh}')
                print(f'标题: {title}')
                print(f'发文字号: {fwzh}')
                print(f'成文日期: {cwrq}')
                print(f'链接: {full_url}')
                print('---')  # 分隔线，用于区分不同的新闻条目
                # 打开链接
                driver.get(full_url)
                time.sleep(2)  # 等待页面加载
                # 这里可以添加代码来处理或保存页面内容
    else:
        print('政策法规库模块未找到')
except Exception as e:
    print(f'发生错误：{e}')
finally:
    # 关闭WebDriver
    driver.quit()