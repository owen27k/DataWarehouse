import urllib
import pyodbc
import pandas as pd
from ODS import ODS
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

class ExportODS:
    buildSchema = '''
    DROP TABLE IF EXISTS FactSales;
    DROP TABLE IF EXISTS DimSaleItem;
    DROP TABLE IF EXISTS DimCustomer;
    DROP TABLE IF EXISTS DimLocation;
    DROP TABLE IF EXISTS DimDate;
    DROP TABLE IF EXISTS DimProduct;
    
    CREATE TABLE DimProduct(
        ProductID nvarchar(50) PRIMARY KEY,
        ProductName nvarchar(200),
        Category nvarchar(50),
        Subcategory nvarchar(50),
        Cost float,
        ProductPrice float
        );
    
    CREATE TABLE DimSaleItem(
        SaleItemID nvarchar(50) PRIMARY KEY,
        OrderID nvarchar(50),
        ProductID nvarchar(50),
        Quantity int,
        FOREIGN KEY (ProductID) REFERENCES DimProduct(ProductID)
        );
    
    CREATE TABLE DimCustomer(
        CustomerID nvarchar(50) PRIMARY KEY,
        FirstName nvarchar(50),
        Surname nvarchar(50),
        CustomerType nvarchar(50)
        );
    
    CREATE TABLE DimLocation(
        LocationID nvarchar(50) PRIMARY KEY,
        City nvarchar(50),
        State nvarchar(50),
        Country nvarchar(50)
        );
    
    CREATE TABLE DimDate(
        DateID nvarchar(50) PRIMARY KEY,
        FullDate date,
        Day nvarchar(50),
        Month nvarchar(50),
        Year nvarchar(50),
        DayOfWeek int,
        DayOfYear int,
        Qaurter int
        );
    
    CREATE TABLE FactSales(
        SaleItemID nvarchar(50),
        ProductID nvarchar(50),
        LocationID nvarchar(50),
        CustomerID nvarchar(50),
        DateID nvarchar (50),
        SaleAmount float,
    
        FOREIGN KEY (SaleItemID) REFERENCES DimSaleItem(SaleItemID),
        FOREIGN KEY (ProductID) REFERENCES DimProduct(ProductID),
        FOREIGN KEY (LocationID) REFERENCES DimLocation(LocationID),
        FOREIGN KEY (CustomerID) REFERENCES DimCustomer(CustomerID),
        FOREIGN KEY (DateID) REFERENCES DimDate(DateID)
    );
'''

    def __init__(self):
        print("\nBuilding Data Warehouse from schema\n")
        connectionString = ('''DRIVER={SQL Server};
                            SERVER=mssql.chester.network;
                            DATABASE=db_2111783_data_warehouse;
                            UID=user_db_2111783_data_warehouse;
                            PWD=Password1''')

        self.conn = pyodbc.connect(connectionString)
        self.cursor = self.conn.cursor()

    def buildTables(self):
        print("\t Building Tables from ODS in SQL")
        self.cursor.execute(self.buildSchema)
        self.conn.commit()
        #print("Finished building Tables")

    def exportUsingCSV(self, table, dataframe, chunksize):
        rows = len(dataframe.index)
        current = 0  # Starting at row 0
        while current < rows:
            if rows - current < chunksize:  # Determine rows split into chunks
                stop = rows
            else:
                stop = current + chunksize
            # Create a CSV file from current position to end of the chunk
            CSV = dataframe.iloc[current:stop].to_csv(index=False, header=False, quoting=1, quotechar="'", lineterminator="),\n(")
            CSV = CSV[:-3]  # Delete last three chars i.e., ",\n("
            values = f"({CSV}"  # Convert CSV into a string
            SQL = f"\t\t INSERT INTO {table} VALUES {values}".replace("''", 'NULL')  # Replace empties with NULL
            print(SQL)
            current = stop  # Move to end of chunk
            self.cursor.execute(SQL)  # Execute the SQL
        self.conn.commit()

    def exportODS(self):
        print("Exporting ODS to SQL")
        chunksize = 999
        for table in ODS.tables:
            df = getattr(ODS, f"{table}_df")
            print(f"\t Exporting to {table} from {table}_df with {len(df.index)} rows")
            self.exportUsingCSV(table, df, chunksize)

