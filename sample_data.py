# sample_data.py
"""
Sample Databases Generator for DataForge DBMS Studio.
"""

def load_university_dbms(db_mgr):
    sql = '''
    DROP VIEW IF EXISTS "v_student_overview";
    DROP TABLE IF EXISTS "enrollments";
    DROP TABLE IF EXISTS "students";
    DROP TABLE IF EXISTS "courses";
    DROP TABLE IF EXISTS "instructors";
    DROP TABLE IF EXISTS "departments";

    -- University DBMS Schema
    CREATE TABLE IF NOT EXISTS "departments" (
        "dept_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "dept_name" TEXT NOT NULL UNIQUE,
        "building" TEXT,
        "budget" REAL DEFAULT 100000.0
    );

    CREATE TABLE IF NOT EXISTS "instructors" (
        "instructor_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "first_name" TEXT NOT NULL,
        "last_name" TEXT NOT NULL,
        "email" TEXT UNIQUE,
        "salary" REAL,
        "dept_id" INTEGER REFERENCES "departments"("dept_id") ON DELETE SET NULL
    );

    CREATE TABLE IF NOT EXISTS "courses" (
        "course_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "course_code" TEXT NOT NULL UNIQUE,
        "title" TEXT NOT NULL,
        "credits" INTEGER DEFAULT 3,
        "dept_id" INTEGER REFERENCES "departments"("dept_id")
    );

    CREATE TABLE IF NOT EXISTS "students" (
        "student_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "first_name" TEXT NOT NULL,
        "last_name" TEXT NOT NULL,
        "email" TEXT UNIQUE,
        "enrollment_date" TEXT,
        "gpa" REAL DEFAULT 0.0,
        "dept_id" INTEGER REFERENCES "departments"("dept_id")
    );

    CREATE TABLE IF NOT EXISTS "enrollments" (
        "enrollment_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "student_id" INTEGER NOT NULL REFERENCES "students"("student_id") ON DELETE CASCADE,
        "course_id" INTEGER NOT NULL REFERENCES "courses"("course_id") ON DELETE CASCADE,
        "semester" TEXT,
        "grade" TEXT CHECK("grade" IN ('A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'D', 'F', 'IP'))
    );

    -- Seed Data for University
    INSERT INTO "departments" ("dept_name", "building", "budget") VALUES
    ('Computer Science', 'Turing Hall', 750000.0),
    ('Mathematics', 'Euclid Building', 450000.0),
    ('Physics', 'Newton Labs', 550000.0),
    ('Business Administration', 'Smith Hall', 600000.0),
    ('Biological Sciences', 'Darwin Building', 480000.0);

    INSERT INTO "instructors" ("first_name", "last_name", "email", "salary", "dept_id") VALUES
    ('Alan', 'Turing', 'aturing@uni.edu', 110000.0, 1),
    ('Grace', 'Hopper', 'ghopper@uni.edu', 115000.0, 1),
    ('Karl', 'Gauss', 'kgauss@uni.edu', 95000.0, 2),
    ('Marie', 'Curie', 'mcurie@uni.edu', 105000.0, 3),
    ('Adam', 'Smith', 'asmith@uni.edu', 92000.0, 4);

    INSERT INTO "courses" ("course_code", "title", "credits", "dept_id") VALUES
    ('CS101', 'Intro to Computer Science', 4, 1),
    ('CS205', 'Data Structures & Algorithms', 4, 1),
    ('CS340', 'Database Management Systems', 3, 1),
    ('MATH201', 'Linear Algebra', 3, 2),
    ('PHYS150', 'General Physics I', 4, 3),
    ('BUS110', 'Financial Accounting', 3, 4);

    INSERT INTO "students" ("first_name", "last_name", "email", "enrollment_date", "gpa", "dept_id") VALUES
    ('Alice', 'Johnson', 'ajohnson@uni.edu', '2023-09-01', 3.85, 1),
    ('Bob', 'Smith', 'bsmith@uni.edu', '2023-09-01', 3.42, 1),
    ('Charlie', 'Brown', 'cbrown@uni.edu', '2022-09-01', 3.91, 2),
    ('Diana', 'Prince', 'dprince@uni.edu', '2022-09-01', 3.60, 3),
    ('Evan', 'Wright', 'ewright@uni.edu', '2024-01-15', 3.15, 4);

    INSERT INTO "enrollments" ("student_id", "course_id", "semester", "grade") VALUES
    (1, 1, 'Fall 2023', 'A'),
    (1, 2, 'Spring 2024', 'A-'),
    (1, 3, 'Fall 2024', 'A'),
    (2, 1, 'Fall 2023', 'B+'),
    (2, 3, 'Fall 2024', 'B'),
    (3, 4, 'Fall 2022', 'A'),
    (4, 5, 'Spring 2023', 'A-'),
    (5, 6, 'Spring 2024', 'B');

    -- Views
    CREATE VIEW IF NOT EXISTS "v_student_overview" AS
    SELECT s.student_id, s.first_name || ' ' || s.last_name AS full_name,
           s.email, d.dept_name, s.gpa, COUNT(e.enrollment_id) AS enrolled_courses
    FROM students s
    LEFT JOIN departments d ON s.dept_id = d.dept_id
    LEFT JOIN enrollments e ON s.student_id = e.student_id
    GROUP BY s.student_id;
    '''
    return db_mgr.execute_script(sql)

