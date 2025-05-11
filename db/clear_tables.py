import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def clear_tables():
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            database=os.getenv('DB_NAME')
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Clear tables in reverse order of dependencies
            tables = [
                'billing',
                'customer_services',
                'services',
                'bookings',
                'rooms',
                'customers',
                'room_types'
            ]
            
            for table in tables:
                try:
                    cursor.execute(f"DELETE FROM {table}")
                    print(f"Cleared table {table}")
                except Error as e:
                    print(f"Error clearing table {table}: {e}")
            
            connection.commit()
            print("All tables cleared successfully!")
            
    except Error as e:
        print(f"Error connecting to database: {e}")
        connection.rollback()
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()
            print("Database connection closed")

if __name__ == "__main__":
    clear_tables() 