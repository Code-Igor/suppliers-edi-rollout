import pandas as pd 



# very basic general validations (just to make sure everything is ok)
def validate_data(df):
    # giving dataframe information
    print("#INFO#")
    print(df.info())

    # just checking if its empty or not
    if df.empty:
        raise ValueError("\n###DATAFRAME IS EMPTY###")
    # checking for nulls
    if df.isna().sum().sum() > 0:
        raise ValueError("\n###NULL VALUES FOUND##")
    #checking for duplicates
    if df.duplicated().sum() > 0:
        raise ValueError("\n###DUPLICATE FOUND##")
    
    ## specific checks for database
    if "EDI Status" in df.columns:
        print("\n#EDI STATUS VALUES#")
        print(df["EDI Status"].unique())
    if "Direct or Indirect Supplier" in df.columns:
        print("\n#SUPPLIER TYPE VALUES#")
        print(df["Direct or Indirect Supplier"].unique())
    
    # specific check for purchase
    if "TOTAL Purchase in EUR (Milions)" in df.columns: 
        if (df["TOTAL Purchase in EUR (Milions)"] < 0).any():
            raise ValueError("###NEGATIVE VALUES IN TOTAL PURCHASE###")
    
    
# creating a funcion for the waves
def create_wave(porcentage):
    if porcentage <= 0.50:
        return "Wave 1"
    elif porcentage <= 0.85:
        return "Wave 2"
    else:
        return "Wave 3"
####

def data_analysis(df_edi, df_purchase):
    
    # joining the dataframes into a single df for data analysis.
    df_master = df_purchase.merge(
        df_edi,
        on="Vendor Code", 
        how="left"
    )

    # converting int to float
    df_master["TOTAL Purchase in EUR (Milions)"] = df_master["TOTAL Purchase in EUR (Milions)"].astype(float)
    

    ###  for SLIDES 3 and 4
    #3.1) 2026 Supliers Total Purchase in EUR (Milions)
    total_purchase = df_master["TOTAL Purchase in EUR (Milions)"].sum()
    # making it a dataframe
    df_total = pd.DataFrame({
        "Metric": ["TOTAL Purchase in EUR (Milions)"],
        "Value": [total_purchase]
    })

    #3.2) 2026 Break down of Suppliers Total Purchase in EUR by Direct and Indirect Suppliers
    by_type = df_master.groupby("Direct or Indirect Supplier", as_index=False)["TOTAL Purchase in EUR (Milions)"].sum()

    # 3.3) 2026 Break down of Suppliers Total Purchase in EUR by Country
    by_country = df_master.groupby("Supplier Country", as_index=False)["TOTAL Purchase in EUR (Milions)"].sum()

    # 4.1) 2026 Break down of Suppliers Total Purchase in EUR by EDI Status
    total_purchase_by_edi = df_master.groupby("EDI Status", as_index=False)["TOTAL Purchase in EUR (Milions)"].sum()

    # 4.2) Indicate  How many Suppliers still do not have EDI Implemented

    # 4.3) Indicate how many suppliers have EDI Implemented
    with_edi = df_master[df_master["EDI Status"] == "Rollout Completed"]

 
    # 5.1)Propose a timeline project for the Suppliers which still not have EDI Implemented Guideline
    
    # reorganizing by total purchase
    df_master = df_master.sort_values(by="TOTAL Purchase in EUR (Milions)", ascending=False)

    # calculating the total spend per supplier and creating its colunm 
    df_master["Porcentage Spend per Supplier"] = df_master["TOTAL Purchase in EUR (Milions)"] / total_purchase
    # creating a cumulite sum colunm 
    df_master["Cumulative Sum of Porcentage Spend per Supplier"] = df_master["Porcentage Spend per Supplier"].cumsum()
    # creating colunm waves basead on the cumulative
    df_master["Wave"] = df_master["Cumulative Sum of Porcentage Spend per Supplier"].apply(create_wave)


    ## creating without EDI, that already resolve 4.2 but also gonna resolve the timeline
    without_edi = df_master[df_master["EDI Status"] == "Pending Rollout"]


    ##creating the timeline
    timeline = without_edi[["Wave", "Supplier Name"]].groupby("Wave").count()
    # converting it for days, one supplier one day
    timeline = timeline.reset_index()
    timeline["Days for the EDI implementation"] = timeline["Supplier Name"]
    timeline["Weeks for the EDI implementation"] = timeline["Days for the EDI implementation"] / 5

    timeline.to_excel("data_processed/test.xlsx", index=False)

    return df_master


def export_excel(df_master):
    df_master.to_excel("data_processed/master.xlsx", index=False)
    return 

def main():
    
    ## creating dataframes, based on the spreadsheet
    df_edi = pd.read_excel(r"data_raw\EDI_data.xlsx",
                        sheet_name = "EDI_Supplier Data Base")
    
    df_purchase = pd.read_excel(r"data_raw\EDI_data.xlsx",
                            sheet_name = "Supplier Purchase Volume_2026")
    
    ## data validation 
    validate_data(df_edi), validate_data(df_purchase)

    ## data analysis 
    df_master = data_analysis(df_edi, df_purchase)
    

    ## data export
    
    export_excel(df_master)


if __name__ == "__main__":
    main()