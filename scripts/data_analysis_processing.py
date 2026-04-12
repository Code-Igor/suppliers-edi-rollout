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
    
    
# a funcion for the ABC waves
def create_wave(porcentage):
    if porcentage <= 0.50:
        return "Wave 1"
    elif porcentage <= 0.85:
        return "Wave 2"
    else:
        return "Wave 3"


# doing all the data analysis that its needed for the powerbi
def data_analysis(df_edi, df_purchase):

    # joining the dataframes into a single df for data analysis.
    df_master = df_purchase.merge(
        df_edi,
        on="Vendor Code", 
        how="left"
    )

    # converting int to float
    df_master["TOTAL Purchase in EUR (Milions)"] = df_master["TOTAL Purchase in EUR (Milions)"].astype(float)
    
    # getting the total
    total_purchase = df_master["TOTAL Purchase in EUR (Milions)"].sum()
    
    # reorganizing by total purchase
    df_master = df_master.sort_values(by="TOTAL Purchase in EUR (Milions)", ascending=False)

    # calculating the total spend per supplier and creating its colunm 
    df_master["Porcentage Spend per Supplier"] = df_master["TOTAL Purchase in EUR (Milions)"] / total_purchase

    # creating a cumulite sum colunm, for the waves 
    df_master["Cumulative Sum of Porcentage Spend per Supplier"] = df_master["Porcentage Spend per Supplier"].cumsum()

    # creating colunm waves basead on the cumulative
    df_master["Wave"] = df_master["Cumulative Sum of Porcentage Spend per Supplier"].apply(create_wave)


   # creating without EDI, for the timeline
    df_without_edi = df_master[df_master["EDI Status"] == "Pending Rollout"]

    ##creating the timeline
    df_timeline = df_without_edi[["Wave", "Supplier Name"]].groupby("Wave").count()
    # converting it for days, one supplier one day
    df_timeline = df_timeline.reset_index()
    df_timeline["Days for the EDI implementation"] = df_timeline["Supplier Name"]
    df_timeline["Weeks for the EDI implementation"] = df_timeline["Days for the EDI implementation"]/5


    # added for a insight
    df_with_edi = df_master[df_master["EDI Status"] == "Rollout Completed"]["TOTAL Purchase in EUR (Milions)"].sum()
    # insight: X% of total supplier spend is already covered by edi integration
    spend_porcentage_with_edi = df_with_edi/total_purchase
    #transforming into a df
    df_insight = pd.DataFrame({
    "Metric": ["EDI Spend Coverage"],
    "Value": [spend_porcentage_with_edi]
    })

   
    return df_master, df_timeline, df_insight


# exporting everything
def export_excel(df_master, df_timeline, df_insight):
    df_master.to_excel("data_processed/master.xlsx", index=False)
    df_timeline.to_excel("data_processed/timeline.xlsx", index=False)
    df_insight.to_excel("data_processed/insight.xlsx", index=False)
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
     # Basically resolving the 5.1)
    df_master, df_timeline, df_insight = data_analysis(df_edi, df_purchase)
    
    ## data export
    export_excel(df_master, df_timeline, df_insight)


if __name__ == "__main__":
    main()