import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def alter_type_id():
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            database=os.getenv('DB_NAME')
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # First, drop the primary key constraint
            cursor.execute("ALTER TABLE room_types DROP PRIMARY KEY")
            print("Dropped primary key constraint")
            
            # Then modify the type_id column to remove auto_increment
            cursor.execute("ALTER TABLE room_types MODIFY type_id INT NOT NULL")
            print("Modified type_id column to remove auto_increment")
            
            # Add back the primary key constraint
            cursor.execute("ALTER TABLE room_types ADD PRIMARY KEY (type_id)")
            print("Added back primary key constraint")
            
            connection.commit()
            print("Successfully modified type_id column!")
            
    except Error as e:
        print(f"Error modifying table: {e}")
        connection.rollback()
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()
            print("Database connection closed")

if __name__ == "__main__":
    alter_type_id() 