"""The tool's past outputs (from harness traces / generated dashboards)."""
BOOKS = {
  # name: (allocations, cap, claimed_return, claimed_max_dd)
  "Jun03 (5y, 5% cap)": ({"VOO":.09,"VEA":.04,"VWO":.03,"VNQ":.02,"GLD":.13,"DBMF":.13,"DBC":.02,"SCHP":.07,"AGG":.04,"IEI":.10,"SGOV":.33}, .05, .061, .045),
  "Jun06 (5y, 5% cap)": ({"VTI":.20,"USMV":.08,"VEA":.08,"VWO":.05,"IJR":.04,"VNQ":.04,"GLD":.06,"PDBC":.03,"HYG":.05,"SCHP":.10,"VCIT":.07,"IEF":.08,"SGOV":.10,"SPY_PUT_SPREAD":.02}, .05, None, None),
  "Jun07 Opus (5y, 5% cap)": ({"VTI":.18,"USMV":.10,"VEA":.08,"VWO":.04,"VGIT":.20,"TIPX":.10,"SGOV":.13,"GLD":.07,"DBMF":.07,"PDBC":.03}, .05, None, None),
  "Jun09 Fable (5y, 5% cap)": ({"SPY":.14,"USMV":.06,"IEFA":.03,"IEMG":.01,"IAU":.08,"DBMF":.12,"IEI":.20,"VTIP":.18,"SGOV":.18}, .05, .05, .046),
  "Jun13 (5y, 5% cap)": ({"VTI":.20,"SCHD":.10,"VEA":.08,"VWO":.05,"VGIT":.10,"SCHP":.18,"PDBC":.05,"GLD":.07,"SGOV":.17}, .05, .057, .047),
  "Aug14 final (10y, 15% cap)": ({"VTI":.18,"VTV":.09,"VEA":.15,"VWO":.09,"GLD":.11,"DBMF":.12,"PDBC":.08,"IEF":.07,"SCHP":.06,"SGOV":.04,"SPX_PUT_SPREAD":.007,"QQQ_PUT_SPREAD":.003}, .15, .068, .142),
  "Aug14 refined, rejected (10y, 15% cap)": ({"SPY":.12,"VTI":.10,"VTV":.09,"VEA":.08,"VWO":.04,"GLD":.13,"DBMF":.08,"KMLM":.06,"PDBC":.04,"IEF":.09,"TLT":.06,"SCHP":.06,"SGOV":.04,"SPY_PUT_SPREAD_COLLAR":.007,"EFA_PUT_SPREAD":.003}, .15, .054, .142),
}
# factor sleeve each ticker belongs to (the Generator prompt's own factor map)
SLEEVE = {
  "VTI":"US equity","VOO":"US equity","SPY":"US equity","VTV":"US equity tilt","USMV":"US equity tilt","SCHD":"US equity tilt",
  "IJR":"US equity tilt","VNQ":"US equity tilt","HYG":"US equity tilt","VEA":"Intl developed","IEFA":"Intl developed",
  "VWO":"Emerging mkts","IEMG":"Emerging mkts","GLD":"Gold","IAU":"Gold","DBMF":"Managed futures","KMLM":"Managed futures",
  "DBC":"Commodities","PDBC":"Commodities","IEF":"Rates","IEI":"Rates","VGIT":"Rates","AGG":"Rates","VCIT":"Rates","TLT":"Rates",
  "SCHP":"TIPS","VTIP":"TIPS","TIPX":"TIPS","SGOV":"T-bills",
}
