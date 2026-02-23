import logging
import pymysql
import requests
from bs4 import BeautifulSoup
from selenium.common import TimeoutException, NoSuchElementException
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from urllib.parse import urljoin
from datetime import datetime, timedelta
import time
import re

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# 数据库连接配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '123456',
    'database': 'Policydb',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

# 连接数据库
def db_connect():
    return pymysql.connect(**DB_CONFIG)

# 清空数据库表
def clear_table():
    connection = db_connect()
    if connection:
        try:
            with connection.cursor() as cursor:
                # 假设表名为 policies，你需要根据实际情况修改表名
                sql = "TRUNCATE TABLE policies"
                cursor.execute(sql)
            connection.commit()
            logging.info("数据库表已清空")
        except pymysql.Error as e:
            logging.error(f"清空数据库表时出错：{e}")
        finally:
            connection.close()
# 插入政策到数据库，添加去重逻辑，根据标题和链接判断是否重复
def insert_policy(title, content, source_url, date, website, module):
    connection = db_connect()
    try:
        # 检查日期是否为空字符串，如果是则设置为 None
        date = date if date.strip() else None
        with connection.cursor() as cursor:
            check_sql = "SELECT COUNT(*) FROM policies WHERE title = %s AND source_url = %s"
            cursor.execute(check_sql, (title, source_url))
            count = cursor.fetchone()['COUNT(*)']
            if count == 0:
                sql = "INSERT INTO policies (title, content, source_url, date, website, module) VALUES (%s, %s, %s, %s, %s, %s)"
                cursor.execute(sql, (title, content, source_url, date, website, module))
                connection.commit()
    except Exception as e:
        logging.error(f"Error inserting data: {e}")
    finally:
        connection.close()

# 获取当前日期和前三天的日期
current_date = datetime.now()
three_days_ago = current_date - timedelta(days=3)

# 格式化日期为字符串
current_date_str = current_date.strftime('%Y-%m-%d')
three_days_ago_str = three_days_ago.strftime('%Y-%m-%d')

# 检查日期是否在最近三天内
def is_recent(date_str):
    try:
        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
        return three_days_ago <= date_obj <= current_date
    except ValueError:
        return False

# 示例爬虫函数：fetch_latest_policies
def fetch_latest_policies():
    logging.info("开始运行脚本1: fetch_latest_policies")
    # 设置 URL
    url = 'https://www.gov.cn/zhengce/zuixin/'

    # 发起请求获取网页内容
    response = requests.get(url)
    response.encoding = 'utf-8'

    # 使用 BeautifulSoup 解析网页
    soup = BeautifulSoup(response.text, 'html.parser')

    # 定位到需要爬取的 div（修正后的 CSS 类名）
    news_list = soup.find('div', class_='list list_1 list_2')

    # 检查是否找到新闻列表
    if news_list:
        # 获取所有新闻条目
        news_items = news_list.find_all('li')

        # 遍历并提取信息
        for item in news_items:
            title_tag = item.find('a')
            date_tag = item.find('span', class_='date')

            if title_tag and date_tag:
                # 获取标题
                title = title_tag.get_text(strip=True)

                # 获取链接并转换为绝对路径
                link = title_tag['href']
                absolute_link = urljoin(url, link) if not link.startswith('http') else link
                # 获取发布日期
                date = date_tag.get_text(strip=True)
                if is_recent(date):  # 只处理最近三天的新闻
                    insert_policy(title, '', absolute_link, date, '中华人民共和国中央人民政府', '最新政策')
    else:
        logging.error(f'请求失败，状态码：{response.status_code}')

# 示例爬虫函数：fetch_government_news
def fetch_government_news():
    logging.info("开始运行脚本2: fetch_government_news")
    url = 'https://www.gov.cn/yaowen/'
    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        news_box = soup.find('div', class_='news_box show')
        if news_box:
            policy_list = news_box.find_all('li')
            for policy in policy_list:
                link = policy.find('a')
                if link:
                    policy_title = link.get_text(strip=True)
                    policy_url = urljoin(url, link['href'])
                    publish_date_span = policy.find('span', class_='date')
                    publish_date = publish_date_span.get_text(strip=True) if publish_date_span else '未知成文日期'
                    if is_recent(publish_date):  # 只处理最近三天的新闻
                        insert_policy(policy_title, '', policy_url, publish_date, '中华人民共和国中央人民政府', '要闻')
        else:
            logging.warning('没有找到新闻部分。')
    else:
        logging.error(f'请求失败，状态码：{response.status_code}')

