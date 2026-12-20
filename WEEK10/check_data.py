from app_model.db import connect_database
from app_model.users import get_all_users
from app_model.records import count_records

conn = connect_database()

print("EARTHQUAKE RECORDS:")
print(count_records(conn))

print("\nREGISTERED USERS:")
for user in get_all_users(conn):
    print(user[1], "| Role:", user[3])

conn.close()