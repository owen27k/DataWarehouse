import pandas as pd


class ODS:
    tables = [
        "DimProduct",
        "DimSaleItem",
        "DimCustomer",
        "DimLocation",
        "DimDate",
        "FactSales"]

    # done
    DimProduct_df = pd.DataFrame(columns=["ProductID",
                                          "ProductName",
                                          "Category",
                                          "Subcategory",
                                          "Cost",
                                          "ProductPrice"
                                          ])

    # done
    DimSaleItem_df = pd.DataFrame(columns=["SaleItemID",
                                           "OrderID",
                                           "ProductID",
                                           "Quantity"
                                           ])

    # Done
    DimCustomer_df = pd.DataFrame(columns=["CustomerID",
                                           "FirstName",
                                           "Surname",
                                           "CustomerType"
                                           ])

    # done
    DimLocation_df = pd.DataFrame(columns=["LocationID",
                                           "City",
                                           "State",
                                           "Country"
                                           ])

    # done
    DimDate_df = pd.DataFrame(columns=["DateID",
                                       "FullDate",
                                       "Day",
                                       "Month",
                                       "Year",
                                       "DayOfWeek",
                                       "DayOfYear",
                                       "Quarter"
                                       ])

    FactSales_df = pd.DataFrame(columns=["SaleItemID",
                                         "ProductID",
                                         "LocationID",
                                         "CustomerID",
                                         "DateID",
                                         "SaleAmount"
                                         ])
