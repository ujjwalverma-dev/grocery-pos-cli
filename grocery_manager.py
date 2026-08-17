import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "root")
DB_NAME = os.getenv("DB_NAME", "grocery")


def get_connection():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME
    )


# -------------------------
# 1. Add Product
# -------------------------
def add_product():
    name = input("Enter product name: ").strip()
    if name == "":
        print("Name cannot be empty.")
        return

    try:
        price = float(input("Enter price: ").strip())
        qty = int(input("Enter quantity: ").strip())
    except Exception as e:
        print("Invalid number.")
        print(f"Error: {e}")
        return

    db = get_connection()
    cur = db.cursor()
    try:
        cur.execute(
            "INSERT INTO product (name, price, quantity) VALUES (%s, %s, %s)",
            (name, price, qty)
        )
        db.commit()
        print("Product added successfully.")
    except Exception as e:
        print("Error adding product.")
        print(f"Error: {e}")
    finally:
        cur.close()
        db.close()


# -------------------------
# 2. Update Product
# -------------------------
def update_product():
    try:
        pid = int(input("Enter product ID to update: ").strip())
    except Exception as e:
        print("Invalid ID.")
        print(f"Error: {e}")
        return

    db = get_connection()
    cur = db.cursor()
    try:
        cur.execute(
            "SELECT name, price, quantity FROM product WHERE product_id=%s",
            (pid,)
        )
        row = cur.fetchone()

        if not row:
            print("Product not found.")
            return

        print("Current:", row)

        new_price = input(
            "Enter new price (leave empty to keep): "
        ).strip()

        new_qty = input(
            "Enter new quantity (leave empty to keep): "
        ).strip()

        price = float(new_price) if new_price != "" else row[1]
        qty = int(new_qty) if new_qty != "" else row[2]

        cur.execute(
            "UPDATE product SET price=%s, quantity=%s WHERE product_id=%s",
            (price, qty, pid)
        )

        db.commit()
        print("Product updated.")

    except Exception as e:
        print("Error updating product.")
        print(f"Error: {e}")
    finally:
        cur.close()
        db.close()


# -------------------------
# 3. View Products
# -------------------------
def view_products():
    db = get_connection()
    cur = db.cursor()
    try:
        cur.execute("SELECT * FROM product ORDER BY product_id")
        rows = cur.fetchall()

        if not rows:
            print("No products available.")
            return

        print("\nID  | Name | Price | Qty")

        for r in rows:
            print(
                r[0],
                "|",
                r[1],
                "|",
                "{:.2f}".format(r[2]),
                "|",
                r[3]
            )

    except Exception as e:
        print("Error fetching products.")
        print(f"Error: {e}")
    finally:
        cur.close()
        db.close()


# -------------------------
# 4. Sell Product
# -------------------------
def sell_product():
    try:
        pid = int(input("Enter product ID: ").strip())
        qty = int(input("Enter quantity to sell: ").strip())
    except Exception as e:
        print("Invalid input for ID or quantity.")
        print(f"Error: {e}")
        return

    db = get_connection()
    cur = db.cursor()
    try:
        cur.execute(
            "SELECT name, price, quantity FROM product WHERE product_id=%s",
            (pid,)
        )

        row = cur.fetchone()

        if not row:
            print("Product not found.")
            return

        name = row[0]
        price = float(row[1])
        stock = int(row[2])

        if stock < qty:
            print("Not enough stock. Available:", stock)
            return

        customer = input("Enter customer name: ").strip()

        if customer == "":
            customer = "Walk-in Customer"

        # discount
        try:
            discount = float(
                input("Enter discount % (0 if none): ").strip()
            )

            if discount < 0:
                print("Discount cannot be negative.")
                return

        except Exception as e:
            print("Invalid discount. Use numbers only.")
            print(f"Error: {e}")
            return

        total_before = round(price * qty, 2)
        discount_amount = round(
            total_before * discount / 100.0,
            2
        )
        total_after = round(
            total_before - discount_amount,
            2
        )

        # Insert sale
        cur.execute(
            "INSERT INTO sale "
            "(product_id, quantity_sold, total_price, "
            "customer_name, discount_percent) "
            "VALUES (%s, %s, %s, %s, %s)",
            (
                pid,
                qty,
                total_after,
                customer,
                discount
            )
        )

        # Update stock
        new_stock = stock - qty

        cur.execute(
            "UPDATE product SET quantity=%s WHERE product_id=%s",
            (new_stock, pid)
        )

        db.commit()

        # Print receipt
        print("\n-----------------------------")
        print("         GROCERY BILL")
        print("-----------------------------")
        print("Customer:", customer)
        print("Product :", name)
        print("Qty     :", qty)
        print("Price   : ₹{:.2f}".format(price))
        print("Total   : ₹{:.2f}".format(total_before))
        print(
            "Discount: {}% (-₹{:.2f})".format(
                "{:.2f}".format(discount),
                discount_amount
            )
        )
        print("Amount  : ₹{:.2f}".format(total_after))
        print("-----------------------------")
        print("Thank you!")
        print("-----------------------------\n")

        # low stock alert
        if new_stock < 5:
            print(
                "⚠ ALERT: Low Stock for '{}'. Remaining: {}".format(
                    name,
                    new_stock
                )
            )

    except Exception as e:
        print("Error during sale:", e)
    finally:
        cur.close()
        db.close()


