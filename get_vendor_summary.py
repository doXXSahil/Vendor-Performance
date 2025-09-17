import sqlite3
import pandas as pd
import logging
from ingestion_db import ingest_db

logging.basicConfig( 
    filename = "logs/get_vendor_summary.log",
    level = logging.DEBUG,
    format = "%(asctime)s - %(levelname)s - %(message)s",
    filemode = "a")

def create_vendor_summary(conn):
    final_table = pd.read_sql_query("""
    WITH FreightSummary AS (
    SELECT 
        VendorNumber, 
        SUM(Freight) AS TotalFreightCost
    FROM vendor_invoice 
    GROUP BY VendorNumber
    ), 
    PurchaseSummary AS (
        SELECT
        p.VendorNumber,
        p.VendorName,
        p.Brand,
        p.Description,
        p.PurchasePrice,
        pp.Price AS ActualPrice,
        pp.Volume,
        SUM(p.Quantity) AS TotalPurchaseQuantity,
        SUM(p.Dollars) AS TotalPurchaseDollars 
    FROM purchases p
    JOIN purchase_prices pp
        ON p.Brand = pp.Brand
    WHERE p.PurchasePrice > 0
    GROUP BY 
        p.VendorNumber,
        p.VendorName,
        p.Brand, 
        p.Description, 
        p.PurchasePrice,
        pp.Price,
        pp.Volume
    ),
    SalesSummary AS (
        SELECT 
        VendorNo,
        Brand,
        SUM(SalesDollars) AS TotalSalesDollars,
        SUM(SalesPrice) AS TotalSalesPrice,
        SUM(SalesQuantity) AS TotalSalesQuantity,
        SUM(ExciseTax) AS TotalExciseTax
    FROM sales 
    GROUP BY VendorNo, Brand
    )
    SELECT
    ps.VendorNumber,
    ps.VendorName,
    ps.Brand,
    ps.Description,
    ps.PurchasePrice,
    ps.ActualPrice,
    ps.Volume,
    ps.TotalPurchaseQuantity,
    ps.TotalPurchaseDollars,
    ss.TotalSalesQuantity,
    ss.TotalSalesDollars,
    ss.TotalSalesPrice,
    ss.TotalExciseTax,
    fs.TotalFreightCost
    FROM PurchaseSummary ps
    LEFT JOIN SalesSummary ss 
    ON ps.VendorNumber = ss.VendorNo 
    AND ps.Brand = ss.Brand
    LEFT JOIN FreightSummary fs 
    ON ps.VendorNumber = fs.VendorNumber
    ORDER BY ps.TotalPurchaseDollars DESC
    """, conn)
    return final_table



def clean_data(df):
    final_table['Volume'] = final_table['Volume'].astype('float64')
    final_table.fillna(0,inplace=True)
    final_table['VendorName'] = final_table['VendorName'].str.strip()
    fianl_tab;e['description'] = final_table['Description'].str.strip()
    final_table['GrossProfit'] = final_table['TotalSalesDollars'] - final_table['TotalPurchaseDollars']
    final_table['ProfitMargin'] = (final_table['GrossProfit']/final_table['TotalSalesDollars'])*100
    final_table['StockTurnover'] = final_table['TotalSalesQuantity'] / final_table['TotalPurchaseQuantity']

    return(df)
    final_table['SalestoPurchaseRatio'] = final_table['TotalSalesDollars']/final_table['TotalPurchaseDollars'] 



if __name__ == '__main__':
    conn = sqlite3.connect(inventory.db)

    logging.info("Creating Vendor Summary Table...........")
    summary_df = create_vendor_summary(conn)
    logging.indo(summary_df.head())
    
    logging.info("Cleaning Data.............")
    clean_df = clean_data(summary_f)
    logging.indo(clean_df.head())

    logging.info("Ingesting Data")
    ingest_db = ingest_db(clean_db)
    logging.indo("Completed")






    