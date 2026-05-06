import marimo

__generated_with = "0.23.5"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _():
    import os
    import sqlalchemy
    from dotenv import load_dotenv
    load_dotenv()

    _password = os.environ.get("MYSQL_PASSWORD")
    _username = os.environ.get("MYSQL_USERNAME")
    DATABASE_URL = f"mysql+pymysql://{_username}:{_password}@mysql-35ca400d-rakiraja7751841655-457d.i.aivencloud.com:10254/classicmodels"
    engine = sqlalchemy.create_engine(DATABASE_URL, connect_args={'ssl': {'ssl-mode': 'preferred'}})
    return engine, sqlalchemy


@app.cell
def _(engine, sqlalchemy):
    def execute_sql_file(filename:str):

        # 1. Read the SQL file
        with open(filename, "r") as f:
            # Use a better split to avoid issues with semicolons inside strings
            sql_file = f.read()
            # SQLAlchemy can't run multiple statements at once easily, 
            # so we split them by the semicolon
            commands = sql_file.split(';')

        # 2. Execute each command
        with engine.connect() as connection:
            for command in commands:
                clean_command = command.strip()
                if clean_command:
                    try:
                        connection.execute(sqlalchemy.text(clean_command))
                        # Commit if your version of SQLAlchemy doesn't auto-commit
                        connection.commit() 
                    except Exception as e:
                        print(f"Skipping command due to error: {e}")
        return print("Import complete!")


    return (execute_sql_file,)


