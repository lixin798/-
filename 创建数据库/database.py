import pymysql


def create_or_alter_table():
    # 连接数据库
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='123456',
        database='Policydb',
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

    try:
        with connection.cursor() as cursor:
            # 创建政策表
            sql_create_table = """
            CREATE TABLE IF NOT EXISTS policies (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                content TEXT,
                source_url VARCHAR(255),
                date DATE Null,
                website VARCHAR(255) DEFAULT NULL,
                module VARCHAR(255) DEFAULT NULL
            ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
            """
            cursor.execute(sql_create_table)

            # 检查列是否存在，如果不存在则添加
            sql_check_website = "SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_NAME='policies' AND COLUMN_NAME='website'"
            cursor.execute(sql_check_website)
            count_website = cursor.fetchone()['COUNT(*)']
            if count_website == 0:
                sql_add_website = "ALTER TABLE policies ADD COLUMN website VARCHAR(255) DEFAULT NULL"
                cursor.execute(sql_add_website)

            sql_check_module = "SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_NAME='policies' AND COLUMN_NAME='module'"
            cursor.execute(sql_check_module)
            count_module = cursor.fetchone()['COUNT(*)']
            if count_module == 0:
                sql_add_module = "ALTER TABLE policies ADD COLUMN module VARCHAR(255) DEFAULT NULL"
                cursor.execute(sql_add_module)

        connection.commit()
    except Exception as e:
        print(f"Error: {e}")
    finally:
        connection.close()


if __name__ == "__main__":
    create_or_alter_table()