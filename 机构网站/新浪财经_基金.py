import requests
from bs4 import BeautifulSoup
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# 目标网页基础 URL
base_url = "https://finance.sina.com.cn"
start_url = f"{base_url}/roll/index.d.html?cid=56907&page=1"

# 发送 HTTP 请求并解析 HTML 内容
def fetch_page(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # 检查请求是否成功
        return BeautifulSoup(response.content, 'html.parser')
    except requests.RequestException as e:
        logging.error(f"请求失败：{e}")
        return None

# 提取新闻数据
def extract_news(soup):
    news_list = []
    news_items = soup.select("ul.list_009 li")
    for item in news_items:
        title = item.find('a').text.strip() if item.find('a') else "无标题"
        link = item.find('a')['href'] if item.find('a') else "无链接"
        time = item.find('span').text.strip() if item.find('span') else "无时间"
        news_list.append({
            "标题": title,
            "链接": link,
            "发布时间": time
        })
    return news_list

# 主函数
def main():
    logging.info("开始爬取数据...")
    soup = fetch_page(start_url)
    if not soup:
        logging.error("无法获取网页内容，请检查链接的合法性或网络连接。")
        return

    news_list = extract_news(soup)
    for news in news_list:
        print("新浪财经_基金:")
        print(f"标题: {news['标题']}")
        print(f"链接: {news['链接']}")
        print(f"发布时间: {news['发布时间']}")
        print("-" * 50)

    logging.info("数据提取完成！")

if __name__ == "__main__":
    main()