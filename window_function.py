import marimo

__generated_with = "0.23.5"
app = marimo.App(width="columns")


@app.cell(column=0, hide_code=True)
def _(mo):
    mo.md(r"""
    # WINDOW FUNCTION
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    In a normal SUM() with a GROUP BY, the rows are collapsed. In a Window Function, the "Window" defines which rows the function "sees" for the current row.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            *
        FROM sales_stats;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    A. The Running Total (The ORDER BY Window)
    This calculates a sum that grows as it moves down the list.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            employee_name, 
            sale_amount,
            SUM(sale_amount) OVER(ORDER BY sale_amount DESC) as running_total
        FROM sales_stats;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    B. The Regional Total (The PARTITION BY Window)
    This "resets" the calculation for every region. Alice and Bob will see the "North" total, while Charlie sees the "South" total.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            employee_name, 
            region, 
            sale_amount,
            SUM(sale_amount) OVER(PARTITION BY region) as total_for_this_region
        FROM sales_stats;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    C. Ranking (The RANK Function)
    This tells you who is #1, #2, etc., within their specific region.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            employee_name, 
            region, 
            sale_amount,
            RANK() OVER(PARTITION BY region ORDER BY sale_amount DESC) as regional_rank
        FROM sales_stats;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The "Compare to Yesterday" (LAG & LEAD)
    LAG lets you pull data from a previous row into your current row. This is perfect for calculating growth or finding the difference between the current sale and the one right above it.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            employee_name, 
            sale_amount,
            LAG(sale_amount) OVER(ORDER BY sale_amount DESC) as amount_of_person_above,
            sale_amount - LAG(sale_amount) OVER(ORDER BY sale_amount DESC) as gap_to_leader
        FROM sales_stats;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    How it works: LAG(sale_amount) looks one step back. For the top person (Charlie), it will be NULL because there is no one above him.

    LEAD: Does the exact opposite—it looks one step forward at the row below.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The Moving Average (Framing)
    Sometimes you don't want the total of everything; you want a "rolling" calculation. We use the ROWS clause to define exactly how many neighbors to look at.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            employee_name, 
            sale_amount,
            AVG(sale_amount) OVER(
                ORDER BY sale_amount DESC 
                ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING
            ) as sliding_avg
        FROM sales_stats 
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
           *
        FROM sales_stats;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING

    This creates a "sliding window" that includes the row above, the current row, and the row below based on the ORDER BY sale_amount DESC clause.Step-by-Step Calculation for Alice:
    The Sort Order: First, SQL sorts the data by sale_amount descending:
    Charlie: 800Alice: 500 <-- We are hereEdith: 400Bob: 300David: 200

    The Window Frame: For Alice, the "1 Preceding" is Charlie (800) and the "1 Following" is Edith (400).

    The Math: SQL takes those three values and averages them:$$\frac{800 + 500 + 400}{3} = \frac{1700}{3} = \mathbf{566.6667}$$

    Comparison: Why did Bob get 300.0000?

    If you look further down your table:The Frame: Bob's neighbors are Edith (400) and David (200).The Math:$$\frac{400 + 300 + 200}{3} = \frac{900}{3} = \mathbf{300.0000}$$

    Important Detail: The Edge Cases

    Notice Charlie (the top row). Since there is no "Preceding" row for the very first person, SQL only averages the current row and the one below:$$\frac{800 + 500}{2} = \mathbf{650.0000}$$
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Percentage of Total (SUM Ratio)

    Because window functions don't collapse rows, you can divide an individual value by the grand total in a single line.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT 
            employee_name, 
            region,
            sale_amount,
            -- Individual sale divided by the sum of ALL sales
            (sale_amount * 100.0 / SUM(sale_amount) OVER()) as percent_of_company_total
        FROM sales_stats;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Here is the breakdown of what is happening inside that calculation:

    The Components
    1. sale_amount:
       This is the value from the current row (e.g., Alice's 500).
    2. SUM(sale_amount) OVER(): This is the window function. Because the OVER() parentheses are empty, SQL defines the "window" as the entire table. It sums every single sale_amount in the table (which equals 2200) and places that total "behind the scenes" for every row.
    3. 100.0: We multiply by 100.0 to ensure the result is a percentage (like 22.7%) rather than a decimal (0.227), and the .0 ensures MySQL treats it as a float/decimal rather than an integer.

    ##### 2. The Logic Step-by-Step
    Let's look at Alice and Charlie from your results:

    For Alice:Her sale_amount is 500.The SUM(...) OVER() for the whole company is 2200.The math: $(500 / 2200) \times 100 = \mathbf{22.72\%}$

    For Charlie:His sale_amount is 800.The company total is still 2200.The math: $(800 / 2200) \times 100 = \mathbf{36.36\%}$
    """)
    return


@app.cell(column=1)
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
    DATABASE_URL = f"mysql+pymysql://avnadmin:{_password}@mysql-35ca400d-rakiraja7751841655-457d.i.aivencloud.com:10254/trading_system"
    engine = sqlalchemy.create_engine(DATABASE_URL, connect_args={'ssl': {'ssl-mode': 'preferred'}})
    return (engine,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Pre-Setup: Table Creations
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- Create the table with a Primary Key
        -- CREATE TABLE sales_stats (
        --     id INT AUTO_INCREMENT PRIMARY KEY,
        --     employee_name VARCHAR(50),
        --     region VARCHAR(50),
        --     sale_amount INT
        -- );
        """,
        output=False,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- DROP TABLE sales_stats
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- Insert sample data
        -- INSERT INTO sales_stats (employee_name, region, sale_amount) VALUES
        -- ('Alice', 'North', 500),
        -- ('Bob', 'North', 300),
        -- ('Charlie', 'South', 800),
        -- ('David', 'South', 200),
        -- ('Edith', 'North', 400);
        """,
        engine=engine
    )
    return


if __name__ == "__main__":
    app.run()
