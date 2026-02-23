import requests
from bs4 import BeautifulSoup

# 目标 URL
base_url = "https://finance.sina.com.cn/roll/index.d.html?cid=56588"

# 请求头（模拟浏览器访问）
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
}

# 发送请求
response = requests.get(base_url, headers=headers)
response.encoding = response.apparent_encoding  # 确保编码正确

# 解析 HTML
soup = BeautifulSoup(response.text, "html.parser")

# 定位新闻列表
news_list = soup.find("ul", class_="list_009", id="listcontent")
if not news_list:
    print("未找到新闻列表，请检查页面结构是否发生变化！")
else:
    # 提取新闻数据
    for item in news_list.find_all("li"):
        link = item.find("a")
        if link:
            title = link.get_text(strip=True)
            href = link.get("href")
            time = item.find("span").get_text(strip=True) if item.find("span") else "未知时间"
            print("新浪财经_个股点评:")
            print(f"标题: {title}\n链接: {href}\n发布时间: {time}\n")