# 示例爬虫函数：fetch_internet_news
def fetch_internet_news():
    logging.info("开始运行脚本3: fetch_internet_news")
    base_url = 'https://www.cac.gov.cn'
    url = 'https://www.cac.gov.cn/yaowen/szyw/A093601index_1.htm'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
    }

    response = requests.get(url, headers=headers)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        news_list = soup.find('div', id='loadingInfoPage')
        if news_list:
            news_items = news_list.find_all('li')
            for news_item in news_items:
                title = news_item.find('a').get_text(strip=True)
                relative_link = news_item.find('a')['href']
                full_link = urljoin(base_url, relative_link)
                date = news_item.find('div', class_='times').get_text(strip=True) if news_item.find('div', class_='times') else '未知日期'
                if is_recent(date):  # 只处理最近三天的新闻
                    insert_policy(title, '', full_link, date, '中华人民共和国互联网信息办公室', '时政要闻')
        else:
            logging.warning('没有找到时政要闻列表。')
    else:
        logging.error(f'请求失败，状态码：{response.status_code}')

# 示例爬虫函数：fetch_transport_news
def jiaotongyunshubu_shizhengyaowen():
    logging.info("开始运行脚本4: fetch_transport_news")
    # 定义基础 URL
    base_url = "https://www.mot.gov.cn/shizhengyaowen/"

    # 构造目标 URL
    url = f"{base_url}index.html"

    # 获取网页内容
    response = requests.get(url)
    response.encoding = 'utf-8'
    html_content = response.text

    # 使用 BeautifulSoup 解析 HTML
    soup = BeautifulSoup(html_content, 'html.parser')

    # 找到新闻列表容器
    news_containers = soup.find_all('div', class_='tab-pane active lb_180625_list')

    # 存储新闻列表
    all_news = []

    for container in news_containers:
        news_items = container.find_all('a', class_='list-group-item')
        for item in news_items:
            title = item.get('title').strip()
            link = item.get('href').strip()
            # 拼接完整的链接
            full_link = urljoin(base_url, link)
            date = item.find('span', class_='badge').text.strip()
            all_news.append({
                '标题': title,
                '链接': full_link,
                '日期': date
            })

    # 打印新闻列表
    for news in all_news:
        if is_recent(news['日期']):  # 只处理最近三天的新闻
                insert_policy(news['标题'], '', news['链接'], news['日期'], '中华人民共和国交通运输部', '时政要闻')


# 示例爬虫函数：RenLi_RenShe
def RenLi_RenShe():
    logging.info("开始运行脚本5: RenLi_RenShe")
    # 网页URL
    url = "https://www.mohrss.gov.cn/SYrlzyhshbzb/dongtaixinwen/buneiyaowen/rsxw/"

    # 发送请求并获取网页内容
    response = requests.get(url)
    response.encoding = "utf-8"
    html_content = response.text

    # 解析HTML内容
    soup = BeautifulSoup(html_content, "html.parser")

    # 定义一个函数，用于提取新闻信息
    def extract_news_info(list_item):
        # 提取标题
        title = list_item.find("a").get_text(strip=True)
        # 提取链接
        href = list_item.find("a")["href"]
        # 转换为绝对路径
        absolute_url = urljoin(url, href) if href.startswith(".") else href
        # 提取发布时间
        time_span = list_item.find("span", class_="organMenuTxtLink")
        publish_time = time_span.get_text(strip=True) if time_span else "发布时间未知"
        return {"标题": title, "链接": absolute_url, "发布时间": publish_time}

    # 提取所有新闻条目
    news_list = soup.find("div", class_="serviceMainListConType")
    news_items = []
    for news_item in news_list.find_all("div", class_="serviceMainListTabCon"):
        try:
            news_info = extract_news_info(news_item)
            news_items.append(news_info)
        except Exception as e:
            print(f"提取新闻条目时发生错误：{e}")

    # 分别输出标题、链接和发布时间
    for index, news in enumerate(news_items, start=1):
        if is_recent(news['发布时间']):  # 只处理最近三天的新闻
                insert_policy(news['标题'], '', news['链接'], news['发布时间'], '中华人民共和国人力资源和社会保障部', '人社新闻')


# 示例爬虫函数：RenLi_ShiZhengYaoWen
def RenLi_ShiZhengYaoWen():
    logging.info("开始运行脚本6: RenLi_ShiZhengYaoWen")
    url = "https://www.mohrss.gov.cn/SYrlzyhshbzb/dongtaixinwen/buneiyaowen/"
    driver = init_edge_driver()
    try:
        page_source = get_page_source(driver, url)
        news_list = parse_news_list(page_source)
        for news in news_list:
            if is_recent(news['time']):  # 只处理最近三天的新闻
                insert_policy(news['title'], '', news['link'], news['time'], '中华人民共和国人力资源和社会保障部', '时政要闻')
    finally:
        driver.quit()

# 初始化Edge浏览器驱动
def init_edge_driver():
    edge_options = Options()
    edge_options.add_argument('--headless')
    return webdriver.Edge(options=edge_options)

