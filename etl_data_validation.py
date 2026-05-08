import marimo

__generated_with = "0.23.5"
app = marimo.App(width="full")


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
    DATABASE_URL = f"mysql+pymysql://avnadmin:{_password}@mysql-35ca400d-rakiraja7751841655-457d.i.aivencloud.com:10254/trading_system"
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


    return


@app.cell
def _():
    # execute_sql_file("mysqlsampledatabase.sql")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    simplified technical scenario based on the architecture described in the job description. We will look at how data exists in the OMS (Source) versus how it appears in the Data Warehouse (Target).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    1. The Schema (The "Blueprints")
    In a trading environment, your schema must support versioning to track changes over time.

    A. Source System (OMS/EMS)
    This represents the live state of a trade.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        CREATE TABLE OMS_Trades (
            TradeID VARCHAR(50) PRIMARY KEY, -- Unique Trade Identifier
            Symbol VARCHAR(10),              -- e.g., 'AAPL'
            Quantity INT,
            Price DECIMAL(18, 4),
            Side VARCHAR(10),                -- 'BUY' or 'SELL'
            Status VARCHAR(20),              -- 'NEW', 'FILLED', 'CANCELLED'
            LastUpdated DATETIME
        );
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Populate the Source System (OMS_Trades)
    In the OMS, you generally only see the current live state of a trade.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        INSERT INTO OMS_Trades (TradeID, Symbol, Quantity, Price, Side, Status, LastUpdated)
        VALUES 
            ('T101', 'MSFT', 100, 420.50, 'BUY', 'FILLED', '2026-05-07 09:05:00'),
            ('T102', 'AAPL', 50, 190.25, 'SELL', 'NEW', '2026-05-07 09:10:00'),
            ('T103', 'TSLA', 10, 175.00, 'BUY', 'CANCELLED', '2026-05-07 09:15:00'),
            ('T999', 'GOOGL', 25, 140.00, 'BUY', 'FILLED', '2026-05-07 10:00:00');
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        select * from OMS_Trades;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    B. Target System (Snowflake/Databricks - SCD Type 2)This stores the history of the trade. Every time a trade is updated in the OMS, a new row is added here.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        CREATE TABLE Warehouse_Trades (
            SurrogateKey INT PRIMARY KEY,    -- Internal ID for versioning
            TradeID VARCHAR(50),             -- Business ID from OMS
            Symbol VARCHAR(10),
            Quantity INT,
            Price DECIMAL(18, 4),
            Status VARCHAR(20),
            IsActive BOOLEAN,                -- TRUE for the current version
            ValidFrom DATETIME,              -- When this version started
            ValidTo DATETIME                 -- When this version was replaced
        );
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Populate the Target System (Warehouse_Trades)

    The Warehouse uses SCD Type 2 logic, meaning we keep the history of changes. Notice how TradeID T101 has two entries to show its journey from 'NEW' to 'FILLED'.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- History for T101 (Version 1: The original 'NEW' state)
        INSERT INTO Warehouse_Trades (SurrogateKey, TradeID, Symbol, Quantity, Price, Status, IsActive, ValidFrom, ValidTo) VALUES
        (1, 'T101', 'MSFT', 100, 420.50, 'NEW', FALSE, '2026-05-07 09:00:00', '2026-05-07 09:05:00'),
        -- History for T101 (Version 2: The current 'FILLED' state)
        (2, 'T101', 'MSFT', 100, 420.50, 'FILLED', TRUE, '2026-05-07 09:05:00', NULL),
        (3, 'T102', 'AAPL', 50, 190.25, 'NEW', TRUE, '2026-05-07 09:10:00', NULL),
        -- Current state for T103
        (4, 'T103', 'TSLA', 10, 175.00, 'CANCELLED', TRUE, '2026-05-07 09:15:00', NULL),
        -- DATA CORRUPTION SIMULATION (T104)
        -- Price in OMS is 150.00, but ETL pushed 15.00 (Decimal error)
        (5, 'T104', 'NVDA', 10, 15.00, 'FILLED', TRUE, '2026-05-07 09:30:00', NULL);
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT * FROM Warehouse_Trades;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Data Validation Queries (The "Profiling")
    As an SDET, you would write these queries to verify reconciliation and integrity.

    ### A. Reconciliation: Check for "Breaks"

    This query identifies any trades that exist in the OMS but failed to reach the Warehouse (Completeness check).
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT o.TradeID OMS_Trade, w.TradeID Warehouse_Trade
        FROM OMS_Trades o
        LEFT JOIN Warehouse_Trades w ON o.TradeID = w.TradeID
        -- WHERE w.TradeID IS NULL;
        -- If this returns rows, your ETL pipeline is dropping data.
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### B. Attribute Validation: Price Mismatch

    This query ensures the data wasn't corrupted during the move (Accuracy check).
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT o.TradeID, o.Price AS OMS_Price, w.Price AS WH_Price
        FROM OMS_Trades o
        JOIN Warehouse_Trades w ON o.TradeID = w.TradeID
        WHERE w.IsActive = TRUE 
          AND o.Price <> w.Price;
        -- Ensures the 'Current' version in the Warehouse matches the live OMS.
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT count(*)
        FROM OMS_Trades o
        JOIN Warehouse_Trades w ON o.TradeID = w.TradeID
        WHERE w.IsActive = TRUE 
          AND o.Price <> w.Price;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### C. SCD Logic: History Integrity
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    There are 8 primary types of Slowly Changing Dimensions (SCD), traditionally numbered 0 through 7.

    While Type 1 and Type 2 are the industry standards you'll see in 90% of data warehouses, the other types exist to handle specific historical tracking and performance needs.

    Type 0 - Retain Original
    Type 1 - Overwrite
    Type 2 - Full History
    Type 3 - Limited History
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Type 0: Retain Original
    Used for data that never changes once it is recorded, such as a "Trade Date" or "Original Account ID."
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- Scenario: The 'TradeDate' must remain the same regardless of status updates.
        CREATE TABLE Warehouse_Trades_Type0 (
            TradeID VARCHAR(50) PRIMARY KEY,
            Symbol VARCHAR(10),
            TradeDate DATETIME -- This value is written once and never updated.
        );
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Type 1: Overwrite
    The simplest form where you overwrite old data with new data. There is no history; you only see the current state.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        CREATE TABLE Warehouse_Trades_Type1 (
            TradeID VARCHAR(50) PRIMARY KEY, -- No Surrogate Key needed for Type 1
            Symbol VARCHAR(10),
            Quantity INT,
            Price DECIMAL(18, 4),
            Status VARCHAR(20),
            LastUpdated DATETIME -- We track when it was last changed, but overwrite the data
        );
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        INSERT INTO Warehouse_Trades_Type1 (TradeID, Symbol, Quantity, Price, Status, LastUpdated)
        VALUES ('T101', 'MSFT', 100, 420.50, 'NEW', '2026-05-07 09:00:00');
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        UPDATE Warehouse_Trades_Type1 
        SET Status = 'FILLED', 
            LastUpdated = '2026-05-07 09:05:00' 
        WHERE TradeID = 'T101';
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- Verification: You will only see ONE row for T101 with the status 'FILLED'.
        SELECT * FROM Warehouse_Trades_Type1 WHERE TradeID = 'T101';
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #### Type 2: Full History
    This query checks if any trade has more than one "Active" record (Logical consistency check).
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT *
        FROM Warehouse_Trades
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT TradeID, COUNT(*) 
        FROM Warehouse_Trades 
        WHERE IsActive = TRUE 
        GROUP BY TradeID 
        HAVING COUNT(*) > 1;
        -- If this returns data, your SCD versioning logic is broken.
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    lets add another trade row having active status for id T101
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        INSERT INTO Warehouse_Trades (SurrogateKey, TradeID, Symbol, Quantity, Price, Status, IsActive, ValidFrom, ValidTo) VALUES
        (6, 'T101', 'MSFT', 100, 420.50, 'NEW', TRUE, '2026-05-07 09:00:00', '2026-05-07 09:05:00')
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    delete the row - remove invalid trade row
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        DELETE FROM Warehouse_Trades 
        WHERE SurrogateKey = 6;
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Type 3: Limited History
    This tracks changes by adding a new column to store the previous value. It only shows you the current and the immediate prior state.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- Scenario: You want to see the 'Current Status' and 'Previous Status' side-by-side.
        ALTER TABLE Warehouse_Trades_Type3 
        ADD COLUMN PreviousStatus VARCHAR(20);

        UPDATE Warehouse_Trades_Type3 
        SET PreviousStatus = Status, -- Move current to previous
            Status = 'FILLED'         -- Update current to new
        WHERE TradeID = 'T101';
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Type 4: Mini-Dimension
    Frequently changing attributes are moved to a separate history table to keep the main table slim.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- Main Table (Current State)
        CREATE TABLE Trade_Current (
            TradeID VARCHAR(50) PRIMARY KEY,
            Symbol VARCHAR(10),
            CurrentStatus VARCHAR(20)
        );

        -- History Table (Type 4)
        CREATE TABLE Trade_Status_History (
            HistoryID INT AUTO_INCREMENT PRIMARY KEY,
            TradeID VARCHAR(50),
            Status VARCHAR(20),
            ChangedAt DATETIME
        );
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Schema Consistency
    Concept: Ensures that the structure of your tables matches the "Gold Standard" (e.g., ensuring Warehouse_Trades in Production has the exact same columns and data types as in Staging).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The Setup:
    We will query the database's internal metadata (INFORMATION_SCHEMA) to verify this.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- Logic: Check if any required columns are missing or have wrong data types
        SELECT 
            COLUMN_NAME, 
            DATA_TYPE, 
            IS_NULLABLE
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = 'Warehouse_Trades'
        AND COLUMN_NAME IN ('SurrogateKey', 'IsActive', 'ValidFrom');
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Schema Evolution

    Adding a new regulatory requirement.

    Imagine the Compliance team in Abu Dhabi mandates that every trade must now track a Transaction_Fee. We need to evolve the schema from Version 1 (Current) to Version 2 (Evolved) without losing historical data or breaking existing "Active" flags.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    1. The Evolution (Version 2)
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- Step 1: Evolve the Schema by adding a new column
        ALTER TABLE Warehouse_Trades 
        ADD COLUMN Transaction_Fee DECIMAL(10, 2) DEFAULT 0.00;
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- Step 2: Add a new version of an existing trade (T102) with the new field
        -- We expire the old T102 (SurrogateKey 3) and add SurrogateKey 7
        UPDATE Warehouse_Trades SET IsActive = FALSE, ValidTo = NOW() WHERE SurrogateKey = 3;
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        INSERT INTO Warehouse_Trades (SurrogateKey, TradeID, Symbol, Quantity, Price, Status, IsActive, ValidFrom, Transaction_Fee)
        VALUES (7, 'T102', 'AAPL', 50, 190.25, 'FILLED', TRUE, NOW(), 7.50);
        """,
        engine=engine
    )
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        SELECT * FROM Warehouse_Trades
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    2. SDET Validation Logic for Schema Evolution
    As an SDET, your job is to verify that the "Evolution" didn't corrupt the "History." You should run these two checks:
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Check A: Nullability & Default Value Check
    Does the old data correctly show the default value instead of breaking with a NULL?
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- Verify that old records (T101) have the default fee of 0.00
        SELECT TradeID, Status, Transaction_Fee 
        FROM Warehouse_Trades 
        WHERE SurrogateKey IN (1, 2);
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Check B: Data Type & Constraint Integrity
    Is the new column correctly accepting the expected data type?
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- Verify the metadata of the evolved column
        SELECT COLUMN_NAME, DATA_TYPE, COLUMN_DEFAULT
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = 'Warehouse_Trades' AND COLUMN_NAME = 'Transaction_Fee';
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    3. Automating the "Negative Test" for this Evolution

       What happens if someone tries to put a "String" into our new "Decimal" fee column? This is how you automate a failure check in your pipeline.
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- Negative Test: This SHOULD fail
        INSERT INTO Warehouse_Trades (SurrogateKey, TradeID, Symbol, Quantity, Price, Status, IsActive, ValidFrom, Transaction_Fee)
        VALUES (99, 'T-FAIL', 'MSFT', 10, 400.00, 'NEW', TRUE, NOW(), 'TEN_DOLLARS');
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    How to Interpret the Result

    If the query fails with an error (e.g., Data truncation: Incorrect decimal value): The test PASSED. Your schema is successfully protecting the data warehouse from "dirty" data.

    If the query succeeds: The test FAILED. This means your database is too "loose" and is allowing invalid data types to enter, which will crash your reporting tools later.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Automating this in an SDET Framework (Python/PyTest)
    """)
    return


