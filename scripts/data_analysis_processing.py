import pandas as pd 


### criando dataframes, com base na planilha
df_edi = pd.read_excel(r"data_raw\EDI_data.xlsx",
                            sheet_name = "EDI_Supplier Data Base")


df_purchase = pd.read_excel(r"data_raw\EDI_data.xlsx",
                            sheet_name = "Supplier Purchase Volume_2026")


# trocando o index para o 'id'
df_edi = df_edi.set_index("Vendor Code")
df_purchase = df_purchase.set_index("Vendor Code")



# verificando
# print("database: ", df_edi), print("df_purchase: ", df_purchase)


"""
### add função que faça a verificação e tratamento dos dados (se necessario)

# verificando se ha nulos
print(df_edi.isnull().sum())

# verificando os tipos de dados
print(df_edi.dtypes)

# verificando duplicados
duplicates = df_edi.duplicated()
print("Duplicados:", duplicates.sum())
###
"""


## fazendo o 'join' dos df em um unico df, para a analise dos dados

df_master = df_purchase.merge(
    df_edi,
    on="Vendor Code",   # ou Supplier_ID
    how="left"
)

print(df_master)



#3.1) 2026 Supliers Total Purchase in EUR (Milions)

total_purchase = df_master["TOTAL Purchase in EUR (Milions)"].sum()
print("total: ", total_purchase)


#3.2) 2026 Break down of Suppliers Total Purchase in EUR by Direct and Indirect Suppliers

by_type = df_master.groupby("Direct or Indirect Supplier", as_index=False)["TOTAL Purchase in EUR (Milions)"].sum()
print("Total purchase by type of supplier: ", by_type)


# 3.3) 2026 Break down of Suppliers Total Purchase in EUR by Country

by_country = df_master.groupby("Supplier Country", as_index=False)["TOTAL Purchase in EUR (Milions)"].sum()
print("Total purchase by country: ", by_country)


