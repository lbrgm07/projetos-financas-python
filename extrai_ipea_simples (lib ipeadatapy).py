import ipeadatapy as ipea
import pandas as pd
df = ipea.list_series()
print(ipea.list_series())
print(ipea.timeseries('IGP12_INCCMG12',))
df.to_excel('teste_IPEA.xlsx')