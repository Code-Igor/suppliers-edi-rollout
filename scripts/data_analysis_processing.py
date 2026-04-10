import pandas as pd 


### creating dataframes, based on the spreadsheet
df_edi = pd.read_excel(r"data_raw\EDI_data.xlsx",
                            sheet_name = "EDI_Supplier Data Base")


df_purchase = pd.read_excel(r"data_raw\EDI_data.xlsx",
                            sheet_name = "Supplier Purchase Volume_2026")



# verifying
# print("database: ", df_edi), print("df_purchase: ", df_purchase)


"""
### Add a function that performs data verification and processing (if necessary).

# checking for nulls
print(df_edi.isnull().sum())

# checking data types
print(df_edi.dtypes)

# checking duplicates
duplicates = df_edi.duplicated()
print("Duplicados:", duplicates.sum())
###
"""

### df_master
## joining the data structures into a single data structure for data analysis.
df_master = df_purchase.merge(
    df_edi,
    on="Vendor Code", 
    how="left"
)

## converting int to float
df_master["TOTAL Purchase in EUR (Milions)"] = df_master["TOTAL Purchase in EUR (Milions)"].astype(float)

# df_master.to_excel("data_processed/master.xlsx", index=False)



#3.1) 2026 Supliers Total Purchase in EUR (Milions)
total_purchase = df_master["TOTAL Purchase in EUR (Milions)"].sum()

# making it a dataframe
df_total = pd.DataFrame({
    "Metric": ["TOTAL Purchase in EUR (Milions)"],
    "Value": [total_purchase]
})


#3.2) 2026 Break down of Suppliers Total Purchase in EUR by Direct and Indirect Suppliers
by_type = df_master.groupby("Direct or Indirect Supplier", as_index=False)["TOTAL Purchase in EUR (Milions)"].sum()
# print("Total purchase by type of supplier: ", by_type)


# 3.3) 2026 Break down of Suppliers Total Purchase in EUR by Country
by_country = df_master.groupby("Supplier Country", as_index=False)["TOTAL Purchase in EUR (Milions)"].sum()
# print("Total purchase by country: ", by_country)


# 4.1) 2026 Break down of Suppliers Total Purchase in EUR by EDI Status
total_purchase_by_edi = df_master.groupby("EDI Status", as_index=False)["TOTAL Purchase in EUR (Milions)"].sum()
# print("Total purchase by EDI Status: ", total_purchase_by_edi)


# 4.2) Indicate  How many Suppliers still do not have EDI Implemented
without_edi = df_master[df_master["EDI Status"] == "Pending Rollout"]
# print("Without EDI: ", without_edi)


# 4.3) Indicate how many suppliers have EDI Implemented
with_edi = df_master[df_master["EDI Status"] == "Rollout Completed"]
# print("With EDI: ", with_edi)

# with_edi.to_excel("data_processed/with_edi.xlsx", index=False)