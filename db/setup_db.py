import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def setup_database():
    try:
        # First, connect without database to create it
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD')
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Create database if it doesn't exist
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {os.getenv('DB_NAME')}")
            print(f"Database {os.getenv('DB_NAME')} created or already exists")
            
            # Use the database
            cursor.execute(f"USE {os.getenv('DB_NAME')}")
            
            # Drop existing tables in reverse order of dependencies
            print("Dropping existing tables...")
            tables = [
                'billing',
                'customer_services',
                'services',
                'bookings',
                'rooms',
                'customers'
            ]
            
            for table in tables:
                try:
                    cursor.execute(f"DROP TABLE IF EXISTS {table}")
                    print(f"Dropped table {table}")
                except Error as e:
                    print(f"Error dropping table {table}: {e}")
            
            connection.commit()
            
            # Read and execute schema.sql
            print("Creating new tables...")
            with open('db/schema.sql', 'r') as file:
                schema = file.read()
                # Split the schema into individual statements
                statements = schema.split(';')
                for statement in statements:
                    if statement.strip():
                        try:
                            cursor.execute(statement)
                            print("Executed:", statement[:50] + "..." if len(statement) > 50 else statement)
                        except Error as e:
                            print(f"Error executing statement: {e}")
                            print("Statement:", statement[:50] + "..." if len(statement) > 50 else statement)
            
            connection.commit()
            print("Database tables created successfully")
            
    except Error as e:
        print(f"Error setting up database: {e}")
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()
            print("Database connection closed")

if __name__ == "__main__":
    setup_database() 