import os
import pandas as pd

GitDir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repository root
RawDir = os.environ.get("NC_RAW_DIR", os.path.join(GitDir, "raw"))   # raw datasets

SSC_file = os.path.join(RawDir, "Average_SSC_data.csv")
cols = list(pd.read_csv(SSC_file, nrows =1))
Data=pd.read_csv(SSC_file, usecols =[i for i in cols if i!=cols[0]])
Data=Data[Data.ln_ssc_mean!=0]
Data=Data[Data.LONGITUDE>-125]
Data=Data[Data.LATITUDE>24]
Data.to_csv(os.path.join(GitDir, "data", "Avg_SSC_l48.txt"),index=False)
