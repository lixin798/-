import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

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
    print(f"\n新闻 {index}:")
    print(f"标题: {news['标题']}")
    print(f"链接: {news['链接']}")
    print(f"发布时间: {news['发布时间']}")
    print("---")