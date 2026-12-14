"""Read only fixed synthetic fixtures. File paths are never taken from a request."""
from pathlib import Path
from io import BytesIO
import streamlit as st
from imports import read_upload,BOTH,recognize,normalize,validate
from financials import trial_rows,trial_data
from import_view import report

ROOT=Path(__file__).parent
EXAMPLES=ROOT/"Phase 6 examples"


def sample(path):
    file=BytesIO(path.read_bytes())
    file.name=path.name
    file.size=len(file.getvalue())
    return file


def annual():
    path=EXAMPLES/"Alder_Three_Years.xlsx"
    tabs=read_upload(path.name,path.read_bytes())
    periods=trial_rows([(f"{path.name} / {k}",f,k,BOTH) for k,f in tabs.items()])
    mapping={"A01":"Cash","A02":"Short-term investments","A03":"Accounts receivable","A04":"Inventory",
             "A06":"Current liabilities","A07":"Interest-bearing debt","A11":"Revenue","A12":"Cost of goods sold",
             "A13":"Operating expenses","A14":"Interest expense","A15":"Income tax expense"}
    data,trace=trial_data(periods,mapping,True,["A01","A02","A03","A04"])
    return data,"USD",trace,"Alder Mill • fictional annual trial balances"


def preview():
    st.write("Compare a clean manufacturing trial balance with a deliberately flawed copy. This exercise does not change Harborline’s balances.")
    invalid=st.toggle("Show planted errors")
    if invalid:
        st.info("Training exercise · These errors were planted in Juniper Forge’s fictional workbook. Both duplicate ID rows and the imbalance block analysis. Switch off Show planted errors to compare the clean file.")
    path=ROOT/"Practice datasets"/"Manufacturing"/("INVALID.xlsx" if invalid else "Valid.xlsx")
    tabs=read_upload(path.name,path.read_bytes())
    v=validate([normalize(f,recognize(f.columns),BOTH,int(y)) for y,f in tabs.items()])
    st.caption("Juniper Forge • Fictional manufacturing company • USD")
    report(v,{"Company":"Juniper Forge (fictional)","Source":path.name,"Years":"2024 and 2025"})