@app.cell
def _(engine):
    import pytest
    from sqlalchemy import text

    def test_transaction_fee_schema_constraint():
        try:
            # 1. Open a connection from the engine
            with engine.connect() as connection:
                # 2. Use text() to wrap your raw SQL
                connection.execute(text("""
                    INSERT INTO Warehouse_Trades (SurrogateKey, TradeID, Symbol, Quantity, Price, Status, IsActive, ValidFrom, Transaction_Fee)
                    VALUES (99, 'T-FAIL', 'MSFT', 10, 400.00, 'NEW', TRUE, NOW(), 'TEN_DOLLARS');
                """))
                # 3. Commit the transaction (if not auto-committing)
                connection.commit()

            pytest.fail("Database should have rejected the string value for a DECIMAL column!")

        except Exception as e:
            # Convert the error to a string and check for the DB error code or message
            error_msg = str(e)
            # print(f"Caught expected error: {error_msg}")

            # In MySQL/Aiven, this usually shows up as 'Incorrect decimal value'
            assert "Incorrect decimal value" in error_msg or "1366" in error_msg
            print(f"Negative Test Passed: Schema correctly rejected invalid data type. \nError Msg: [{error_msg}]")



    return test_transaction_fee_schema_constraint, text


@app.cell
def _(test_transaction_fee_schema_constraint):
    # Run the test
    test_transaction_fee_schema_constraint()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The Theory:
    You would use a tool like Liquibase to manage this deployment. If you were writing a Python test for this, you would:

    Try to execute: INSERT INTO Warehouse_Trades (...) VALUES (..., 'Invalid_Fee_String')

    Assert that the database returns a Data truncation or Incorrect decimal value error.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Answer for interview question:

    "In my recent project, I handled schema evolution by implementing Backward Compatibility checks. When we added Transaction_Fee to our trade warehouse, I automated a suite that verified historical SCD Type 2 rows remained intact with default values, while new 'Active' rows correctly captured the evolved schema attributes."
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Schema Version Control (Database-as-Code)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Instead of manually running CREATE TABLE or ALTER TABLE commands, you treat your database structure like application code.

    The Tooling:

    - Liquibase or Flyway are the industry standards.

    - How it works: You create "Changesets" (XML, YAML, or SQL files).

    - The Benefit: If you need to roll back a deployment, you don't have to remember what you changed; the tool knows the exact "undo" logic for every version.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Example: Versioning the Transaction_Fee Evolution
    In your Marimo notebook, we ran the ALTER TABLE manually. In a Version Control system, it would look like this:
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ![alt](https://www.red-gate.com/wp-content/uploads/2022/09/the-current-schema-version-of-a-database-in-flyway-1.png)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ![alt](https://www.red-gate.com/wp-content/uploads/2022/07/running-database-tests-during-flyway-migrations.png)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Drift Detection (The "Safety Audit")

    The SDET Scenario:
    A DBA might have manually added an index or a temporary column directly in Production to fix a performance issue, but never told the dev team. This is "Drift."
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    How to Automate Drift Detection (Example Logic)
    As an SDET, you can automate this by comparing the Information Schema to a Reference Snapshot.

    Step 1: Capture the "Gold Standard" Snapshot
    Save your expected column list into a JSON or CSV file as part of your test resources.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Step 2: Run the Comparison Query
    """)
    return


@app.cell
def _(engine, mo):
    _df = mo.sql(
        f"""
        -- This query finds columns that exist in the DB but ARE NOT in our approved list
        SELECT COLUMN_NAME 
        FROM INFORMATION_SCHEMA.COLUMNS 
        WHERE TABLE_NAME = 'Warehouse_Trades'
        AND COLUMN_NAME NOT IN ('SurrogateKey', 'TradeID', 'Symbol', 'Quantity', 'Price', 'Status', 'IsActive', 'ValidFrom', 'ValidTo', 'Transaction_Fee');
        """,
        engine=engine
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Step 3: Assert in your Framework
    If that query returns even one row, your test fails. You have detected "Drift"—someone added a column without updating the official schema version.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    3. Real-World Use Case for your Interview
    When you interview for the Software Engineer in Test - Data Platforms role, they will likely ask how you handle environment consistency.

    The "Winning" Answer:

    "I advocate for Database-as-Code using Liquibase. To ensure environment parity between Staging and Production, I built a Drift Detection utility that runs as a pre-deployment gate. It compares the INFORMATION_SCHEMA of the target database against our versioned schema definitions. If any undocumented columns or data type mismatches are found, the CI/CD pipeline halts, preventing downstream ETL failures."
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    This script will act as a "Gatekeeper" in a $CI/CD$ pipeline. It compares the Live Database Schema against your Source of Truth (the "Gold Standard").
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    1. The Drift Detection Script
    Run this Python code in a new cell. It programmatically "walks" through your table and alerts you if any undocumented columns appear.
    """)
    return


