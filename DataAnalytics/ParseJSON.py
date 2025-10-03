import json
import pandas as pd
from DateHelper import DateHelper
from ODS import ODS


class ParseJSON:
    def __init__(self):
        print("Building Parse JSON via constructor")
        with open("BuildJSON.json") as f:
            self.data = json.load(f)
        self.data_df = pd.json_normalize(data=self.data['Sales'])
        self.item_df = pd.json_normalize(data=self.data['Sales'], record_path='Items', meta=['Order ID'])

    def parseJSON(self):
        print("\nParsing JSON File\n")

        self.parseDates()
        self.parseLocation()
        self.parseCustomer()
        self.parseSaleItem()
        self.parseProduct()
        self.parseSales()

        print("\nFinished Parsing JSON File")

    def parseDates(self):
        print("\t Parsing JSON Dates")

        dates_df = pd.DataFrame(self.data_df["Order Date"])
        dates_df["FullDate"] = pd.to_datetime(dates_df["Order Date"], format="%d/%m/%Y")
        dates_df = DateHelper.convertDateValues(self, dates_df)
        dates_df = dates_df.drop(columns=["Order Date"])

        ODS.DimDate_df = ODS.DimDate_df._append(dates_df)
        ODS.DimDate_df.drop_duplicates(subset="DateID", keep="first", inplace=True)

        print("\t\t Finished Parsing JSON Dates")
        #print(dates_df.to_string())

    def parseLocation(self):
        print("\t Parsing JSON Location")

        location_df = pd.DataFrame(self.data_df[["City", "State", "Country", "Postal Code"]])
        location_df = location_df.rename(columns={"Postal Code": "LocationID"})

        ODS.DimLocation_df = ODS.DimLocation_df._append(location_df)
        ODS.DimLocation_df.drop_duplicates(subset="LocationID", keep="first", inplace=True)

        #print(location_df.to_string())
        print("\t\t Finished Parsing JSON Location")

    def parseCustomer(self):
        print("\t Parsing JSON Customer")

        customer_df = pd.DataFrame(self.data_df["Customer ID"])
        customer_df = customer_df.rename(columns={"Customer ID": "CustomerID"})

        ODS.DimCustomer_df = ODS.DimCustomer_df._append(customer_df)
        ODS.DimCustomer_df.drop_duplicates(subset="CustomerID", keep="first", inplace=True)

        #print(customer_df.to_string())
        print("\t\t Finished Parsing JSON Customer")

    def parseSaleItem(self):
        print("\t Parsing JSON SaleItem")

        saleItem_df = pd.DataFrame(self.item_df[["Product ID", "Order ID", "Quantity"]])
        saleItem_df = saleItem_df.rename(columns={"Product ID": "ProductID", "Order ID": "OrderID"})

        saleItem_df['SaleItemID'] = saleItem_df['ProductID'].astype(str) + saleItem_df['OrderID'].astype(str)

        ODS.DimSaleItem_df = ODS.DimSaleItem_df._append(saleItem_df)
        ODS.DimSaleItem_df.drop_duplicates(subset=["SaleItemID"], keep="first", inplace=True)

        #print(saleItem_df.to_string())
        print("\t\t Finished Parsing JSON SaleItem")

    def parseProduct(self):
        print("\t Parsing JSON Product")

        product_df = pd.DataFrame(self.item_df[["Product ID", "Sales", "Quantity"]])
        product_df = product_df.rename(columns={"Product ID": "ProductID"})
        product_df["ProductPrice"] = product_df["Sales"]/product_df["Quantity"]
        product_df = product_df.drop(columns=["Sales", "Quantity"])
        ODS.DimProduct_df = ODS.DimProduct_df._append(product_df)
        ODS.DimProduct_df.drop_duplicates(subset="ProductID", keep="first", inplace=True)

        #print(product_df.to_string())
        #print(ODS.DimProduct_df)

        print("\t\t Finished Parsing JSON Product")

    def parseSales(self):
        print("\t Parsing JSON Sales")

        sales_df = pd.DataFrame(self.data_df[["Order ID", "Postal Code", "Customer ID", "Order Date"]])
        sales_df["ProductID"] = self.item_df["Product ID"]
        sales_df["SaleItemID"] = sales_df['ProductID'].astype(str) + sales_df['Order ID'].astype(str)
        sales_df["SaleAmount"] = round(self.item_df["Sales"],2)
        sales_df["Order Date"] = pd.to_datetime(sales_df["Order Date"], format="%d/%m/%Y")
        sales_df["DateID"] = sales_df["Order Date"].dt.strftime("%Y%m%d")
        sales_df = sales_df.drop(columns=["Order Date"])
        sales_df = sales_df.rename(columns={"Product ID": "ProductID", "Order ID": "OrderID", "Postal Code": "LocationID",
                                            "Customer ID": "CustomerID"})

        ODS.FactSales_df = ODS.FactSales_df._append(sales_df)
        ODS.FactSales_df.drop_duplicates(subset=["SaleItemID", "ProductID", "OrderID", "CustomerID", "LocationID", "DateID"], keep="first", inplace=True)
        #print(sales_df.to_string())
        #print(ODS.FactSales_df.to_string())
        print("\t\t Finished Parsing JSON Sales")