# -------------------------
# 5. View Low Stock
# -------------------------
def view_low_stock():
    try:
        limit = int(
            input("Show items below quantity: ").strip()
        )
    except Exception as e:
        print("Invalid number.")
        print(f"Error: {e}")
        return

    db = get_connection()
    cur = db.cursor()
    try:
        cur.execute(
            "SELECT product_id, name, quantity "
            "FROM product WHERE quantity < %s",
            (limit,)
        )

        rows = cur.fetchall()

        if not rows:
            print("No low stock items.")
            return

        print("\nLOW STOCK ITEMS:")

        for r in rows:
            print(
                r[0],
                "|",
                r[1],
                "| Qty:",
                r[2]
            )

    except Exception as e:
        print("Error.")
        print(f"Error: {e}")
    finally:
        cur.close()
        db.close()


# -------------------------
# 6. View Sales Record
# -------------------------
def view_sales():
    db = get_connection()
    cur = db.cursor()
    try:
        cur.execute(
            "SELECT sale.sale_id, product.name, "
            "sale.quantity_sold, sale.total_price, "
            "sale.customer_name, sale.discount_percent "
            "FROM sale, product "
            "WHERE sale.product_id = product.product_id "
            "ORDER BY sale.sale_id"
        )

        rows = cur.fetchall()

        if not rows:
            print("No sales yet.")
            return

        print("\nSALE HISTORY:")
        print(
            "ID | Product | Qty | Total | Customer | Discount%"
        )

        for r in rows:
            print(
                r[0],
                "|",
                r[1],
                "|",
                r[2],
                "|",
                "{:.2f}".format(r[3]),
                "|",
                r[4],
                "|",
                "{:.2f}".format(r[5])
            )

    except Exception as e:
        print("Error viewing sales.")
        print(f"Error: {e}")
    finally:
        cur.close()
        db.close()


# -------------------------
# 7. Total Revenue
# -------------------------
def view_revenue():
    db = get_connection()
    cur = db.cursor()
    try:
        cur.execute("SELECT SUM(total_price) FROM sale")
        row = cur.fetchone()

        total = row[0] if row[0] is not None else 0

        print(
            "\nTotal Revenue Earned: ₹{:.2f}".format(total)
        )

    except Exception as e:
        print("Error calculating revenue.")
        print(f"Error: {e}")
    finally:
        cur.close()
        db.close()


# -------------------------
# 8. Delete Product
# -------------------------
def delete_product():
    try:
        pid = int(
            input("Enter product ID: ").strip()
        )
    except Exception as e:
        print("Invalid ID.")
        print(f"Error: {e}")
        return

    db = get_connection()
    cur = db.cursor()

    try:
        cur.execute(
            "SELECT name FROM product WHERE product_id=%s",
            (pid,)
        )

        row = cur.fetchone()

        if not row:
            print("Product not found.")
            return

        confirm = input(
            "Delete '" + row[0] + "' ? (y/n): "
        ).strip().lower()

        if confirm != "y":
            print("Cancelled.")
            return

        # Delete related sales first
        cur.execute(
            "DELETE FROM sale WHERE product_id=%s",
            (pid,)
        )

        # Delete the product
        cur.execute(
            "DELETE FROM product WHERE product_id=%s",
            (pid,)
        )

        # -------------------------------------------------
        # Renumber product IDs after the deleted product
        # -------------------------------------------------

        # Temporarily make IDs negative to avoid
        # PRIMARY KEY duplicate conflicts.
        cur.execute(
            "UPDATE product "
            "SET product_id = -product_id "
            "WHERE product_id > %s",
            (pid,)
        )

        # Shift product IDs down by 1
        cur.execute(
            "UPDATE product "
            "SET product_id = -product_id - 1 "
            "WHERE product_id < 0"
        )

        # -------------------------------------------------
        # Update corresponding product IDs in sales table
        # -------------------------------------------------

        # Temporarily make sales product IDs negative.
        cur.execute(
            "UPDATE sale "
            "SET product_id = -product_id "
            "WHERE product_id > %s",
            (pid,)
        )

        # Shift sales product IDs down by 1
        cur.execute(
            "UPDATE sale "
            "SET product_id = -product_id - 1 "
            "WHERE product_id < 0"
        )

        # -------------------------------------------------
        # Reset AUTO_INCREMENT
        # -------------------------------------------------

        cur.execute(
            "SELECT COALESCE(MAX(product_id), 0) + 1 "
            "FROM product"
        )

        next_id = cur.fetchone()[0]

        cur.execute(
            "ALTER TABLE product AUTO_INCREMENT = %s",
            (next_id,)
        )

        db.commit()

        print("Product deleted.")
        print("Product IDs have been renumbered.")

    except Exception as e:
        db.rollback()
        print("Error deleting product:", e)

    finally:
        cur.close()
        db.close()


# -------------------------
# MAIN MENU
# -------------------------
def main_menu():
    while True:
        print("\n=== Grocery Store Manager ===")
        print("1. Add Product")
        print("2. Update Product")
        print("3. View Products")
        print("4. Sell Product")
        print("5. View Low Stock")
        print("6. View Sales")
        print("7. Delete Product")
        print("8. View Total Revenue")
        print("0. Exit")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_product()

        elif choice == "2":
            update_product()

        elif choice == "3":
            view_products()

        elif choice == "4":
            sell_product()

        elif choice == "5":
            view_low_stock()

        elif choice == "6":
            view_sales()

        elif choice == "7":
            delete_product()

        elif choice == "8":
            view_revenue()

        elif choice == "0":
            print("Goodbye!")
            break

        else:
            print("Invalid choice.")


if __name__ == "__main__":
    print("Welcome — Grocery Store Manager")
    main_menu()
