import urllib
import pyodbc
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import pandas as pd
from ODS import ODS
from DateHelper import DateHelper

class ParseSQL:
    def __init__(self):
        print("Building Parse SQL via Constructor")
        connectionString = ('''DRIVER={SQL Server};
                            SERVER=mssql.chester.network;
                            DATABASE=db_2111783_data_analytics_assignment_2;
                            UID=user_db_2111783_data_analytics_assignment_2;
                            PWD=Password''')


        params = urllib.parse.quote_plus(connectionString)
        engine = create_engine('mssql+pyodbc:///?odbc_connect=%s' % params)
        Session = sessionmaker(bind=engine)
        self.session = Session()


    def parseSQL(self):
        print("\nParsing SQL\n")

        self.parseDates()
        self.parseLocation()
        self.parseCustomer()
        self.parseSaleItem()
        self.parseProduct()
        self.parseSales()

        print("\nFinished parsing SQL")

        #test = pd.read_sql_query("SELECT * FROM Customer", self.conn)
        #print(test.to_string())

    def parseDates(self):
        print("\tparsing SQL Dates")

        dates_df = pd.read_sql_query("SELECT DateOfSale FROM Sale", self.session.bind)
        dates_df["FullDate"] = pd.to_datetime(dates_df["DateOfSale"])
        dates_df = DateHelper.convertDateValues(self,dates_df)
        dates_df = dates_df.drop(columns=["DateOfSale"])
        ODS.DimDate_df = ODS.DimDate_df._append(dates_df)
        ODS.DimDate_df.drop_duplicates(subset="DateID", keep="first", inplace=True)

        print("\t\tFinished parsing SQL Dates :) ")
        #print(dates_df.to_string())

    def parseLocation(self):
        print("\t parsing SQL Locations")

        locations_df = pd.read_sql_query("SELECT PostalCode as LocationID, City, State, Country FROM Sale",self.session.bind)
        ODS.DimLocation_df = ODS.DimLocation_df._append(locations_df)
        ODS.DimLocation_df.drop_duplicates(subset="LocationID", keep="first", inplace=True)

        print("\tFinished parsing SQL Locations :) ")

        #print(locations_df.to_string())

    def parseCustomer(self):
        print("\tparsing SQL Customers")

        customer_df = pd.read_sql_query("SELECT * FROM Customer", self.session.bind)
        ODS.DimCustomer_df = ODS.DimCustomer_df._append(customer_df)
        ODS.DimCustomer_df.drop_duplicates(subset="CustomerID", keep="first", inplace=True)

        print("\t\tFinished parsing SQL Customers :) ")

        #print(customer_df.to_string())

    def parseSaleItem(self):
        print("\tparsing SQL SaleItem")

        saleItem_df = pd.read_sql_query("SELECT * FROM SaleItem", self.session.bind)
        saleItem_df['SaleItemID'] = saleItem_df['ProductID'].astype(str) + saleItem_df['OrderID'].astype(str)

        ODS.DimSaleItem_df = ODS.DimSaleItem_df._append(saleItem_df)
        ODS.DimSaleItem_df.drop_duplicates(subset=["SaleItemID"],keep="first", inplace=True)

        print("\t\tFinished parsing SQL SaleItems :) ")
        #print(saleItem_df.to_string())

    def parseProduct(self):
        print("\tparsing SQL Product")

        product_df = pd.read_sql_query("SELECT * FROM Product", self.session.bind)
        ODS.DimProduct_df = ODS.DimProduct_df._append(product_df)
        ODS.DimProduct_df.drop_duplicates(subset="ProductID", keep="first", inplace=True)

        print("\t\tFinished parsing SQL Product")
        #print(product_df.to_string())

    def parseSales(self):
        print("\tparsing SQL Sales")
        sales_df = pd.read_sql_query("SELECT OrderID, CustomerID, PostalCode as 'LocationID', SaleAmount, DateOfSale FROM Sale",self.session.bind)

        sales_df["DateOfSale"] = pd.to_datetime(sales_df["DateOfSale"])
        sales_df["DateID"] = sales_df["DateOfSale"].dt.strftime("%Y%m%d")
        sales_df = pd.merge(sales_df, ODS.DimSaleItem_df[['OrderID', "ProductID"]], left_on='OrderID', right_on='OrderID', how='left')
        sales_df["SaleItemID"] = sales_df['ProductID'].astype(str) + sales_df['OrderID'].astype(str)
        sales_df = sales_df.drop(columns=["DateOfSale"])

        ODS.FactSales_df = ODS.FactSales_df._append(sales_df)
        ODS.FactSales_df.drop_duplicates(subset=["SaleItemID", "ProductID", "OrderID", "CustomerID", "LocationID", "DateID"], keep="first", inplace=True)

        #print(sales_df.to_string())
        print("\t\tFinished parsing SQL Sales Fact")

        #print(ODS.FactSales_df.to_string())

