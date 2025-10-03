import pandas as pd
from ODS import ODS
from DateHelper import DateHelper


class ParseCSV:
    def __init__(self):
        print("Building Parse CSV via constructor")
        self.csvFile_df = pd.read_csv("BuildCSV.csv", encoding="ISO-8859-1")

    def parseCSV(self):
        print("\nParsing CSV File\n")

        self.parseDates()
        self.parseLocation()
        self.parseCustomer()
        self.parseSaleItem()
        self.parseProduct()
        self.parseSales()

        print("\nFinished parsing CSV")

    def parseDates(self):
        print("\tParsing CSV Dates")
        dates_df = pd.DataFrame(self.csvFile_df["Order Date"])
        dates_df["FullDate"] = pd.to_datetime(dates_df["Order Date"], format="%d/%m/%Y")
        dates_df = DateHelper.convertDateValues(self, dates_df)  # create attributes for day, month,
        # year, day of week, day of year and quarter
        dates_df = dates_df.drop(columns=["Order Date"])
        ODS.DimDate_df = ODS.DimDate_df._append(dates_df)
        ODS.DimDate_df.drop_duplicates(subset="DateID", keep="first", inplace=True)
        #print(dates_df.to_string())
        print("\t\tFinished Parsing CSV Dates")

    def parseCustomer(self):
        print("\tParsing CSV Customer")
        selectedColumns = ["Customer ID", "FirstName", "Surname", "Segment"]
        customer_df = pd.DataFrame(self.csvFile_df[selectedColumns])
        customer_df = customer_df.rename(columns={"Customer ID": "CustomerID", "Segment": "CustomerType"})
        ODS.DimCustomer_df = ODS.DimCustomer_df._append(customer_df)
        ODS.DimCustomer_df.drop_duplicates(subset="CustomerID", keep="first", inplace=True)

        #print(customer_df.to_string())
        print("\t\tFinished Parsing CSV Customer")

    def parseLocation(self):
        print("\tParsing CSV Location")
        selectedColumns = ["Country", "City", "State", "Postal Code"]
        location_df = pd.DataFrame(self.csvFile_df[selectedColumns])
        location_df = location_df.rename(columns={"Postal Code": "LocationID"})
        ODS.DimLocation_df = ODS.DimLocation_df._append(location_df)
        ODS.DimLocation_df.drop_duplicates(subset="LocationID", keep="first", inplace=True)

        #print(location_df.to_string())

        print("\t\tFinished Parsing CSV Location")

    def parseSaleItem(self):
        print("\tParsing CSV Sale Item")
        selectedColumns = ["Product ID", "Order ID", "Quantity"]
        saleItem_df = pd.DataFrame(self.csvFile_df[selectedColumns])
        saleItem_df = saleItem_df.rename(columns={"Product ID": "ProductID", "Order ID": "OrderID"})

        saleItem_df['SaleItemID'] = saleItem_df['ProductID'].astype(str) + saleItem_df['OrderID'].astype(str)

        ODS.DimSaleItem_df = ODS.DimSaleItem_df._append(saleItem_df)
        ODS.DimSaleItem_df.drop_duplicates(subset=["SaleItemID"], keep="first", inplace=True)
        #print(saleItem_df.to_string())
        print("\t\tFinished Parsing CSV Sale Item")

    def parseProduct(self):
        print("\tParsing CSV Products")
        selectedColumns = ["Product ID", "Product Name", "Category", "Sub-Category", "Sales", "Quantity"]
        product_df = pd.DataFrame(self.csvFile_df[selectedColumns])
        product_df = product_df.rename(columns={"Product ID": "ProductID", "Sub-Category": "Subcategory", "Product Name": "ProductName", "Sales": "SaleAmount"})

        product_df["ProductPrice"] = product_df["SaleAmount"]/product_df["Quantity"]
        product_df = product_df.drop(columns=["Quantity"])
        product_df = product_df.drop(columns=["SaleAmount"])
        ODS.DimProduct_df = ODS.DimProduct_df._append(product_df)
        ODS.DimProduct_df.drop_duplicates(subset="ProductID", keep="first", inplace=True)

        #(product_df.to_string())
        print("\t\tFinished Parsing CSV Products")

    def parseSales(self):
        print("\tParsing CSV Sales")
        selectedColumns = ["Order ID", "Product ID", "Customer ID", "Postal Code", "Order Date"]
        sales_df = pd.DataFrame(self.csvFile_df[selectedColumns])
        sales_df["SaleAmount"] = round(self.csvFile_df["Sales"], 2)
        sales_df["SaleItemID"] = sales_df['Product ID'].astype(str) + sales_df['Order ID'].astype(str)
        sales_df["Order Date"] = pd.to_datetime(sales_df["Order Date"], format="%d/%m/%Y")
        sales_df["DateID"] = sales_df["Order Date"].dt.strftime("%Y%m%d")

        sales_df = sales_df.rename(
            columns={"Product ID": "ProductID", "Order ID": "OrderID", "Customer ID": "CustomerID",
                     "Postal Code": "LocationID"})

        sales_df = sales_df.drop(columns=["Order Date"])

        ODS.FactSales_df = ODS.FactSales_df._append(sales_df)
        ODS.FactSales_df.drop_duplicates(subset=["SaleItemID", "OrderID", "ProductID", "CustomerID", "LocationID"], keep="first", inplace=True)

        #print(sales_df.to_string())
        #print(ODS.FactSales_df.to_string())
        print("\t\tFinished Parsing CSV Sales")