# 获取页面源代码
def get_page_source(driver, url):
    driver.get(url)
    time.sleep(5)  # 根据页面实际加载情况调整等待时间
    return driver.page_source

# 解析新闻列表
def parse_news_list(page_source):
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

# 示例爬虫函数：GaiGeWeiYuanHui
def GaiGeWeiYuanHui():
    logging.info("开始运行脚本7: GaiGeWeiYuanHui")
    url = 'https://www.ndrc.gov.cn/xxgk/'
    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        policy_section = soup.find('ul', class_='u-list')
        if policy_section:
            policies = policy_section.find_all('li')
            for policy in policies:
                policy_title = policy.find('a').get_text(strip=True)
                policy_link = policy.find('a')['href']
                policy_date_span = policy.find('span')
                policy_date = policy_date_span.get_text(strip=True) if policy_date_span else "日期未找到"
                if is_recent(policy_date):  # 只处理最近三天的新闻
                    insert_policy(policy_title, '', policy_link, policy_date, '中华人民共和国国家发展和改革委员会', '政策')
        else:
            logging.warning('没有找到政策列表。')
    else:
        logging.error(f'请求失败，状态码：{response.status_code}')

# 示例爬虫函数：JiaoYunBu
def JiaoYunBu():
    logging.info("开始运行脚本8: JiaoYunBu")
    url = 'http://www.moe.gov.cn/was5/web/search?channelid=239993'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
    }

    response = requests.get(url, headers=headers)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        news_list = soup.find('div', class_='scy_lbsj-right-nr').find('ul').find_all('li')
        for news in news_list:
            title = news.find('a').get_text(strip=True)
            link = news.find('a')['href']
            date = news.find('span').get_text(strip=True)
            if is_recent(date):  # 只处理最近三天的新闻
                insert_policy(title, '', link, date, '中华人民共和国教育部', '新闻政策')
    else:
        logging.error(f'请求失败，状态码：{response.status_code}')

