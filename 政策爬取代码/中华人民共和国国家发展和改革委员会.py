import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 网页URL
url = "https://www.ndrc.gov.cn/xxgk/jd/jd/index.html"

# 发送请求并获取网页内容
response = requests.get(url)
response.encoding = "utf-8"
html_content = response.text

# 解析HTML内容
soup = BeautifulSoup(html_content, "html.parser")



# 遍历每个政策条目
for li in soup.select("div.list ul.u-list li"):
    # 提取标题
    title = li.a.get_text(strip=True)
    # 提取链接
    href = li.a["href"]
    absolute_url = urljoin(url, href)  # 转换为绝对链接
    # 提取发布时间
    publish_time_span = li.find("span")  # 使用find方法查找span标签
    publish_time = publish_time_span.get_text(strip=True) if publish_time_span else "发布时间未知"
    # 提取相关政策
    popbox = li.find("div", class_="popbox")
    related_policies = []
    if popbox:
        for policy_li in popbox.find_all("li"):
            policy_title = policy_li.a.get_text(strip=True)
            policy_href = policy_li.a["href"]
            policy_absolute_url = urljoin(url, policy_href)
            related_policies.append(f"- [{policy_title}]({policy_absolute_url})")

    # 打印政策信息
    print('次标题:',title)
    print('链接:',absolute_url)
    print('时间:',publish_time)
    print('标题:',related_policies)

print("爬取完成！")