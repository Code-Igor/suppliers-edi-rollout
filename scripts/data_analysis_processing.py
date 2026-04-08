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