def load_ecommerce_dbms(db_mgr):
    sql = '''
    DROP TABLE IF EXISTS "order_items";
    DROP TABLE IF EXISTS "orders";
    DROP TABLE IF EXISTS "customers";
    DROP TABLE IF EXISTS "products";
    DROP TABLE IF EXISTS "categories";

    CREATE TABLE IF NOT EXISTS "categories" (
        "category_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "category_name" TEXT NOT NULL UNIQUE,
        "description" TEXT
    );

    CREATE TABLE IF NOT EXISTS "products" (
        "product_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "product_name" TEXT NOT NULL,
        "category_id" INTEGER REFERENCES "categories"("category_id") ON DELETE SET NULL,
        "unit_price" REAL NOT NULL CHECK("unit_price" >= 0),
        "stock_quantity" INTEGER DEFAULT 0 CHECK("stock_quantity" >= 0)
    );

    CREATE TABLE IF NOT EXISTS "customers" (
        "customer_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "full_name" TEXT NOT NULL,
        "email" TEXT UNIQUE,
        "phone" TEXT,
        "city" TEXT,
        "country" TEXT DEFAULT 'USA'
    );

    CREATE TABLE IF NOT EXISTS "orders" (
        "order_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "customer_id" INTEGER NOT NULL REFERENCES "customers"("customer_id") ON DELETE CASCADE,
        "order_date" TEXT NOT NULL,
        "total_amount" REAL DEFAULT 0.0,
        "status" TEXT DEFAULT 'Pending' CHECK("status" IN ('Pending', 'Shipped', 'Delivered', 'Cancelled'))
    );

    CREATE TABLE IF NOT EXISTS "order_items" (
        "item_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "order_id" INTEGER NOT NULL REFERENCES "orders"("order_id") ON DELETE CASCADE,
        "product_id" INTEGER NOT NULL REFERENCES "products"("product_id"),
        "quantity" INTEGER NOT NULL CHECK("quantity" > 0),
        "unit_price" REAL NOT NULL
    );

    -- Seed E-Commerce
    INSERT INTO "categories" ("category_name", "description") VALUES
    ('Electronics', 'Gadgets, phones, and laptops'),
    ('Apparel', 'Clothing, shoes, and accessories'),
    ('Home & Kitchen', 'Furniture and appliances'),
    ('Books', 'Print and digital books');

    INSERT INTO "products" ("product_name", "category_id", "unit_price", "stock_quantity") VALUES
    ('UltraBook Pro 15', 1, 1299.99, 45),
    ('Wireless Noise-Cancelling Headphones', 1, 249.50, 120),
    ('4K OLED Gaming Monitor', 1, 699.00, 28),
    ('Classic Denim Jacket', 2, 89.95, 80),
    ('Running Sneakers', 2, 119.00, 65),
    ('Espresso Coffee Machine', 3, 499.00, 15),
    ('Ergonomic Office Chair', 3, 299.99, 22),
    ('Designing Data-Intensive Applications', 4, 49.99, 100);

    INSERT INTO "customers" ("full_name", "email", "phone", "city", "country") VALUES
    ('John Doe', 'john.doe@example.com', '+1-555-0101', 'New York', 'USA'),
    ('Emily Clark', 'emily.c@example.com', '+1-555-0102', 'San Francisco', 'USA'),
    ('Lucas Muller', 'lucas.m@example.de', '+49-30-1234', 'Berlin', 'Germany'),
    ('Sophia Sato', 'sophia.s@example.jp', '+81-3-9876', 'Tokyo', 'Japan');

    INSERT INTO "orders" ("customer_id", "order_date", "total_amount", "status") VALUES
    (1, '2024-02-10', 1549.49, 'Delivered'),
    (2, '2024-02-14', 748.99, 'Shipped'),
    (3, '2024-02-20', 499.00, 'Pending'),
    (4, '2024-02-22', 169.34, 'Delivered');

    INSERT INTO "order_items" ("order_id", "product_id", "quantity", "unit_price") VALUES
    (1, 1, 1, 1299.99),
    (1, 2, 1, 249.50),
    (2, 3, 1, 699.00),
    (2, 8, 1, 49.99),
    (3, 6, 1, 499.00),
    (4, 4, 1, 89.95),
    (4, 8, 1, 49.99);
    '''
    return db_mgr.execute_script(sql)

