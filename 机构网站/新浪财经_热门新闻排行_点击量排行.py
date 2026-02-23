import requests
from bs4 import BeautifulSoup
import json

# 爬取页面内容
url = "https://finance.sina.com.cn/topnews/#2"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.159 Safari/537.36"
}

# 获取页面HTML
response = requests.get(url, headers=headers)
html = response.text

# 使用BeautifulSoup解析HTML
soup = BeautifulSoup(html, "html.parser")

# 爬取新闻列表
news_data = []
table = soup.find("table", {"cellspacing": "0"})
if table:
    rows = table.find_all("tr")[1:]  # 跳过表头行
    for row in rows:
        columns = row.find_all("td")
        if len(columns) >= 5:
            news = {
                "title": columns[1].get_text(strip=True),
                "url": columns[1].find("a")["href"],
                "media": columns[2].get_text(strip=True),
                "time": columns[3].get_text(strip=True),
                "comment_url": columns[4].find("a")["href"]
            }
            news_data.append(news)

# 打印新闻数据
for news in news_data:
    print("新浪财经_热门新闻排行_点击量排行")
    print(f"标题: {news['title']}")
    print(f"链接: {news['url']}")
    print(f"媒体: {news['media']}")
    print(f"时间: {news['time']}")
    print(f"评论链接: {news['comment_url']}")
    print("-" * 80)


# 解析热门评论
def fetch_comments(comment_url):
    comment_response = requests.get(comment_url, headers=headers)
    comment_html = comment_response.text
    comment_soup = BeautifulSoup(comment_html, "html.parser")

    # 找到评论内容
    comments = []
    comment_list = comment_soup.find_all("div", {"comment-type": "item"})
    for comment in comment_list:
        user_name = comment.find("a", {"target": "_blank"}).text.strip()
        comment_text = comment.find("div", {"class": "txt"}).text.strip()
        comment_likes = comment.find("em", {"comment-type": "voteNum"}).text.strip()

        comments.append({
            "user_name": user_name,
            "comment_text": comment_text,
            "likes": comment_likes
        })

    return comments


# 获取每篇新闻的热门评论
for news in news_data:
    print(f"评论: {news['comment_url']}")
    comments = fetch_comments(news["comment_url"])
    for comment in comments:
        print(f"用户: {comment['user_name']}")
        print(f"评论内容: {comment['comment_text']}")
        print(f"点赞数: {comment['likes']}")
        print("-" * 80)

