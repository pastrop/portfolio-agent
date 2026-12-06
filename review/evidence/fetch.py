"""Download daily adjusted closes for the analysis universe into a local cache."""
import logging, sys, pickle
import pandas as pd
import yfinance as yf
logging.getLogger("yfinance").setLevel(logging.CRITICAL)

OUT = sys.argv[1]
TICKERS = """SPY VTI VOO VTV USMV SCHD IJR IWM VNQ VEA EFA VWO EEM IEFA IEMG QQQ MTUM QUAL VIG
IEF TLT AGG BND IEI VGIT SHY SHV BIL SGOV LQD HYG VCIT TIP SCHP VTIP TIPX GLD IAU DBC PDBC
DBMF KMLM RYMFX AQMIX PQTIX ASFYX VFINX VUSTX VFITX VBMFX VTSMX VGTSX VEIEX VIPSX GC=F
^IRX ^GSPC ^SP500TR ^VIX TAIL SWAN BTAL""".split()
px = yf.download(TICKERS, start="1985-01-01", auto_adjust=True, progress=False, threads=True)["Close"]
px.to_pickle(OUT)
first = px.apply(lambda s: s.first_valid_index())
last = px.apply(lambda s: s.last_valid_index())
n = px.notna().sum()
summary = pd.DataFrame({"first": first, "last": last, "n": n}).sort_values("first")
print(summary.to_string())
