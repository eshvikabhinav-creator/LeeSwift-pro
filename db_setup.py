import sqlite3
conn = sqlite3.connect('database.db')
conn.execute('''CREATE TABLE IF NOT EXISTS leads 
             (id INTEGER PRIMARY KEY AUTOINCREMENT, 
              client_name TEXT, 
              email TEXT, 
              phone TEXT, 
              project_details TEXT, 
              status TEXT DEFAULT 'Pending', 
              created_at DATETIME DEFAULT CURRENT_TIMESTAMP)''')
conn.close()
print('Database Created Successfully')
