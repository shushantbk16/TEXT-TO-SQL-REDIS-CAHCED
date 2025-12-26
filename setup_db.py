import sqlite3

def create_database():
    conn=sqlite3.connect("sales_data.db")
    cursor=conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS Sales;")
    cursor.execute("DROP TABLE IF EXISTS Products;")

    cursor.execute("""CREATE TABLE Products(
    product_id INTEGER PRIMARY KEY,
    product_name TEXT,
    category TEXT,
    price_in_usd INTEGER);""")

    cursor.execute("""
    CREATE TABLE Sales (
        sale_id INTEGER PRIMARY KEY,
        product_id INTEGER,
        quantity_sold INTEGER,
        sale_date DATE,
        FOREIGN KEY(product_id) REFERENCES Products(product_id)
    );
    """)

    products = [
        (1, 'Laptop X1', 'Electronics', 1200),
        (2, 'Gaming Mouse', 'Electronics', 50),
        (3, 'Office Chair', 'Furniture', 150),
        (4, 'Standing Desk', 'Furniture', 400)
    ]
    cursor.executemany("INSERT INTO Products VALUES(?,?,?,?)", products)

    sales = [
        (101, 1, 2, '2023-01-15'), # Sold 2 Laptops
        (102, 2, 5, '2023-01-16'), # Sold 5 Mice
        (103, 1, 1, '2023-01-17'), # Sold 1 Laptop
        (104, 3, 10, '2023-02-01') # Sold 10 Chairs
    ]
    cursor.executemany("INSERT INTO Sales VALUES (?,?,?,?)", sales)
    conn.commit()
    print("DB created successfully")
    conn.close()


if __name__=="__main__":
    create_database()