# 示例爬虫函数：ShengTaiHuanJinBu
def ShengTaiHuanJinBu():
    logging.info("开始运行脚本9: ShengTaiHuanJinBu")
    base_url = 'https://www.mee.gov.cn'
    target_url = 'https://www.mee.gov.cn/zcwj/gwywj/'

    response = requests.get(target_url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        list_div = soup.find('div', class_='bd mobile_list')
        if list_div:
            list_items = list_div.find('ul').find_all('li')
            for item in list_items:
                date = item.find('span', class_='date').text.strip()
                title_link = item.find('a')
                title = title_link.text.strip()
                relative_link = title_link['href']
                full_link = urljoin(base_url, relative_link)
                if is_recent(date):  # 只处理最近三天的新闻
                    insert_policy(title, '', full_link, date, '中华人民共和国生态环境部', '新闻政策')
        else:
            logging.warning('没有找到指定的div')
    else:
        logging.error(f'请求失败，状态码：{response.status_code}')

# 示例爬虫函数：ZiRanZhiYuanBu
def ZiRanZhiYuanBu():
    logging.info("开始运行脚本10: ZiRanZhiYuanBu")
    # 设置 URL
    url = 'https://gk.mnr.gov.cn/'

    # 发起请求获取网页内容
    response = requests.get(url)
    response.encoding = 'utf-8'

    # 使用 BeautifulSoup 解析网页
    soup = BeautifulSoup(response.text, 'html.parser')

    # 定位到表格容器
    table_container = soup.find('div', class_='table-wrap', id='table-wrap')

    if table_container:
        # 查找表格
        table = table_container.find('table')

        # 查找表格中的所有行
        rows = table.find_all('tr')

        # 遍历表格行并提取数据
        for row in rows:
            # 提取标题和链接
            bt = row.find('td', class_='bt-text')
            if bt:
                title = bt.find('a').text.strip()
                relative_link = bt.find('a')['href']
                # 将相对链接转换为绝对链接
                absolute_link = urljoin(url, relative_link)

                insert_policy(title, '', absolute_link, '', '中华人民共和国自然资源部', '新闻政策')
    else:
        logging.error(f'请求失败，状态码：{response.status_code}')

# 示例爬虫函数：CaiZhengBu
def CaiZhengBu():
    logging.info("开始运行脚本11: CaiZhengBu")
    url = 'http://www.mof.gov.cn/zhengwuxinxi/zhengcefabu/'

    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        policy_sections = soup.find_all('div', class_='xwfb_listerji')
        for policy_section in policy_sections:
            policy_lists = policy_section.find_all('ul', class_='xwfb_listbox')
            for policy_list in policy_lists:
                policies = policy_list.find_all('li')
                for policy in policies:
                    policy_title = policy.find('a').get_text(strip=True)
                    policy_link = policy.find('a')['href']
                    policy_date = policy.find('span').get_text(strip=True)
                    if is_recent(policy_date):  # 只处理最近三天的新闻
                        insert_policy(policy_title, '', policy_link, policy_date, '中华人民共和国财政部', '新闻政策')
    else:
        logging.error(f'请求失败，状态码：{response.status_code}')

# 示例爬虫函数：ShangWuBu
def ShangWuBu():
    logging.info("开始运行脚本12: ShangWuBu")
    base_url = 'https://www.mofcom.gov.cn'
    url = 'https://www.mofcom.gov.cn/zcfb/index.html'

    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        policy_list = soup.find('ul', class_='policy-list f-mt20')
        if policy_list:
            policies = policy_list.find_all('li')
            for policy in policies:
                policy_title = policy.find('a').get_text(strip=True)
                policy_link = policy.find('a')['href']
                policy_date = policy.find('span').get_text(strip=True)
                full_policy_link = urljoin(base_url, policy_link)
                if is_recent(policy_date):  # 只处理最近三天的新闻
                    insert_policy(policy_title, '', full_policy_link, policy_date, '中华人民共和国商务部', '新闻政策')
        else:
            logging.warning('没有找到政策列表。')
    else:
        logging.error(f'请求失败，状态码：{response.status_code}')

# 示例爬虫函数：RenLiZiYuanBu_DiQuDongTai
def RenLiZiYuanBu_DiQuDongTai():
    logging.info("开始运行脚本13: RenLiZiYuanBu_DiQuDongTai")
    # 设置目标 URL
    url = 'https://www.mohrss.gov.cn/SYrlzyhshbzb/dongtaixinwen/dfdt/'

    # 发起请求获取网页内容
    response = requests.get(url)
    response.encoding = 'utf-8'

    # 使用 BeautifulSoup 解析网页
    soup = BeautifulSoup(response.text, 'html.parser')

    # 定位到新闻条目容器
    news_container = soup.find('div', class_='serviceMainListConType')

    # 获取所有新闻条目
    news_items = news_container.find_all('div', class_='serviceMainListTabCon')

    # 遍历并提取信息
    for item in news_items:
        # 提取标题
        title_tag = item.find('a')
        title = title_tag.get_text(strip=True) if title_tag else '未知标题'

        # 提取链接
        link = urljoin(url, title_tag['href']) if title_tag else '未知链接'

        # 提取发布日期
        date_tag = item.find('span', class_='organMenuTxtLink')
        date = date_tag.get_text(strip=True) if date_tag else '未知日期'

        if is_recent(date):  # 只处理最近三天的新闻
            insert_policy(title, '', link, date, '中华人民共和国人力资源和社会保障部', '地放动态')

# 示例爬虫函数：RenMingYinHang_zcjd_djzw
def RenMingYinHang_zcjd_djzw():
    logging.info("开始运行脚本14: RenMingYinHang_zcjd_djzw")
    url = 'http://www.pbc.gov.cn/rmyh/3963412/3963426/index.html'

    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        div_content = soup.find('div', {'style': 'height:480px'})
        if div_content:
            tables = div_content.find_all('table')
            for table in tables:
                links = table.find_all('a')
                for link in links:
                    time_tag = link.find_next('span', class_='hui12')
                    if time_tag:
                        insert_policy(link.text.strip(), '', link['href'], time_tag.text.strip(), '中国人民银行', '政策解读_答记者问')
    else:
        logging.error(f'Failed to retrieve the webpage, status code: {response.status_code}')

# 示例爬虫函数：RenMingYinHang_ShiZhengYaoWen
def RenMingYinHang_ShiZhengYaoWen():
    logging.info("开始运行脚本15: RenMingYinHang_ShiZhengYaoWen")
    url = 'http://www.pbc.gov.cn/goutongjiaoliu/113456/2164857/index.html'

    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        div_content = soup.find('div', {'style': 'height:480px'})
        if div_content:
            tables = div_content.find_all('table')
            for table in tables:
                links = table.find_all('a')
                for link in links:
                    time_tag = link.find_next('span', class_='hui12')
                    if time_tag:
                        insert_policy(link.text.strip(), '', link['href'], time_tag.text.strip(), '中国人民银行', '时政要闻')
    else:
        logging.error(f'Failed to retrieve the webpage, status code: {response.status_code}')

# 示例爬虫函数：RenMingYinHang_ZuiXinDongTai
def RenMingYinHang_ZuiXinDongTai():
    logging.info("开始运行脚本16: RenMingYinHang_ZuiXinDongTai")
    url = 'http://www.pbc.gov.cn/'

    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        hang_ld_div = soup.find('div', {'class': 'hangld'})
        if hang_ld_div:
            tables = hang_ld_div.find_all('table')
            for table in tables:
                links = table.find_all('a')
                for link in links:
                    title = link.text.strip()
                    href = link['href']
                    insert_policy(title, '', urljoin(url, href), '', '中国人民银行', '最新动态')
    else:
        logging.error(f'Failed to retrieve the webpage, status code: {response.status_code}')

# 示例爬虫函数：DianZiZhengWuWang_GuoNeiXinWen
def DianZiZhengWuWang_GuoNeiXinWen():
    logging.info("开始运行脚本17: DianZiZhengWuWang_GuoNeiXinWen")
    url = 'http://www.e-gov.org.cn/cat-2.html'

    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        search_list_div = soup.find('div', id='search_list')
        if search_list_div:
            tables = search_list_div.find_all('table')
            for table in tables:
                tr_tags = table.find_all('tr')
                for tr in tr_tags:
                    td_tags = tr.find_all('td')
                    for i, td in enumerate(td_tags):
                        if i % 2 == 0:
                            a_tag = td.find('a')
                            if a_tag:
                                title = a_tag.text.strip()
                                href = a_tag['href']
                                date_tag = td_tags[i + 1] if (i + 1) < len(td_tags) else None
                                date = date_tag.text.strip() if date_tag else ''
                                if is_recent(date):
                                    insert_policy(title, '', urljoin(url, href), date, '中国电子政务网', '国内新闻')
    else:
        logging.error(f'Failed to retrieve the webpage, status code: {response.status_code}')

# 示例爬虫函数：DianZiZhengWuWang_zcfg
def DianZiZhengWuWang_zcfg():
    logging.info("开始运行脚本18: DianZiZhengWuWang_zcfg")
    url = 'http://www.e-gov.org.cn/cat-6.html'

    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        search_list_div = soup.find('div', id='search_list')
        if search_list_div:
            tables = search_list_div.find_all('table')
            for table in tables:
                tr_tags = table.find_all('tr')
                for tr in tr_tags:
                    td_tags = tr.find_all('td')
                    for i in range(0, len(td_tags), 2):
                        title_link_td = td_tags[i]
                        date_td = td_tags[i + 1] if (i + 1) < len(td_tags) else None
                        a_tag = title_link_td.find('a')
                        if a_tag:
                            title = a_tag.text.strip()
                            href = a_tag['href']
                            date = date_td.text.strip() if date_td else '日期未找到'
                            if is_recent(date):
                                insert_policy(title, '', urljoin(url, href), date, '中国电子政务网', '政策法规')
    else:
        logging.error(f'Failed to retrieve the webpage, status code: {response.status_code}')

# 示例爬虫函数：DianZiZhengWuWang_hangyexinwen
def DianZiZhengWuWang_hangyexinwen():
    logging.info("开始运行脚本19: DianZiZhengWuWang_hangyexinwen")
    url = 'http://www.e-gov.org.cn/cat-470.html'

    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        search_list_div = soup.find('div', id='search_list')
        if search_list_div:
            tables = search_list_div.find_all('table')
            for table in tables:
                tr_tags = table.find_all('tr')
                for tr in tr_tags:
                    td_tags = tr.find_all('td')
                    for i, td in enumerate(td_tags):
                        if i == 0:
                            a_tag = td.find('a')
                            if a_tag:
                                title = a_tag.text.strip()
                                href = a_tag['href']
                                date_tag = td_tags[1] if len(td_tags) > 1 else None
                                date = date_tag.text.strip() if date_tag else ''
                                if is_recent(date):
                                    insert_policy(title, '', urljoin(url, href), date, '中国电子政务网', '行业新闻')
    else:
        logging.error(f'Failed to retrieve the webpage, status code: {response.status_code}')

# 示例爬虫函数：DianZiZhengWuWang_yaowen
def DianZiZhengWuWang_yaowen():
    logging.info("开始运行脚本20: DianZiZhengWuWang_yaowen")
    url = 'http://www.e-gov.org.cn/cat-1.html'

    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        search_list_div = soup.find('div', id='search_list')
        if search_list_div:
            tables = search_list_div.find_all('table')
            for table in tables:
                tr_tags = table.find_all('tr')
                for tr in tr_tags:
                    td_tags = tr.find_all('td')
                    for i in range(0, len(td_tags), 2):
                        title_link_td = td_tags[i]
                        date_td = td_tags[i + 1] if (i + 1) < len(td_tags) else None
                        a_tag = title_link_td.find('a')
                        if a_tag:
                            title = a_tag.text.strip()
                            href = a_tag['href']
                            date = date_td.text.strip() if date_td else '日期未找到'
                            if is_recent(date):
                                insert_policy(title, '', urljoin(url, href), date, '中国电子政务网', '要闻')
    else:
        logging.error(f'Failed to retrieve the webpage, status code: {response.status_code}')

# 示例爬虫函数：DianZiZhengWuWang_guojixingwen
def DianZiZhengWuWang_guojixingwen():
    logging.info("开始运行脚本21: DianZiZhengWuWang_guojixingwen")
    url = 'http://www.e-gov.org.cn/cat-6.html'

    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        search_list_div = soup.find('div', id='search_list')
        if search_list_div:
            tables = search_list_div.find_all('table')
            for table in tables:
                tr_tags = table.find_all('tr')
                for tr in tr_tags:
                    td_tags = tr.find_all('td')
                    for i in range(0, len(td_tags), 2):
                        title_link_td = td_tags[i]
                        date_td = td_tags[i + 1] if (i + 1) < len(td_tags) else None
                        a_tag = title_link_td.find('a')
                        if a_tag:
                            title = a_tag.text.strip()
                            href = a_tag['href']
                            date = date_td.text.strip() if date_td else '日期未找到'
                            if is_recent(date):
                                insert_policy(title, '', urljoin(url, href), date, '中国电子政务网', '国际新闻')
    else:
        logging.error(f'Failed to retrieve the webpage, status code: {response.status_code}')

# 示例爬虫函数：JianDuGuanLiWeiYuanHui_XingWenFaBu
def JianDuGuanLiWeiYuanHui_XingWenFaBu():
    logging.info("开始运行脚本22: JianDuGuanLiWeiYuanHui_XingWenFaBu")
    url = 'http://www.csrc.gov.cn/csrc/c100027/common_list.shtml'

    response = requests.get(url)
    response.encoding = 'utf-8'

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        news_list = soup.find('ul', class_='list')
        if news_list:
            news_items = news_list.find_all('li')
            for news_item in news_items:
                news_title = news_item.find('a').get_text(strip=True)
                news_link = news_item.find('a')['href']
                news_date = news_item.find('span', class_='date').get_text(strip=True)
                if is_recent(news_date):
                    insert_policy(news_title, '', news_link, news_date, '中国证券监督管理委员会', '新闻发布')
        else:
            logging.warning('没有找到新闻列表。')
    else:
        logging.error(f'请求失败，状态码：{response.status_code}')

# 示例爬虫函数：JianDuGuanLiWeiYuanHui_zhengjuanhuiyaowen
def JianDuGuanLiWeiYuanHui_zhengjuanhuiyaowen():
    logging.info("开始运行脚本23: JianDuGuanLiWeiYuanHui_zhengjuanhuiyaowen")
    url = 'http://www.csrc.gov.cn/csrc/c100028/common_xq_list.shtml'

    def scrape_news_with_selenium(url):
        service = Service(EdgeChromiumDriverManager().install())
        driver = webdriver.Edge(service=service)
        try:
            driver.get(url)
            time.sleep(5)
            news_items = driver.find_elements(By.CSS_SELECTOR, 'ul.list li')
            for news_item in news_items:
                news_title = news_item.find_element(By.TAG_NAME, 'a').text
                news_link = news_item.find_element(By.TAG_NAME, 'a').get_attribute('href')
                news_date = news_item.find_element(By.CLASS_NAME, 'date').text
                if is_recent(news_date):
                    insert_policy(news_title, '', news_link, news_date, '中国证券监督管理委员会', '证券会要闻')
        except Exception as e:
            logging.error(f"爬取过程中发生错误: {e}")
        finally:
            driver.quit()

    scrape_news_with_selenium(url)

# 示例爬虫函数：JianDuGuanLiWeiYuanHui_xiaqujianguandongtai
def JianDuGuanLiWeiYuanHui_xiaqujianguandongtai():
    logging.info("开始运行脚本24: JianDuGuanLiWeiYuanHui_xiaqujianguandongtai")
    url = 'http://www.csrc.gov.cn/csrc/c100030/common_xq_list.shtml'

    def scrape_dynamic_content_with_selenium(url):
        service = Service(EdgeChromiumDriverManager().install())
        driver = webdriver.Edge(service=service)
        try:
            driver.get(url)
            time.sleep(5)
            news_list = driver.find_element(By.CSS_SELECTOR, 'ul.list')
            news_items = news_list.find_elements(By.TAG_NAME, 'li')
            for news_item in news_items:
                jurisdiction = news_item.find_element(By.TAG_NAME, 'span').text
                news_title = news_item.find_element(By.TAG_NAME, 'a').text
                news_link = news_item.find_element(By.TAG_NAME, 'a').get_attribute('href')
                news_date = news_item.find_element(By.CLASS_NAME, 'date').text
                if is_recent(news_date):
                    insert_policy(news_title, jurisdiction, news_link, news_date, '中国证券监督管理委员会', '辖区监管动态')
        except Exception as e:
            logging.error(f"爬取过程中发生错误: {e}")
        finally:
            driver.quit()

    scrape_dynamic_content_with_selenium(url)

# 示例爬虫函数：NenYuanGuanLiJu
def NenYuanGuanLiJu():
    logging.info("开始运行脚本25: NenYuanGuanLiJu")
    url = 'https://www.nea.gov.cn/policy/zxwj.htm'

    def scrape_nea_files_with_selenium(url):
        service = Service(EdgeChromiumDriverManager().install())
        driver = webdriver.Edge(service=service)
        try:
            driver.get(url)
            time.sleep(5)
            file_list_ul = driver.find_element(By.CSS_SELECTOR, 'div.content ul#showData0')
            if file_list_ul:
                for li in file_list_ul.find_elements(By.TAG_NAME, 'li'):
                    file_link = li.find_element(By.TAG_NAME, 'a').get_attribute('href')
                    file_name = li.find_element(By.TAG_NAME, 'a').text
                    publish_date = li.find_element(By.CLASS_NAME, 'sj').text
                    if is_recent(publish_date):
                        insert_policy(file_name, '', file_link, publish_date, '中国能源局', '最新文件')
            else:
                logging.warning('没有找到文件列表ul')
        except Exception as e:
            logging.error(f'在爬取过程中发生错误: {e}')
        finally:
            driver.quit()

    scrape_nea_files_with_selenium(url)

# 示例爬虫函数：NenYuanGuanLiJu_yaowen
def NenYuanGuanLiJu_yaowen():
    logging.info("开始运行脚本26: NenYuanGuanLiJu_yaowen")
    url = 'https://www.nea.gov.cn/xwzx/nyyw.htm'

    def scrape_nea_news_with_selenium(url):
        service = Service(EdgeChromiumDriverManager().install())
        driver = webdriver.Edge(service=service)
        try:
            driver.get(url)
            time.sleep(5)
            news_list_ul = driver.find_element(By.CSS_SELECTOR, 'div.box01 ul#showData0')
            if news_list_ul:
                for li in news_list_ul.find_elements(By.TAG_NAME, 'li'):
                    title = li.find_element(By.TAG_NAME, 'a').text
                    link = li.find_element(By.TAG_NAME, 'a').get_attribute('href')
                    date = li.find_element(By.CLASS_NAME, 'sj').text
                    if is_recent(date):
                        insert_policy(title, '', link, date, '中国能源局', '要闻')
            else:
                logging.warning('没有找到新闻列表ul')
        except Exception as e:
            logging.error(f'在爬取过程中发生错误: {e}')
        finally:
            driver.quit()

    scrape_nea_news_with_selenium(url)

# 示例爬虫函数：GongXingBu
def GongXingBu():
    logging.info("开始运行脚本27: GongXingBu")

    # 设置Edge浏览器驱动路径
    edge_driver_path = r"C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe"  # 替换为你的Edge驱动路径

    # 初始化Edge浏览器
    service = Service(edge_driver_path)
    driver = webdriver.Edge(service=service)

    # 打开目标网页
    driver.get("https://www.miit.gov.cn/search/zcwjk.html?websiteid=110000000000000&pg=&p=&tpl=14&category=183&q=")

    # 等待页面加载完成
    time.sleep(3)

    # 找到页面中的所有政策文件列表项
    try:
        # 等待页面元素加载完成
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "jcse-result-box"))
        )

        # 获取所有政策文件列表项
        policy_items = driver.find_elements(By.CLASS_NAME, "jcse-result-box")

        # 遍历每个政策文件列表项
        for item in policy_items:
            # 获取标题和链接
            title_element = item.find_element(By.CLASS_NAME, "search-list-t")
            title = title_element.text
            link = title_element.find_element(By.TAG_NAME, "a").get_attribute("href")

            # 获取摘要
            summary = item.find_element(By.CLASS_NAME, "search-list-mt").text

            # 获取详细信息
            details = item.find_element(By.CLASS_NAME, "search-list-mb").text

            # 获取发布时间
            time_element = item.find_element(By.CLASS_NAME, "search-list-b").find_elements(By.TAG_NAME, "span")[1]
            publish_time = time_element.text


            if is_recent(publish_time):
                insert_policy(title, '', link,publish_time, '工信部', '政策文件')

    except Exception as e:
        print("发生错误:", e)

    finally:
        # 关闭浏览器
        driver.quit()

