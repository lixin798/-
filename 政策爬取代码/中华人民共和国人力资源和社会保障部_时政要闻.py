from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
import time
from bs4 import BeautifulSoup

# 目标网址
url = "https://www.mohrss.gov.cn/SYrlzyhshbzb/dongtaixinwen/buneiyaowen/"


def init_edge_driver():
    """
    初始化Edge浏览器驱动，配置为无界面模式（可按需取消无界面模式）
    :return: 返回配置好的Edge浏览器驱动对象
    """
    edge_options = Options()
    edge_options.add_argument('--headless')
    return webdriver.Edge(options=edge_options)


def get_page_source(driver, url):
    """
    使用浏览器驱动打开指定网址，并等待页面动态内容加载完成后，获取页面源代码
    :param driver: Edge浏览器驱动对象
    :param url: 要访问的网址
    :return: 返回页面源代码
    """
    driver.get(url)
    # 根据页面实际加载情况调整等待时间，这里等待5秒，可按需修改
    time.sleep(5)
    return driver.page_source


def parse_news_list(page_source):
    """
    使用BeautifulSoup解析页面源代码，提取新闻列表中的新闻标题、链接、发布时间信息
    :param page_source: 页面源代码
    :return: 返回包含新闻信息的列表，每个元素是一个字典，包含标题、链接、时间字段
    """
    soup = BeautifulSoup(page_source, 'html.parser')
    news_items = soup.find_all('div', class_='serviceMainListTabCon')
    news_list = []
    for item in news_items:
        title = item.find('span', class_='serviceMainListTxtLink').a.text
        link = item.find('span', class_='serviceMainListTxtLink').a['href']
        full_link = "https://www.mohrss.gov.cn" + link if not link.startswith("https") else link
        time = item.find('div', class_='organGeneralNewListTxtConTime_a').span.text
        news_list.append({
            "title": title,
            "link": full_link,
            "time": time
        })
    return news_list


def click_and_get_detail(driver, news):
    """
    模拟点击新闻链接，进入对应详情页面，使用WebDriverWait等待链接元素可点击后再操作，
    等待页面加载完成后获取详情页面标题（可在此函数内进一步扩展对详情页面内容的提取操作）
    :param driver: Edge浏览器驱动对象
    :param news: 包含新闻信息的字典，至少包含'link'字段
    :return: 返回详情页面标题
    """
    driver.get(news['link'])
    try:
        # 等待链接对应的元素可点击，最长等待10秒（可根据实际情况调整时间）
        element = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.TAG_NAME, 'a'))
        )
        element.click()
    except:
        print(f"链接 {news['link']} 未能成功点击，可能存在问题")
    # 根据详情页面实际加载情况调整等待时间，这里等待3秒，可按需修改
    time.sleep(3)
    page_source = driver.page_source
    soup = BeautifulSoup(page_source, 'html.parser')
    return soup.find('title').text


if __name__ == "__main__":
    # 初始化Edge浏览器驱动
    driver = init_edge_driver()
    try:
        # 获取页面源代码
        page_source = get_page_source(driver, url)
        # 解析新闻列表，获取新闻信息列表
        news_list = parse_news_list(page_source)
        for news in news_list:
            print('中华人民共和国人力资源和社会保障部_时政要闻:')
            print(f"标题: {news['title']}")
            print(f"链接: {news['link']}")
            print(f"时间: {news['time']}")
            # 模拟点击新闻链接并获取对应详情页面标题
            # detail_title = click_and_get_detail(driver, news)
            # print(f"对应新闻页面标题: {detail_title}")
            # print("-" * 50)
    finally:
        # 关闭浏览器驱动
        driver.quit()