def load_hospital_dbms(db_mgr):
    sql = '''
    DROP TABLE IF EXISTS "appointments";
    DROP TABLE IF EXISTS "patients";
    DROP TABLE IF EXISTS "doctors";
    DROP TABLE IF EXISTS "hospital_depts";

    CREATE TABLE IF NOT EXISTS "hospital_depts" (
        "dept_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "dept_name" TEXT NOT NULL UNIQUE,
        "floor" INTEGER DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS "doctors" (
        "doctor_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "name" TEXT NOT NULL,
        "specialization" TEXT NOT NULL,
        "dept_id" INTEGER REFERENCES "hospital_depts"("dept_id"),
        "phone" TEXT,
        "fee" REAL DEFAULT 100.0
    );

    CREATE TABLE IF NOT EXISTS "patients" (
        "patient_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "name" TEXT NOT NULL,
        "age" INTEGER CHECK("age" >= 0),
        "gender" TEXT,
        "blood_group" TEXT,
        "contact" TEXT,
        "admission_date" TEXT
    );

    CREATE TABLE IF NOT EXISTS "appointments" (
        "appt_id" INTEGER PRIMARY KEY AUTOINCREMENT,
        "patient_id" INTEGER NOT NULL REFERENCES "patients"("patient_id"),
        "doctor_id" INTEGER NOT NULL REFERENCES "doctors"("doctor_id"),
        "appt_date" TEXT NOT NULL,
        "status" TEXT DEFAULT 'Scheduled',
        "diagnosis" TEXT
    );

    -- Seed Hospital
    INSERT INTO "hospital_depts" ("dept_name", "floor") VALUES
    ('Cardiology', 2),
    ('Neurology', 3),
    ('Orthopedics', 1),
    ('Pediatrics', 4);

    INSERT INTO "doctors" ("name", "specialization", "dept_id", "phone", "fee") VALUES
    ('Dr. Sarah Connor', 'Cardiologist', 1, '555-0111', 150.0),
    ('Dr. Gregory House', 'Diagnostician', 2, '555-0222', 250.0),
    ('Dr. James Wilson', 'Oncologist', 2, '555-0333', 200.0),
    ('Dr. Meredith Grey', 'General Surgeon', 3, '555-0444', 180.0);

    INSERT INTO "patients" ("name", "age", "gender", "blood_group", "contact", "admission_date") VALUES
    ('Michael Scott', 45, 'Male', 'O+', '555-1111', '2024-01-10'),
    ('Pam Beesly', 32, 'Female', 'A+', '555-2222', '2024-01-15'),
    ('Jim Halpert', 34, 'Male', 'AB+', '555-3333', '2024-02-01'),
    ('Dwight Schrute', 40, 'Male', 'B+', '555-4444', '2024-02-10');

    INSERT INTO "appointments" ("patient_id", "doctor_id", "appt_date", "status", "diagnosis") VALUES
    (1, 1, '2024-02-12 09:30', 'Completed', 'Mild Arrhythmia, prescribed rest'),
    (2, 2, '2024-02-15 11:00', 'Completed', 'Vitamin D deficiency'),
    (3, 4, '2024-03-01 14:00', 'Scheduled', 'Routine post-op checkup'),
    (4, 2, '2024-03-05 10:00', 'Scheduled', 'Concussion follow-up');
    '''
    return db_mgr.execute_script(sql)


import os

SAMPLES = {
    'university': {
        'name': 'University Management System',
        'loader': load_university_dbms,
        'filename': 'sample_university.db'
    },
    'ecommerce': {
        'name': 'E-Commerce & Retail Store',
        'loader': load_ecommerce_dbms,
        'filename': 'sample_ecommerce.db'
    },
    'hospital': {
        'name': 'Hospital Healthcare System',
        'loader': load_hospital_dbms,
        'filename': 'sample_hospital.db'
    }
}

def create_sample_database(sample_key):
    """Create sample database file in scratch directory and return its path"""
    from db_manager import DatabaseManager
    if sample_key not in SAMPLES:
        return None, f"Unknown sample key: {sample_key}"
    
    scratch_dir = os.path.dirname(os.path.abspath(__file__))
    sample_info = SAMPLES[sample_key]
    db_path = os.path.join(scratch_dir, sample_info['filename'])
    
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except Exception:
            pass
            
    mgr = DatabaseManager()
    success, msg = mgr.connect(db_path)
    if not success:
        return None, msg
        
    loader = sample_info['loader']
    res = loader(mgr)
    ok = res[0] if isinstance(res, (tuple, list)) else bool(res)
    err = None
    if not ok:
        if isinstance(res, (tuple, list)):
            err = res[-1] if len(res) > 1 else "Unknown error"
        else:
            err = str(res)
    mgr.disconnect()
    
    if not ok:
        return None, str(err)
        
    return db_path, None