@app.cell
def _(engine, text):
    def verify_schema_drift():
        # 1. Define your "Gold Standard" (This usually lives in a JSON/Config file)
        gold_standard_columns = [
            'SurrogateKey', 'TradeID', 'Symbol', 'Quantity', 
            'Price', 'Status', 'IsActive', 'ValidFrom', 
            'ValidTo', 'Transaction_Fee'
        ]

        # 2. Query the Live Information Schema
        query = text("""
            SELECT COLUMN_NAME 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_NAME = 'Warehouse_Trades'
        """)

        with engine.connect() as connection:
            result = connection.execute(query)
            live_columns = [row[0] for row in result]

        # 3. Identify the "Drift"
        extra_columns = set(live_columns) - set(gold_standard_columns)
        missing_columns = set(gold_standard_columns) - set(live_columns)

        # 4. Validation Logic
        if extra_columns:
            print(f"❌ DRIFT DETECTED: Found undocumented columns: {extra_columns}")
        if missing_columns:
            print(f"❌ DRIFT DETECTED: Missing expected columns: {missing_columns}")

        if not extra_columns and not missing_columns:
            print("✅ SCHEMA VALIDATED: Live DB matches Gold Standard.")


    return (verify_schema_drift,)


@app.cell
def _(verify_schema_drift):
    # Run the Audit
    verify_schema_drift()
    return


if __name__ == "__main__":
    app.run()