@app.cell
def _(execute_sql_file):
    execute_sql_file("mysqlsampledatabase.sql")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    CREATE TABLE members (
        member_id INT AUTO_INCREMENT,
        name VARCHAR(100),
        PRIMARY KEY (member_id)
    );

    CREATE TABLE committees (
        committee_id INT AUTO_INCREMENT,
        name VARCHAR(100),
        PRIMARY KEY (committee_id)
    );
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        INSERT INTO members(name)
        VALUES('John'),('Jane'),('Mary'),('David'),('Amelia');
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        INSERT INTO committees(name)
        VALUES('John'),('Mary'),('Amelia'),('Joe');
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        select * from committees
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT * FROM members
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # MySQL INNER JOIN
    The inner join clause joins two tables based on a condition which is known as a join predicate.
    The inner join clause compares each row from the first table with every row from the second table.
    If values from both rows satisfy the join condition, the inner join clause creates a new row whose column contains all columns of the two rows from both tables and includes this new row in the result set. In other words, the inner join clause includes only matching rows from both tables.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2019/08/mysql-join-inner-join.png)
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT
            *
        FROM
            members m
            inner join committees c using (name)
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT
            m.member_id,
            m.name AS member,
            c.committee_id,
            c.name AS committee
        FROM
            members m
            INNER JOIN committees c ON c.name = m.name;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # MySQL LEFT JOIN clause
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Similar to an inner join, a left join also requires a join predicate. When joining two tables using a left join, the concepts of left and right tables are introduced.

    The left join selects data starting from the left table. For each row in the left table, the left join compares with every row in the right table.

    If the values in the two rows satisfy the join condition, the left join clause creates a new row whose columns contain all columns of the rows in both tables and includes this row in the result set.

    If the values in the two rows are not matched, the left join clause still creates a new row whose columns contain columns of the row in the left table and NULL for columns of the row in the right table.

    In other words, the left join selects all data from the left table whether there are matching rows exist in the right table or not.

    In case there are no matching rows from the right table found, the left join uses NULLs for columns of the row from the right table in the result set.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2019/08/mysql-join-left-join.png)
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            m.member_id, 
            m.name AS member, 
            c.committee_id, 
            c.name AS committee
        FROM
            members m
        LEFT JOIN committees c USING(name);
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            m.member_id, 
            m.name AS member, 
            IFNULL(c.committee_id, 0) AS committee_id, 
            IFNULL(c.name, 'N/A') AS committee 
        FROM members m 
        LEFT JOIN committees c USING (name);
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    To find members who are not the committee members, you add a WHERE clause and IS NULL operator as follows:
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
        *
        FROM members m 
        LEFT JOIN committees c USING (name) WHERE c.committee_id IS NULL;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2019/08/mysql-join-left-join-only-rows-in-the-left-table.png)
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
        *
        FROM members m
        LEFT JOIN committees c USING (name) WHERE c.committee_id IS NOT NULL;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # MySQL RIGHT JOIN clause
    The right join clause is similar to the left join clause except that the treatment of left and right tables is reversed. The right join starts selecting data from the right table instead of the left table.

    The right join clause selects all rows from the right table and matches rows in the left table. If a row from the right table does not have matching rows from the left table, the column of the left table will have NULL in the final result set.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    SELECT column_list
    FROM table_1
    RIGHT JOIN table_2 ON join_condition;
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    SELECT column_list
    FROM table_1
    RIGHT JOIN table_2 USING (column_name);
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
           *
        FROM
            members
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
           *
        FROM
            committees
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Left Join Output:
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
           *
        FROM
            members m
        RIGHT JOIN committees c USING(name);
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            m.member_id, 
            m.name AS member, 
            c.committee_id, 
            c.name AS committee
        FROM
            members m
        LEFT JOIN committees c on c.name = m.name;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Right Join Outout:
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            m.member_id, 
            m.name AS member, 
            c.committee_id, 
            c.name AS committee
        FROM
            members m
        RIGHT JOIN committees c on c.name = m.name;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2019/08/mysql-join-right-join.png)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    To find the committee members who are not in the members table, you use this query:
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            m.member_id, 
            m.name AS member, 
            c.committee_id, 
            c.name AS committee
        FROM
            members m
        RIGHT JOIN committees c USING(name)
        WHERE m.member_id IS NULL;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    This Venn diagram illustrates how to use the right join to select data that exists only in the right table:
    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2019/08/mysql-join-right-join-only-rows-in-the-right-table.png)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # MySQL CROSS JOIN clause
    Unlike the inner join, left join, and right join, the cross join clause does not have a join condition.
    The cross join makes a Cartesian product of rows from the joined tables. The cross join combines each row from the first table with every row from the right table to make the result set.
    Suppose the first table has n rows and the second table has m rows. The cross-join that joins the tables will return nxm rows.

    The following shows the syntax of the cross-join clause:
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT select_list
        FROM table_1
        CROSS JOIN table_2;
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            m.member_id, 
            m.name AS member, 
            c.committee_id, 
            c.name AS committee
        FROM
            members m
        CROSS JOIN committees c;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The cross join is useful for generating planning data. For example, you can carry the sales planning by using the cross join of customers, products, and years.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # MySQL INNER JOIN examples
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2011/05/MySQL-INNER-JOIN-Venn-Diagram.png)
    """)
    return


@app.cell(hide_code=True)
def table(mo):
    mo.md(r"""
    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2019/08/products-productlines-tables.png)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    In this diagram, the table products has the column productLine that references the column  productline of the table productlines . The column productLine in the table products is called the foreign key column.

    Typically, you join tables that have foreign key relationships like the  productlines and products tables.

    Suppose you want to get:

    The productCode and productName from the products table.
    The textDescription of product lines from the productlines table.
    """)
    return


@app.cell(hide_code=True)
def setup_product_table(mo):
    mo.md(r"""
    insert values to the products table using file 'insert_products.sql'
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT * FROM products;
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT * FROM productlines;
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            productCode, 
            productName, 
            textDescription
        FROM
            products t1
        INNER JOIN productlines t2 
            ON t1.productline = t2.productline;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Same result as above
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT productCode, productName, textDescription FROM products pd 
            INNER JOIN productlines pl USING(productline)
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## MySQL INNER JOIN with GROUP BY clause example
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    See the following orders and orderdetails tables:

    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2019/08/orders-orderdetails-table.png)

    This query returns the order number, order status, and total sales from the orders and orderdetails tables using the INNER JOIN clause with the GROUP BYclause:
    """)
    return


@app.cell
def _(execute_sql_file):
    execute_sql_file("insert_orders.sql")
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- delete from orders
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT * FROM orders
        """,
        engine=engine
    )
    return