# 示例爬虫函数：ShuiWuZongJu_zcfzk
def ShuiWuZongJu_zcfzk():
    logging.info("开始运行脚本28: ShuiWuZongJu_zcfzk")
    url = 'https://fgk.chinatax.gov.cn/zcfgk/c100006/listflfg.html'

    service = Service(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service)
    try:
        driver.get(url)
        time.sleep(5)
        html = driver.page_source
        soup = BeautifulSoup(html, 'html.parser')
        list_div = soup.find('div', class_='list')
        if list_div:
            li_tags = list_div.find_all('li')
            for li in li_tags:
                xh_tag = li.find('p', class_='xh')
                xh = xh_tag.text.strip() if xh_tag else ""
                a_tag = li.find('a')
                if a_tag:
                    title = a_tag.text.strip()
                    href = a_tag['href']
                    full_url = urljoin('https://fgk.chinatax.gov.cn', href)
                    fwzh_tag = li.find('p', class_='fwzh')
                    fwzh = fwzh_tag.text.strip() if fwzh_tag else ""
                    cwrq_tag = li.find('p', class_='cwrq')
                    cwrq = cwrq_tag.text.strip() if cwrq_tag else ""
                    if is_recent(cwrq):
                        insert_policy(title, '', full_url, cwrq, '国家税务总局', '政策法规库')
        else:
            logging.warning('政策法规库模块未找到')
    except Exception as e:
        logging.error(f'发生错误：{e}')
    finally:
        driver.quit()

