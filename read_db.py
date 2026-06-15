import sqlite3

# 1. Connect to your database file
conn = sqlite3.connect('chat_history.db')
cursor = conn.cursor()

# 2. Ask the database to hand over everything inside the 'messages' table
cursor.execute("SELECT * FROM messages")
saved_data = cursor.fetchall()

# 3. Print each row to the screen so we can read it
for row in saved_data:
    print(row)

# 4. Close the door
conn.close()