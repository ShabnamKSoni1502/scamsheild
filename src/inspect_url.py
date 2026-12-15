import pandas as pd

u = pd.read_csv("data/raw/phiusiil/PhiUSIIL_Phishing_URL_Dataset.csv")
print(u.shape)
print(list(u.columns))
print(u["label"].value_counts())
print("duplicate URLs:", u.duplicated("URL").sum())