@app.cell
def _(execute_sql_file):
    execute_sql_file("insert_orderdetails.sql")
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT * FROM orderdetails
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT t1.orderNumber, t1.status,  
            SUM(quantityOrdered * priceEach) total_amount
            FROM orders t1 INNER JOIN orderdetails t2 
            ON t1.orderNumber = t2.orderNumber
        GROUP BY t1.orderNumber
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT orderNumber, orderDate,  
            SUM(quantityOrdered * priceEach) total_amount
            FROM orders INNER JOIN orderdetails
            using(orderNumber)
        GROUP BY orderNumber
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## MySQL INNER JOIN – join three tables example
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2019/08/products-orders-orderdetails-tables.png)
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT orderNumber, productName, orderLineNumber, quantityOrdered, priceEach, (quantityOrdered * priceEach) Total

            FROM orders 
            INNER JOIN orderdetails using(orderNumber)
        INNER JOIN products using (productCode)
        ORDER BY orderNumber,orderLineNumber;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## MySQL INNER JOIN – join four tables
    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2019/08/orders-orderdetails-products-customers-tables.png)
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT
            customerNumber,
            orderNumber,
            orderDate,
            customerName,
            orderLineNumber,
            productName,
            quantityOrdered,
            priceEach
        FROM
            orders
        INNER JOIN orderdetails 
            USING (orderNumber)
        INNER JOIN products 
            USING (productCode)
        INNER JOIN customers 
            USING (customerNumber)
        ORDER BY 
            orderNumber, 
            orderLineNumber;
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT
            customerNumber,
            orderNumber,
            orderDate,
            customerName,
            orderLineNumber,
            productName,
            quantityOrdered,
            priceEach
        FROM
            orders
        INNER JOIN orderdetails 
            USING (orderNumber)
        INNER JOIN products 
            USING (productCode)
        INNER JOIN customers 
            USING (customerNumber)
            WHERE customerNumber = 363
            ORDER BY 
            orderNumber, 
            orderLineNumber;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## MySQL INNER JOIN using other operators

    In addition to the equal operator (=), you can use other operators such as greater than ( >), less than ( <), and not-equal ( <>) operator to form the join condition.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            orderNumber, 
            productName, 
            msrp, 
            priceEach
        FROM
            products p
        INNER JOIN orderdetails o 
           ON p.productcode = o.productcode
              AND p.msrp > o.priceEach
        WHERE
            p.productcode = 'S10_1678';
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # MySQL LEFT JOIN clause examples
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            select_list
        FROM
            t1
        LEFT JOIN t2 ON 
            join_condition;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    When you use the LEFT JOIN clause, the concepts of the left table (t1) and the right table (t2) come into play within the syntax.

    The LEFT JOIN clause selects data starting from the left table (t1), matching each row from the left table (t1) with every corresponding row from the right table(t2) based on the join_condition.

    If the rows from both tables satisfy the join condition, the left join combines columns from both tables into a new row and includes this new row in the result rows.

    If a row from the left table (t1) does not match with any row from the right table(t2), the left join still combines columns of rows from both tables into a new row and includes the new row in the result set. However, it fills in the columns of the row from the right table with the NULL values.

    In essence, the LEFT JOIN returns all rows from the left table, irrespective of whether a matching row from the right table exists or not.

    In the absence of a match, the columns of the row from the right table will be filled with NULL values.

    The following Venn diagram helps you visualize how the LEFT JOIN clause works
    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2011/05/mysql-left-join-Venn-diagram.png)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1) Using MySQL LEFT JOIN clause to join two tables
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2019/08/customers-orders.png)
    Each customer can have zero or more orders, whereas each order must belong to one customer.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT customerNumber,
            customerName,
            orderNumber,
            status
            FROM customers 
            LEFT JOIN orders using(customerNumber)
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT count(*)
            FROM customers 
            LEFT JOIN orders using(customerNumber)
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    list customers have order
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT COUNT(*)
            FROM customers 
            LEFT JOIN orders using(customerNumber)
        WHERE orderNumber IS NOT NULL
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    list customers dont have any order
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT COUNT(*)
            FROM customers 
            LEFT JOIN orders using(customerNumber)
        WHERE orderNumber IS NULL
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Verify order must belong to one customer.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT customerNumber,
            customerName,
            orderNumber,
            status
            FROM orders 
            LEFT JOIN customers using(customerNumber)
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT count(*)
            FROM orders 
            LEFT JOIN customers using(customerNumber) WHERE customerNumber IS NULL
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Using MySQL LEFT JOIN to join three tables
    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2019/08/payments-customers-employees.png)
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            lastName as e_lastName, 
            firstName as e_firstName, 
            customerName, 
            checkNumber, 
            amount
        FROM
            employees
        LEFT JOIN customers ON 
            employeeNumber = salesRepEmployeeNumber
        LEFT JOIN payments ON 
            payments.customerNumber = customers.customerNumber
        ORDER BY 
            customerName, 
            checkNumber;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    find out those employe dont have customers related
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            lastName as e_lastName, 
            firstName as e_firstName, 
            customerName, 
            checkNumber, 
            amount
        FROM
            employees
        LEFT JOIN customers ON 
            employeeNumber = salesRepEmployeeNumber
        LEFT JOIN payments ON 
            payments.customerNumber = customers.customerNumber
            WHERE customerName is null
            ORDER BY customerName, checkNumber;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    find out only those employe have customers related
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            lastName as e_lastName, 
            firstName as e_firstName, 
            customerName, 
            checkNumber, 
            amount
        FROM
            employees
        LEFT JOIN customers ON 
            employeeNumber = salesRepEmployeeNumber
        LEFT JOIN payments ON 
            payments.customerNumber = customers.customerNumber
            WHERE customerName is not null
            ORDER BY customerName, checkNumber;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    find out only those employe have customers but they didn't did payment yet
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            lastName as e_lastName, 
            firstName as e_firstName, 
            customerName, 
            checkNumber, 
            amount
        FROM
            employees
        LEFT JOIN customers ON 
            employeeNumber = salesRepEmployeeNumber
        LEFT JOIN payments ON 
            payments.customerNumber = customers.customerNumber
            WHERE customerName is not null and checkNumber is null
            ORDER BY customerName, checkNumber;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # MySQL RIGHT JOIN clause examples
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Introduction to MySQL RIGHT JOIN clause

    MySQL RIGHT JOIN is similar to LEFT JOIN, except that the treatment of the joined tables is reversed.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            select_list
        FROM t1
        RIGHT JOIN t2 ON 
            join_condition;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    In this syntax:

    - The t1 is the left table and t2 is the right table.
    - The join_condition specifies the rule for matching rows from both tables.

    If the join_condition uses the equal operator (=) and the joined columns of both tables have the same name, and you can use the USING syntax like this:
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            select_list
        FROM t1
        RIGHT JOIN t2 USING(column_name);
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    How the RIGHT JOIN works.

    The RIGHT JOIN starts selecting data from the right table (t2). It matches each row from the right table with every row from the left table. If both rows cause the join condition to evaluate to TRUE, the RIGHT JOIN combines columns of these rows into a new row and includes this new row in the result set.

    If a row from the right table does not have a matching row from the left table, the RIGHT JOIN combines columns of rows from the right table with NULL values for all columns of the right table into a new row and include this row in the result set.

    In other words, the RIGHT JOIN returns all rows from the right table regardless of having matching rows from the left table or not.

    It’s important to emphasize that RIGHT JOIN and LEFT JOIN clauses are functionally equivalent, and they can replace each other as long as the table order is reversed.

    Notice that the RIGHT OUTER JOIN is a synonym for RIGHT JOIN. Therefore, you can use them interchangeably.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ![alt](https://www.mysqltutorial.org/wp-content/uploads/2019/08/customers-employees.png)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The column salesRepEmployeeNumber in the table customers links to the column employeeNumber in the employees table.

    A sales representative, or an employee, may be in charge of zero or more customers. And each customer is taken care of by zero or one sales representative.

    If the value in the column salesRepEmployeeNumber is NULL, which means the customer does not have any sales representative.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1) Simple MySQL RIGHT JOIN example
    This statement uses the RIGHT JOIN clause join the table customers with the table employees.
    """)
    return


@app.cell(hide_code=True)
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            employeeNumber, 
            customerNumber
        FROM
            customers
        RIGHT JOIN employees 
            ON salesRepEmployeeNumber = employeeNumber
        ORDER BY 
        	employeeNumber;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    In this example:

    - The RIGHT JOIN returns all rows from the table employees whether rows in the table employees have matching values in the column salesRepEmployeeNumber of the table customers.
    - If a row from the table employees has no matching row from the table customers , the RIGHT JOIN uses NULL for the customerNumber column.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2) Using MySQL RIGHT JOIN to find unmatching rows
    The following statement uses the RIGHT JOIN clause to find employees who are not in charge of any customers:
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            employeeNumber, 
            customerNumber
        FROM
            customers
        RIGHT JOIN employees ON 
        	salesRepEmployeeNumber = employeeNumber
        WHERE customerNumber is NULL
        ORDER BY employeeNumber;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Summary
    - MySQL RIGHT JOIN allows you to query data from two or more related tables.
    - The RIGHT JOIN starts selecting rows from the right table. It always returns rows from the right table whether or not there are matching rows in the left table.
    - The RIGHT OUTER JOIN is the synonym of the RIGHT JOIN.
    """)
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
