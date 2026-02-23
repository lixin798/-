import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine, text

# 数据库配置
DB_CONFIG = {
    "host": "localhost",
    "user": "lanzong",
    "password": "123456",
    "database": "Policydb",
    "charset": "utf8mb4"
}

# 设置支持中文的字体
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei']  # 设置中文支持字体为黑体
matplotlib.rcParams['axes.unicode_minus'] = False  # 正确显示负号

# 数据库连接函数
def connect_db():
    return create_engine(f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}/{DB_CONFIG['database']}")

# 检查表是否存在
def check_table_exists(table_name):
    db = connect_db()
    with db.connect() as conn:
        result = conn.execute(text(f"SHOW TABLES LIKE '{table_name}'")).fetchone()
    return result is not None

# 获取数据
def fetch_data(table_name):
    db = connect_db()
    df = pd.read_sql(f"SELECT * FROM {table_name}", db)
    return df

# 检查列是否存在
def check_columns(df, columns):
    missing_columns = [col for col in columns if col not in df.columns]
    if missing_columns:
        print(f"警告：数据框中缺少以下列，可能无法绘制某些图表：{missing_columns}")
        return False
    return True

# 绘制实时资金流向图（净流入）
def plot_real_time_funds_flow(df, y_column):
    if not check_columns(df, ['名称', y_column]):
        return
    plt.figure(figsize=(12, 6))
    sns.barplot(x='名称', y=y_column, data=df.head(10))
    plt.title(f"实时资金流向图（{y_column}）")
    plt.xticks(rotation=45)
    plt.show()

# 绘制实时成交分布图
def plot_real_time_trade_distribution(df, y_column, hue_column):
    if not check_columns(df, ['名称', y_column, hue_column]):
        return
    plt.figure(figsize=(12, 6))
    sns.barplot(x='名称', y=y_column, hue=hue_column, data=df.head(10))
    plt.title("实时成交分布图")
    plt.xticks(rotation=45)
    plt.show()

# 绘制盘后资金流向趋势
def plot_after_market_funds_flow_trend(df, y_column):
    if not check_columns(df, ['名称', y_column]):
        return
    plt.figure(figsize=(12, 6))
    sns.lineplot(x='名称', y=y_column, data=df.head(10))
    plt.title(f"盘后资金流向趋势（{y_column}）")
    plt.xticks(rotation=45)
    plt.show()

# 绘制盘后资金流向统计（饼图）
def plot_after_market_funds_flow_statistics(df, y_column):
    if not check_columns(df, ['名称', y_column]):
        return
    plt.figure(figsize=(12, 6))
    plt.pie(df[y_column].head(10), labels=df['名称'].head(10), autopct='%1.1f%%', startangle=140)
    plt.title(f"盘后资金流向统计（{y_column}）")
    plt.show()

# 根据表类型绘制图表
def plot_charts(df, table_type):
    if table_type == "个股资金流":
        plot_real_time_funds_flow(df, '今日主力净流入净额')
        plot_real_time_trade_distribution(df, '最新价', '今日涨跌幅')
        plot_after_market_funds_flow_trend(df, '今日主力净流入净额')
        plot_after_market_funds_flow_statistics(df, '今日主力净流入净额')
    elif table_type == "主力排名":
        plot_real_time_funds_flow(df, '主力净占比')
        plot_real_time_trade_distribution(df, '最新价', '今日涨跌')
        plot_after_market_funds_flow_trend(df, '主力净占比')
        plot_after_market_funds_flow_statistics(df, '主力净占比')
    elif table_type in ["概念资金流", "行业资金流", "地域资金流"]:
        plot_real_time_funds_flow(df, '主力净流入净额')
        plot_real_time_trade_distribution(df, '最新价', '主力净占比')
        plot_after_market_funds_flow_trend(df, '主力净流入净额')
        plot_after_market_funds_flow_statistics(df, '主力净流入净额')
    else:
        print(f"未知表类型：{table_type}，无法绘制图表。")

# 主程序
def main():
    while True:
        table_name = input("请输入表名称（东方财富_数据中心_沪深资金流向_个股资金流/东方财富_数据中心_沪深资金流向_主力排名）：")
        if not check_table_exists(table_name):
            print("此表数据无法构图，请选择：")
            choice = input("y - 继续输入其他表名\nn - 结束进程\n请输入选择：")
            if choice.lower() == 'n':
                print("程序已结束。")
                break
            continue

        df = fetch_data(table_name)
        print("数据加载成功，正在绘制图表...")

        # 根据表名确定表类型
        if "个股资金流" in table_name:
            plot_charts(df, "个股资金流")
        elif "主力排名" in table_name:
            plot_charts(df, "主力排名")
        else:
            print("无法识别的表类型，跳过绘图。")

        # 询问是否继续查询
        choice = input("是否继续查询其他表？\ny - 继续查询\nn - 结束进程\n请输入选择：")
        if choice.lower() == 'n':
            print("程序已结束。")
            break

if __name__ == "__main__":
    main()