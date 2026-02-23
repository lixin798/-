import requests
from bs4 import BeautifulSoup

# 设置目标URL
url = "https://finance.sina.com.cn/"

# 发送HTTP请求获取页面内容
response = requests.get(url)
response.encoding = 'utf-8'  # 设置编码方式为utf-8

# 如果响应成功，解析页面内容
if response.status_code == 200:
    # 解析页面
    soup = BeautifulSoup(response.text, 'html.parser')

    # 查找需要的内容（在页面中搜索所有的新闻标题及链接）
    headlines = []

    # 查找所有包含新闻标题的标签
    for headline in soup.find_all('h3', {'data-client': 'headline'}):
        title_tag = headline.find('a')
        if title_tag:
            title = title_tag.get_text()  # 提取新闻标题
            link = title_tag['href']  # 提取新闻链接
            headlines.append({'title': title, 'link': link})

    # 查找包含更多新闻链接的部分
    additional_links = []
    for ul_tag in soup.find_all('ul', {'class': 'm-list'}):
        for li_tag in ul_tag.find_all('li'):
            a_tag = li_tag.find('a')
            if a_tag:
                title = a_tag.get_text()
                link = a_tag['href']
                additional_links.append({'title': title, 'link': link})

    # 打印爬取到的新闻
    print("===== 新浪财经_主要新闻标题 =====")
    for headline in headlines:
        print("新浪财经_主要新闻:")
        print(f"标题: {headline['title']}\n链接: {headline['link']}\n")

    print("\n===== 新浪财经_更多新闻链接 =====")
    for additional in additional_links:
        print("新浪财经_更多新闻:")
        print(f"标题: {additional['title']}\n链接: {additional['link']}\n")
else:
    print(f"请求失败，状态码: {response.status_code}")
