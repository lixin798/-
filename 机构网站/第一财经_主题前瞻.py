from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

# 设置Edge WebDriver
options = webdriver.EdgeOptions()
# 可以根据需要添加一些选项，例如无头模式
# options.add_argument("--headless")

driver = webdriver.Edge(options=options)

# 目标网页URL
url = 'https://www.yicai.com/feed/1148'

# 打开目标网页
driver.get(url)

# 等待动态内容加载完成
try:
    # 等待某个元素加载完成，假设有一个特定的元素在内容加载完成后出现
    element = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, 'newslist'))
    )
    # 获取页面源代码
    page_source = driver.page_source
    # 使用BeautifulSoup解析页面内容
    soup = BeautifulSoup(page_source, 'html.parser')

    # 提取新闻列表
    news_list = soup.find('div', id='newslist')
    if news_list:
        # 提取新闻项
        news_items = news_list.find_all('a', class_='f-db')
        for item in news_items:
            link = item['href']
            if not link.startswith('http'):
                link = 'https://www.yicai.com' + link

            title = item.find('h2').text.strip()
            content = item.find('p').text.strip()

            hotnum_tag = item.find('span', class_='news_hot')
            hotnum = hotnum_tag.text.strip() if hotnum_tag else '未找到热度'

            time_tag = item.find('div', class_='rightspan').find_all('span')[-1]
            time = time_tag.text.strip() if time_tag else '未找到时间'
            print("第一财经_主题前瞻:")
            print(f'标题: {title}')
            print(f'内容: {content}')
            print(f'热度: {hotnum}')
            print(f'时间: {time}')
            print(f'链接: {link}')
            print('---')
    else:
        print('未找到新闻列表')
finally:
    # 关闭浏览器
    driver.quit()