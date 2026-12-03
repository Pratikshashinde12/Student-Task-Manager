import mysql.connector

# Database connection details
def get_database_connection():
    connection = mysql.connector.connect(
        host = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
        user = "466EbUmztYGPwd4.root",
        password = "ENFyeUirGWa85ljs",
        database = "student_task_manager",
        port = 4000
    )
    return connection