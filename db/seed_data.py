import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
from datetime import datetime, timedelta
import random

# Load environment variables
load_dotenv()

def seed_database():
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            database=os.getenv('DB_NAME')
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # 1. Add room types first
            print("Adding room types...")
            room_types = [
                ('Standard', 'Comfortable room with essential amenities', 100.00, 2, 'TV, WiFi, Air Conditioning'),
                ('Deluxe', 'Spacious room with premium amenities', 150.00, 2, 'TV, WiFi, Air Conditioning, Mini Bar, City View'),
                ('Suite', 'Luxury suite with separate living area', 250.00, 4, 'TV, WiFi, Air Conditioning, Mini Bar, Ocean View, Living Room'),
                ('Presidential', 'Ultimate luxury with premium services', 500.00, 6, 'TV, WiFi, Air Conditioning, Mini Bar, Ocean View, Living Room, Private Balcony, Butler Service')
            ]
            
            for room_type in room_types:
                cursor.execute("""
                    INSERT INTO room_types (type_name, description, base_price, capacity, amenities)
                    VALUES (%s, %s, %s, %s, %s)
                """, room_type)
            
            connection.commit()
            print("Room types added successfully!")
            
            # 2. Add rooms
            print("Adding rooms...")
            for floor in range(1, 6):
                for room_num in range(1, 11):
                    room_number = f"{floor}{room_num:02d}"
                    # Distribute room types evenly
                    type_id = ((floor - 1) * 10 + room_num) % 4 + 1
                    cursor.execute("""
                        INSERT INTO rooms (room_number, type_id, floor, status)
                        VALUES (%s, %s, %s, 'available')
                    """, (room_number, type_id, floor))
            
            connection.commit()
            print("Rooms added successfully!")
            
            # 3. Add sample customers
            print("Adding sample customers...")
            customers = [
                ('John', 'Doe', 'john.doe@email.com', '1234567890', '123 Main St', 'passport', 'P123456'),
                ('Jane', 'Smith', 'jane.smith@email.com', '2345678901', '456 Oak Ave', 'drivers_license', 'DL789012'),
                ('Bob', 'Johnson', 'bob.johnson@email.com', '3456789012', '789 Pine Rd', 'national_id', 'ID345678'),
                ('Alice', 'Brown', 'alice.brown@email.com', '4567890123', '321 Elm St', 'passport', 'P789012'),
                ('Charlie', 'Wilson', 'charlie.wilson@email.com', '5678901234', '654 Maple Dr', 'drivers_license', 'DL345678')
            ]
            
            for customer in customers:
                cursor.execute("""
                    INSERT INTO customers (first_name, last_name, email, phone, address, id_type, id_number)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, customer)
            
            connection.commit()
            print("Customers added successfully!")
            
            # 4. Add sample bookings
            print("Adding sample bookings...")
            booking_statuses = ['confirmed', 'checked_in', 'checked_out']
            for customer_id in range(1, 6):  # For each customer
                # Create 2 bookings per customer
                for _ in range(2):
                    room_id = random.randint(1, 50)
                    check_in = datetime.now() + timedelta(days=random.randint(1, 30))
                    check_out = check_in + timedelta(days=random.randint(1, 7))
                    num_guests = random.randint(1, 4)
                    status = random.choice(booking_statuses)
                    
                    cursor.execute("""
                        INSERT INTO bookings (customer_id, room_id, check_in_date, check_out_date, 
                                            num_guests, status)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (customer_id, room_id, check_in, check_out, num_guests, status))
                    
                    # Update room status based on booking status
                    room_status = 'available' if status == 'checked_out' else 'occupied' if status == 'checked_in' else 'reserved'
                    cursor.execute("""
                        UPDATE rooms SET status = %s WHERE room_id = %s
                    """, (room_status, room_id))
            
            connection.commit()
            print("Bookings added successfully!")
            
            # 5. Add sample services
            print("Adding sample services...")
            services = [
                ('Room Service', '24/7 room service with menu options', 25.00, 'food'),
                ('Laundry Service', 'Same day laundry service', 15.00, 'laundry'),
                ('Spa Treatment', 'Full body massage and spa treatment', 100.00, 'spa'),
                ('Airport Transfer', 'Luxury car transfer to/from airport', 50.00, 'transportation'),
                ('Mini Bar', 'In-room mini bar refreshment', 30.00, 'food'),
                ('Dry Cleaning', 'Professional dry cleaning service', 20.00, 'laundry'),
                ('Facial Treatment', 'Premium facial treatment', 80.00, 'spa'),
                ('City Tour', 'Guided city tour with luxury vehicle', 75.00, 'transportation')
            ]
            
            for service in services:
                cursor.execute("""
                    INSERT INTO services (service_name, description, price, category)
                    VALUES (%s, %s, %s, %s)
                """, service)
            
            connection.commit()
            print("Services added successfully!")
            
            # 6. Add sample customer services
            print("Adding sample customer services...")
            for booking_id in range(1, 11):  # For each booking
                # Add 1-3 services per booking
                num_services = random.randint(1, 3)
                for _ in range(num_services):
                    service_id = random.randint(1, 8)
                    quantity = random.randint(1, 3)
                    service_date = datetime.now() + timedelta(days=random.randint(-5, 5))
                    
                    # Get service price
                    cursor.execute("SELECT price FROM services WHERE service_id = %s", (service_id,))
                    service = cursor.fetchone()
                    total_price = service[0] * quantity
                    
                    cursor.execute("""
                        INSERT INTO customer_services (booking_id, service_id, quantity, 
                                                    service_date, total_price, status)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (booking_id, service_id, quantity, service_date, total_price,
                          random.choice(['pending', 'completed', 'cancelled'])))
            
            connection.commit()
            print("Customer services added successfully!")
            
            # 7. Add sample billing records
            print("Adding sample billing records...")
            for booking_id in range(1, 11):
                # Get booking details
                cursor.execute("""
                    SELECT b.*, r.*, rt.*
                    FROM bookings b
                    JOIN rooms r ON b.room_id = r.room_id
                    JOIN room_types rt ON r.type_id = rt.type_id
                    WHERE b.booking_id = %s
                """, (booking_id,))
                booking = cursor.fetchone()
                
                # Calculate room charges
                days = (booking[4] - booking[3]).days  # check_out_date - check_in_date
                room_charges = booking[8] * days  # base_price * days
                
                # Get service charges
                cursor.execute("""
                    SELECT SUM(total_price) as total
                    FROM customer_services
                    WHERE booking_id = %s
                """, (booking_id,))
                service_charges = cursor.fetchone()[0] or 0
                
                # Calculate tax
                tax_rate = 10.00
                tax_amount = (room_charges + service_charges) * (tax_rate / 100)
                total_amount = room_charges + service_charges + tax_amount
                
                cursor.execute("""
                    INSERT INTO billing (booking_id, room_charges, service_charges, 
                                       tax_rate, tax_amount, total_amount, 
                                       payment_status, payment_method)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (booking_id, room_charges, service_charges, tax_rate, 
                      tax_amount, total_amount,
                      random.choice(['pending', 'paid', 'cancelled']),
                      random.choice(['cash', 'credit_card', 'debit_card', 'online_transfer'])))
            
            connection.commit()
            print("Billing records added successfully!")
            print("All sample data added successfully!")
            
    except Error as e:
        print(f"Error seeding database: {e}")
        connection.rollback()
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()
            print("Database connection closed")

if __name__ == "__main__":
    seed_database() 