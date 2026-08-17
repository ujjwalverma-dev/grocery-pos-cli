# Grocery Store Manager

Grocery Store Manager is a lightweight Python command-line interface (CLI) application designed for managing grocery store inventory and processing customer sales using a MySQL database backend. It allows store managers to perform core operations such as adding, updating, viewing, and deleting products (with automatic ID renumbering), recording item sales with optional percentage discounts, generating printable receipts, monitoring low-stock alerts, viewing transaction histories, and calculating total revenue.

---

## Database Setup & Schema

Ensure you have MySQL installed and running. Create a database (e.g., `grocery`) and execute the following SQL DDL statements to set up the required `product` and `sale` tables:

```sql
CREATE DATABASE IF NOT EXISTS grocery;
USE grocery;

-- Table 1: product
CREATE TABLE IF NOT EXISTS product (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    quantity INT NOT NULL
);

-- Table 2: sale
CREATE TABLE IF NOT EXISTS sale (
    sale_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    quantity_sold INT NOT NULL,
    total_price DECIMAL(10, 2) NOT NULL,
    customer_name VARCHAR(255) DEFAULT 'Walk-in Customer',
    discount_percent DECIMAL(5, 2) DEFAULT 0.00,
    FOREIGN KEY (product_id) REFERENCES product(product_id) ON DELETE CASCADE
);
```

---

## Setup Instructions

1. **Clone the Repository**
   ```bash
   git clone https://github.com/your-username/grocery-store-manager.git
   cd grocery-store-manager
   ```

2. **Configure Environment Variables**
   Copy `.env.example` to create a local `.env` file:
   ```bash
   cp .env.example .env
   ```
   Open `.env` and configure your MySQL database connection credentials:
   ```env
   DB_HOST=localhost
   DB_USER=root
   DB_PASS=your_mysql_password
   DB_NAME=grocery
   ```

3. **Install Dependencies**
   Install the required Python packages using `requirements.txt`:
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run

Execute the application script using Python:

```bash
python grocery_manager.py
```
