import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def drop_tables():
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            database=os.getenv('DB_NAME')
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Drop tables in reverse order of dependencies
            tables = [
                'billing',
                'customer_services',
                'services',
                'bookings',
                'rooms',
                'customers',
                'room_types'
            ]
            
            # First disable foreign key checks
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
            print("Disabled foreign key checks")
            
            for table in tables:
                try:
                    cursor.execute(f"DROP TABLE IF EXISTS {table}")
                    print(f"Dropped table {table}")
                except Error as e:
                    print(f"Error dropping table {table}: {e}")
            
            # Re-enable foreign key checks
            cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
            print("Re-enabled foreign key checks")
            
            connection.commit()
            print("All tables dropped successfully!")
            
    except Error as e:
        print(f"Error connecting to database: {e}")
        connection.rollback()
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()
            print("Database connection closed")

if __name__ == "__main__":
    drop_tables() 