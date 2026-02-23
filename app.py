print("Starting Flask server...")

from flask import Flask, render_template, jsonify, request, Response
from flask_cors import CORS  # 允许跨域请求
import pymysql
import subprocess
import json
import logging

app = Flask(__name__)
# CORS(app, resources={r"/api": {"origins": "http://localhost:3000"}})
CORS(app)  # 允许跨域访问

# 修改 Jinja2 的变量插值符号
app.jinja_env.variable_start_string = '[['
app.jinja_env.variable_end_string = ']]'

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # 数据库用户名
    'password': '123456',  # 数据库密码
    'database': 'Policydb',  # 数据库名称
    'charset': 'utf8mb4',  # 字符编码
    'cursorclass': pymysql.cursors.DictCursor  # 使用字典光标以便获取字典格式的结果
}

# 测试数据库连接
try:
    connection = pymysql.connect(**DB_CONFIG)
    print("Database connection successful!")
    connection.close()
except Exception as e:
    print(f"Database connection failed: {str(e)}")

# 数据库连接函数
def db_connect():
    return pymysql.connect(**DB_CONFIG)

# 根路由，渲染 index.html 页面
@app.route('/')
def index():
    return render_template('index.html')

# 获取政策新闻数据的 API 路由
@app.route('/api/policy_news')
def get_policy_news():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            # 首先获取已添加的股票列表
            cursor.execute("SELECT code, name FROM stocks")
            stocks = cursor.fetchall()
            stock_keywords = [stock['name'] for stock in stocks]
            
            # 修改 SQL 查询，添加优先级排序
            sql = """
                SELECT 
                    title,
                    COALESCE(content, '') as content,
                    COALESCE(source_url, '#') as source_url,
                    DATE_FORMAT(date, '%Y-%m-%d %H:%i:%s') as date,
                    COALESCE(website, '未知来源') as website,
                    COALESCE(module, '未分类') as module,
                    CASE 
                        WHEN {0} THEN 1
                        ELSE 0
                    END as priority
                FROM policies 
                ORDER BY priority DESC, date DESC
            """
            
            # 构建 WHEN 条件
            when_conditions = []
            for keyword in stock_keywords:
                when_conditions.append(f"title LIKE '%{keyword}%'")
            
            # 如果有关注的股票，添加条件；否则所有消息优先级相同
            if when_conditions:
                sql = sql.format(" OR ".join(when_conditions))
            else:
                sql = sql.format("FALSE")
                
            cursor.execute(sql)
            policy_news = cursor.fetchall()
            return jsonify(policy_news)
    except Exception as e:
        print(f"Error in get_policy_news: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()

@app.route('/api/stock_news')
def get_stock_news():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            # 首先获取已添加的股票列表
            cursor.execute("SELECT code, name FROM stocks")
            stocks = cursor.fetchall()
            stock_keywords = [stock['name'] for stock in stocks]
            
            # 修改 SQL 查询，添加优先级排序
            sql = """
                SELECT 
                    title,
                    link,
                    DATE_FORMAT(time, '%Y-%m-%d %H:%i:%s') as time,
                    category,
                    CASE 
                        WHEN {0} THEN 1
                        ELSE 0
                    END as priority
                FROM news 
                ORDER BY priority DESC, time DESC
            """
            
            # 构建 WHEN 条件
            when_conditions = []
            for keyword in stock_keywords:
                when_conditions.append(f"title LIKE '%{keyword}%'")
            
            # 如果有关注的股票，添加条件；否则所有消息优先级相同
            if when_conditions:
                sql = sql.format(" OR ".join(when_conditions))
            else:
                sql = sql.format("FALSE")
                
            cursor.execute(sql)
            stock_news = cursor.fetchall()
            return jsonify(stock_news)
    except Exception as e:
        print(f"Error in get_stock_news: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()

@app.route('/api/settings/stocks', methods=['POST'])
def add_stock():
    connection = db_connect()
    try:
        data = request.get_json()
        code = data.get('code')
        name = data.get('name')
        
        with connection.cursor() as cursor:
            # 检查股票是否已存在
            check_sql = "SELECT COUNT(*) as count FROM stocks WHERE code = %s"
            cursor.execute(check_sql, (code,))
            result = cursor.fetchone()
            if result['count'] > 0:
                return jsonify({'error': '股票已存在'}), 400
                
            # 插入新股票
            sql = "INSERT INTO stocks (code, name) VALUES (%s, %s)"
            cursor.execute(sql, (code, name))
            connection.commit()
            
            return jsonify({'message': '添加成功'}), 200
            
    except Exception as e:
        print(f"Error in add_stock: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()

@app.route('/api/settings/stocks', methods=['GET'])
def get_stocks():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            sql = """
                SELECT 
                    code,
                    name
                FROM stocks
                ORDER BY code
            """
            cursor.execute(sql)
            stocks = cursor.fetchall()
            return jsonify(stocks)
    except Exception as e:
        print(f"Error in get_stocks: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()

# @app.route('/api/setting/stock_finance',methods=['GET'])
# def get_stock_finance():
#     connection = db_connect()
#     try:
#         with connection.cursor() as cursor:
#             sql = """
#
#             """



@app.route('/api/settings/stocks/<code>', methods=['DELETE'])
def delete_stock(code):
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            sql = "DELETE FROM stocks WHERE code = %s"
            cursor.execute(sql, (code,))
            connection.commit()
            return jsonify({'message': '删除成功'}), 200
    except Exception as e:
        print(f"Error in delete_stock: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()
    
@app.route('/api/settings/stocks/<code>', methods=['PUT'])
def update_stock(code):
    connection = db_connect()
    try:
        data = request.get_json()
        name = data.get('name')
        
        with connection.cursor() as cursor:
            sql = "UPDATE stocks SET name = %s WHERE code = %s"
            cursor.execute(sql, (name, code))
            connection.commit()
            return jsonify({'message': '更新成功'}), 200
    except Exception as e:
        print(f"Error in update_stock: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()

@app.route('/api/messages/latest')
def get_latest_messages():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            # 移除 LIMIT 限制,获取所有数据
            sql = """
                SELECT 
                    title,
                    COALESCE(content, '') as content,
                    COALESCE(source_url, '#') as source_url,
                    DATE_FORMAT(date, '%Y-%m-%d %H:%i:%s') as date,
                    COALESCE(website, '未知来源') as website,
                    COALESCE(module, '未分类') as module
                FROM policies 
                ORDER BY date DESC
            """
            cursor.execute(sql)
            latest_messages = cursor.fetchall()
            return jsonify(latest_messages)
    except Exception as e:
        print(f"Error in get_latest_messages: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()

@app.route('/api/stocks/analysis')
def get_stocks_analysis():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            # 移除 LIMIT 限制,获取所有数据
            sql = """
                SELECT 
                    stock_code,
                    stock_name,
                    COALESCE(reason, '') as reason,
                    COALESCE(tech_advantage, '') as tech_advantage,
                    COALESCE(revenue, 0) as revenue,
                    COALESCE(profit, 0) as profit,
                    COALESCE(product_advantage, '') as product_advantage,
                    COALESCE(industry_position, '') as industry_position
                FROM stock_analysis
            """
            cursor.execute(sql)
            analysis_data = cursor.fetchall()
            return jsonify(analysis_data)
    except Exception as e:
        print(f"Error in get_stocks_analysis: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()

# 个股
@app.route('/api/settings/gegu')
def get_gegu_data():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            # 查询所有数据
            sql = """
                SELECT 
                    code,
                    name,
                    related,
                    latest_price,
                    today_change,
                    today_net_inflow,
                    today_net_inflow_amount,
                    today_super_large_net_inflow,
                    today_super_large_net_inflow_ratio,
                    today_large_net_inflow,
                    today_large_net_inflow_ratio,
                    today_medium_net_inflow,
                    today_medium_net_inflow_ratio,
                    today_small_net_inflow,
                    today_small_net_inflow_ratio,
                    detail_link,
                    data_link,
                    stock_lorum_link
                FROM gegu
                ORDER BY today_net_inflow DESC
            """
            cursor.execute(sql)
            data = cursor.fetchall()
            return jsonify(data)
    except Exception as e:
        print(f"Error in get_gegu_data: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()
        # 主力排行接口
@app.route('/api/settings/main_ranking')
def get_main_ranking_data():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            # 查询所有数据
            sql = """
                SELECT 
                    stockCode,
                    stockName,
                    relatedNews,
                    latestPrice,
                    todayMainForceRatio,
                    todayRank,
                    todayPriceChange,
                    fiveDayMainForceRatio,
                    fiveDayRank,
                    fiveDayPriceChange,
                    tenDayMainForceRatio,
                    tenDayRank,
                    tenDayPriceChange,
                    sector,
                    detail_link,
                    data_link,
                    stockForumLink,
                    researchReportLink
                FROM main_ranking
                ORDER BY todayMainForceRatio DESC
            """
            cursor.execute(sql)
            data = cursor.fetchall()
            return jsonify(data)
    except Exception as e:
        print(f"Error in get_main_ranking_data: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()
# 行业接口
@app.route('/api/settings/industry_sector')
def get_industry_sector_data():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            # 查询所有数据
            sql = """
                SELECT 
                    serialNumber,
                    name,
                    related,
                    todayChange,
                    todayNetInflow,
                    todayNetInflowRatio,
                    todaySuperLargeNetInflow,
                    todaySuperLargeNetInflowRatio,
                    todayLargeNetInflow,
                    todayLargeNetInflowRatio,
                    todayMediumNetInflow,
                    todayMediumNetInflowRatio,
                    todaySmallNetInflow,
                    todaySmallNetInflowRatio,
                    todayMaxInflowStock,
                    detailLink,
                    stockForumLink
                FROM industry_sector
                ORDER BY todayNetInflow DESC
            """
            cursor.execute(sql)
            data = cursor.fetchall()
            return jsonify(data)
    except Exception as e:
        print(f"Error in get_industry_sector_data: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()
# 概念接口
@app.route('/api/settings/concept_sector')
def get_concept_sector_data():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            # 查询所有数据
            sql = """
                SELECT 
                    serialNumber,
                    name,
                    related,
                    todayChange,
                    todayNetInflow,
                    todayNetInflowRatio,
                    todaySuperLargeNetInflow,
                    todaySuperLargeNetInflowRatio,
                    todayLargeNetInflow,
                    todayLargeNetInflowRatio,
                    todayMediumNetInflow,
                    todayMediumNetInflowRatio,
                    todaySmallNetInflow,
                    todaySmallNetInflowRatio,
                    todayMaxInflowStock,
                    detailLink,
                    stockForumLink
                FROM concept_sector
                ORDER BY todayNetInflow DESC
            """
            cursor.execute(sql)
            data = cursor.fetchall()
            return jsonify(data)
    except Exception as e:
        print(f"Error in get_concept_sector_data: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()
# 地域接口
@app.route('/api/settings/region_sector')
def get_region_sector_data():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            # 查询所有数据
            sql = """
                SELECT 
                    serialNumber,
                    name,
                    related,
                    todayChange,
                    todayNetInflow,
                    todayNetInflowRatio,
                    todaySuperLargeNetInflow,
                    todaySuperLargeNetInflowRatio,
                    todayLargeNetInflow,
                    todayLargeNetInflowRatio,
                    todayMediumNetInflow,
                    todayMediumNetInflowRatio,
                    todaySmallNetInflow,
                    todaySmallNetInflowRatio,
                    todayMaxInflowStock,
                    detailLink,
                    stockForumLink
                FROM region_sector
                ORDER BY todayNetInflow DESC
            """
            cursor.execute(sql)
            data = cursor.fetchall()
            return jsonify(data)
    except Exception as e:
        print(f"Error in get_region_sector_data: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()
# 新股上会接口
@app.route('/api/settings/newstock_meeting')
def get_newstock_meeting_data():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            # 查询所有数据
            sql = """
                SELECT 
                    serialNumber,
                    name,
                    applicationDate,
                    status,
                    reviewDate,
                    applicationdates,
                    listingDate,
                    issueQuantity,
                    sponsor,
                    accountant,
                    lawyer,
                    prospectus
                FROM newstock_meeting
                ORDER BY reviewDate DESC
            """
            cursor.execute(sql)
            data = cursor.fetchall()
            return jsonify(data)
    except Exception as e:
        print(f"Error in get_newstock_meeting_data: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()
# 涨停股池
@app.route('/api/settings/Limit_up_stock_pool')
def get_Limit_up_stock_pool_data():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            # 查询所有数据
            sql = """
                SELECT 
                    serialNumber,
                    stockCode,
                    stockName,
                    priceChangeRate,
                    latestPrice,
                    tradeVolume,
                    circulatingMarket,
                    totalMarketValue,
                    turnoverRate,
                    sealBoardFunds,
                    firstSealTime,
                    lastSealTime,
                    breakBoardCount,
                    limitUpStatistics,
                    consecutiveBoardCount,
                    industrySector,
                    zixuan
                FROM Limit_up_stock_pool
                ORDER BY serialNumber ASC
            """
            cursor.execute(sql)
            data = cursor.fetchall()
            return jsonify(data)
    except Exception as e:
        print(f"Error in get_Limit_up_stock_pool_data: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()


@app.route('/api/settings/newStock_Calendar')
def get_newStock_Calendar_data():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            # 查询所有数据
            sql = """
                SELECT 
                    code,
                    stockCode,
                    stockName,
                    priceChangeRate,
                    latestPrice,
                    tradeVolume,
                    circulatingMarket,
                    totalMarketValue,
                    turnoverRate,
                    sealBoardFunds,
                    firstSealTime,
                    lastSealTime,
                    breakBoardCount,
                    limitUpStatistics,
                    consecutiveBoardCount
                FROM newStock_Calendar
                ORDER BY priceChangeRate DESC
            """
            cursor.execute(sql)
            data = cursor.fetchall()
            return jsonify(data)
    except Exception as e:
        print(f"Error in get_newStock_Calendar_data: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()
        

@app.route('/api/stocks/search')
def search_stocks():
    connection = db_connect()
    try:
        query = request.args.get('q', '')
        
        with connection.cursor() as cursor:
            sql = """
                SELECT 
                    name,
                    link,
                    latest_price,
                    change_amount,
                    change_rate,
                    CAST(open_price AS DECIMAL(10,2)) as open_price,
                    CAST(highest_price AS DECIMAL(10,2)) as highest_price,
                    CAST(lowest_price AS DECIMAL(10,2)) as lowest_price,
                    CAST(previous_close AS DECIMAL(10,2)) as previous_close,
                    CAST(NULLIF(amplitude, '') AS DECIMAL(10,2)) as amplitude,
                    latest_time
                FROM stock_data
                WHERE name LIKE %s OR link LIKE %s
                ORDER BY latest_time DESC
            """
            cursor.execute(sql, (f'%{query}%', f'%{query}%'))
            stocks = cursor.fetchall()
            
            # 处理数据格式
            formatted_stocks = []
            for stock in stocks:
                formatted_stock = {
                    'name': stock['name'],
                    'link': stock['link'],
                    'latest_price': stock['latest_price'],
                    'change_amount': stock['change_amount'],
                    'change_rate': stock['change_rate'],
                    'open_price': str(stock['open_price']) if stock['open_price'] else '-',
                    'highest_price': str(stock['highest_price']) if stock['highest_price'] else '-',
                    'lowest_price': str(stock['lowest_price']) if stock['lowest_price'] else '-',
                    'previous_close': str(stock['previous_close']) if stock['previous_close'] else '-',
                    'amplitude': f"{stock['amplitude']}%" if stock['amplitude'] else '-',
                    'latest_time': stock['latest_time']
                }
                formatted_stocks.append(formatted_stock)
            
            return jsonify(formatted_stocks)
            
    except Exception as e:
        print(f"Error in search_stocks: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        connection.close()

@app.route('/api/run-crawler', methods=['POST'])
def run_crawler():
    def generate():
        process = subprocess.Popen(['python', '爬虫爬取接口/测试1.py'], 
                                 stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE,
                                 universal_newlines=True)
        
        while True:
            output = process.stdout.readline()
            if output:
                yield f"data: {json.dumps({'message': output.strip()})}\n\n"
            elif process.poll() is not None:
                break
    
    return Response(generate(), mimetype='text/event-stream')

@app.route('/api/refresh_messages', methods=['POST'])
def refresh_messages():
    try:
        # 执行第一个爬虫脚本
        subprocess.run(['python', '爬虫爬取接口/机构网站爬取存入数据库测试.py'], check=True)
        
        # 执行第二个爬虫脚本
        subprocess.run(['python', '爬虫爬取接口/测试1.py'], check=True)
        
        return jsonify({
            'success': True,
            'message': '数据更新成功'
        })
    except Exception as e:
        logging.error(f"执行爬虫任务失败: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        })
    

@app.route('/api/pa', methods=['POST'])
def pa():
    try:
        # 执行爬虫脚本
        subprocess.run(['python', '股票数据爬取/东方财富_数据中心_沪深资金流向_板块资金流_地域资金流加表头.py'], check=True)
        subprocess.run(['python', '股票数据爬取/东方财富_数据中心_沪深资金流向_板块资金流_概念资金流加表头.py'], check=True)
        subprocess.run(['python', '股票数据爬取/东方财富_数据中心_沪深资金流向_板块资金流_行业资金流表头.py'], check=True)
        subprocess.run(['python', '股票数据爬取/东方财富_数据中心_沪深资金流向_个股资金流加表头.py'], check=True)
        subprocess.run(['python', '股票数据爬取/东方财富_数据中心_沪深资金流向_主力排名加表头.py'], check=True)
        subprocess.run(['python', '股票数据爬取/东方财富网_涨停股池.py'], check=True)
        subprocess.run(['python', '股票数据爬取/新浪财经_新股日历.py'], check=True)
        subprocess.run(['python', '股票数据爬取/新浪财经_新股上会.py'], check=True)
        return jsonify({
            'success': True,
            'message': '数据更新成功'
        })
    except Exception as e:
        logging.error(f"执行爬虫任务失败: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        })
    

if __name__ == '__main__':
    print("Flask server is starting...")
    try:
        app.run(debug=True, host='0.0.0.0', port=5000)
    except Exception as e:
        print(f"Error starting Flask server: {str(e)}")