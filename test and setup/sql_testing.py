import sqlite3
import os

# Create the directory if it doesn't exist
os.makedirs('database', exist_ok=True)

conn = sqlite3.connect('database/example.db')
# Create a cursor object to execute SQL commands
cursor = conn.cursor()

# Define a table with columns: id, name, age
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER
)
''')

# Commit the changes to the database
conn.commit()

# Close the connection
conn.close()

print("Database and table created successfully.")