# 示例爬虫函数：GuojiaJRJDGLZJ
def GuojiaJRJDGLZJ():
    logging.info("开始运行脚本29: GuojiaJRJDGLZJ")

    # 设置Edge浏览器驱动路径
    edge_driver_path = r"C:\Users\86182\.cache\selenium\msedgedriver\win64\133.0.3065.59\msedgedriver.exe"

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

                    # 将日期格式从 "YYYY年MM月DD日" 转换为 "YYYY-MM-DD"
                    effective_date = datetime.strptime(effective_date, "%Y年%m月%d日").strftime("%Y-%m-%d")
                else:
                    effective_date = "未找到有效日期"


                insert_policy(title, publish_time, link, effective_date, '国家金融监管总局', '最新政策')



            except TimeoutException:
                print("未找到标题元素，跳过当前项")
            except NoSuchElementException:
                print("未找到子元素，跳过当前项")

    except Exception as e:
        print("发生错误:", e)

    finally:
        # 关闭浏览器
        driver.quit()


def jiaotongyunshubu_jiaotyaowen():
    logging.info("开始运行脚本30")
    # 定义基础 URL
    base_url = "https://www.mot.gov.cn/jiaotongyaowen/"

    # 构造目标 URL
    url = f"{base_url}index.html"

    # 获取网页内容
    response = requests.get(url)
    response.encoding = 'utf-8'
    html_content = response.text

    # 使用 BeautifulSoup 解析 HTML
    soup = BeautifulSoup(html_content, 'html.parser')

    # 找到新闻列表容器
    news_containers = soup.find_all('div', class_='tab-pane active lb_180625_list')

    # 存储新闻列表
    all_news = []

    for container in news_containers:
        news_items = container.find_all('a', class_='list-group-item')
        for item in news_items:
            title = item.get('title').strip()
            link = item.get('href').strip()
            # 拼接完整的链接
            full_link = urljoin(base_url, link)
            date = item.find('span', class_='badge').text.strip()
            all_news.append({
                '标题': title,
                '链接': full_link,
                '日期': date
            })

    # 打印新闻列表
    for news in all_news:
        if is_recent(news['日期']):
             insert_policy(news['标题'], '', news['链接'], news['日期'], '中华人民共和国交通运输部', '交通要闻')


