import mysql.connector

# Database connection details
def get_database_connection():
    connection = mysql.connector.connect(
        host = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
        user = "411HARoiNjBH8sY.root",
        password = "c5l351cskvr8AwAU",
        database = "student_task_manager",
        port = 4000
    )
    return connection