def main():
    # 清空数据库表
    clear_table()
    # 主函数：调用所有爬虫函数
    fetch_latest_policies()
    fetch_government_news()
    fetch_internet_news()
    jiaotongyunshubu_shizhengyaowen()
    RenLi_RenShe()
    RenLi_ShiZhengYaoWen()
    RenLiZiYuanBu_DiQuDongTai()
    GaiGeWeiYuanHui()
    JiaoYunBu()
    ShengTaiHuanJinBu()
    ZiRanZhiYuanBu()
    CaiZhengBu()
    ShangWuBu()
    RenMingYinHang_zcjd_djzw()
    RenMingYinHang_ShiZhengYaoWen()
    RenMingYinHang_ZuiXinDongTai()
    DianZiZhengWuWang_GuoNeiXinWen()
    DianZiZhengWuWang_zcfg()
    DianZiZhengWuWang_hangyexinwen()
    DianZiZhengWuWang_yaowen()
    DianZiZhengWuWang_guojixingwen()
    JianDuGuanLiWeiYuanHui_XingWenFaBu()
    JianDuGuanLiWeiYuanHui_zhengjuanhuiyaowen()
    JianDuGuanLiWeiYuanHui_xiaqujianguandongtai()
    NenYuanGuanLiJu()
    NenYuanGuanLiJu_yaowen()
    ShuiWuZongJu_zcfzk()
    GongXingBu()
    GuojiaJRJDGLZJ()
    jiaotongyunshubu_jiaotyaowen()
# 执行主函数
if __name__ == '__main__':
    main()