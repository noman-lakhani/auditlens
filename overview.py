"""Read-only projection of the selected trial balance and independent snapshots."""
from html import escape
from datetime import date
import streamlit as st
from design import go,cards,ratio_cards
from journals import counts

def link(label,page):
    st.button(label,on_click=go,args=(page,),width="stretch",key="jump_"+label)

def exports():
    st.subheader("Additional workpapers")
    for label,page,desc in [
        ("Validation report",1,"Check account mappings, exceptions and source totals."),
        ("Financial statements",4,"Review and confirm extracted figures before exporting."),
        ("Trend analysis",5,"Download yearly comparisons, definitions and reconciliation."),
        ("Journal testing",6,"Save the population, selected rules and findings."),
        ("Planning drafts",7,"Prepare a text memorandum or include the review in Excel.")]:
        with st.container(border=True):
            a,b=st.columns([3,1])
            a.write(f"**{label}**  ·  {desc}")
            with b:
                link("Open "+label.lower(),page)

def charts(table,flagged,years,unit):
    left,right=st.columns([1.85,1])
    top=table.sort_values("Change",key=lambda s:s.abs(),ascending=False).head(5)
    maximum=max(1,top[["Prior","Current"]].abs().max().max())
    colors=["#9abaf9","#2563eb"]
    with left:
        html='<div class="panel"><h2>Account balance trends</h2><div class="muted">Absolute balances · '+escape(unit)+' &nbsp; '
        for color,year in zip(colors,years):
            html+=f' &nbsp; <span class="dot" style="background:{color}"></span>{escape(str(year))}'
        html+="</div>"
        for r in top.itertuples():
            html+='<div class="bar"><div>'+escape(str(r.Description))+'</div><div>'
            for year,value,color in zip(years,[r.Prior,r.Current],colors):
                label=escape(f"{year} · {unit} {value:,.2f}")
                html+=f'<span title="{label}" aria-label="{label}" style="width:{abs(value)/maximum*100:.4f}%;background:{color}"></span>'
            html+=f'<small class="muted">{r.Prior:,.2f} → {r.Current:,.2f}</small></div></div>'
        st.html(html+"</div>")
    with right:
        groups=[("High","#bb421c"),("Medium","#2563eb"),("Routine","#0f766e")]
        parts=[]
        total=len(flagged)
        start=0
        legend=""
        for name,color in groups:
            count=int(flagged.Priority.str.endswith(name).sum()) if total else 0
            end=start+100*count/max(1,total)
            parts.append(f"{color} {start}% {end}%")
            start=end
            legend+=f'<div class="legend"><span class="dot" style="background:{color}"></span>{name}<b style="margin-left:auto">{count}</b></div>'
        ring="conic-gradient("+",".join(parts)+")" if total else "#dae2ef"
        st.html(f'<div class="panel"><h2>Review priority</h2><div class="muted">Flagged accounts by priority</div><div class="ring" style="background:{ring}"><div><b>{total}</b><span class="muted">Flagged</span></div></div>{legend}<p class="muted">High · Reversal or faster receivables growth<br>Medium · Other investigation triggers<br>Routine · Remaining flags</p></div>')
    st.caption("Bars show magnitude. Figures show signed balances in year order. Normal credits such as sales are positive. Negative balances are on the opposite side. Priority sets review order only.")
    with st.expander("View signed balances and changes in text"):
        st.caption("Bars compare absolute balances. Negative amounts indicate opposite-side balances.")
        for r in top.itertuples():
            st.text(f"{r.Account} · {r.Description} · {years[0]} {r.Prior:,.2f} → {years[1]} {r.Current:,.2f} · Change {r.Change:+,.2f} {unit}")

def sample_counts():
    from showcase import EXAMPLES
    from imports import read_upload
    from journals import parse,guess,test_entries,RULES
    path=EXAMPLES/"Journal_population.csv"
    df=next(iter(read_upload(path.name,path.read_bytes()).values()))
    entries,errors=parse(df,guess(df.columns))
    if errors:
        raise ValueError("Invalid example ledger")
    p=dict(enabled=[k for k in RULES if k not in ("Rare account","Unusual preparer","Account pair","Holiday")],
           end=date(2025,12,31),window=3,threshold=25000,round_min=10000,multiple=1000,
           holidays=[],revenue=["400"],pair=[],minimum=20,rare=1)
    return counts(test_entries(entries,p,None))

def additional(demo):
    source=st.session_state.get("financial_source")
    st.subheader("Financial ratio highlights")
    if demo and not source:
        from showcase import annual
        source=annual()
    if source:
        from ratios import calculate
        data,cc,trace,kind=source
        year=max(data)
        values=calculate(data)[0][year]
        st.text(f"Separate statement analysis · {kind} · {cc} · {trace[0]['File']}")
        ratio_cards(values,["Current ratio","Net profit margin","Receivables turnover","Debt to equity"],year)
    else:
        st.caption("Confirm a PDF or add annual trial balances in Financial Ratios & Trends to see ratios here.")
    st.subheader("Journal entry testing")
    context=st.session_state.get("je_context")
    if context or demo:
        m=counts(context[1]) if context else sample_counts()
        st.text("Separate ledger · "+(context[0] if context else "Fictional journal population · Default indicators"))
        st.write(f"**{m['Entries']}** entries   ·   **{m['Flagged']}** flagged   ·   **{m['Unbalanced']}** unbalanced")
    else:
        st.caption("Test a journal population to see the latest counts here.")

def render(active,demo,snapshot=None):
    if active:
        from custom_analysis import analyze
        limits=st.session_state.custom_limits
        table=analyze(active,limits)[0].copy()
        table[["Prior","Current","Change"]]=table[["Prior","Current","Change"]]/100
        company,years,unit=active.company,active.years,active.currency
        balanced=all(sum(r["Debit"]-r["Credit"] for r in period)==0 for period in active.result.periods)
        status=f"Validated import · {len(active.result.issues)} warnings"
    else:
        table=snapshot.table.rename(columns={"Account name":"Description","2024":"Prior","2025":"Current","Change ($)":"Change","At planning level":"Planning"})
        company,years,unit="Harborline Supply Co.",(2024,2025),"USD"
        limits=snapshot.limits
        balanced=all(f.Debit.sum()==f.Credit.sum() for f in snapshot.frames)
        status="Fictional demo · Offline" if demo else "Fictional data"
    flagged=table[table.Reason!=""].sort_values("Change",key=lambda s:s.abs(),ascending=False)
    st.html(f'<div class="meta"><b>{escape(company)}</b> · {years[0]} – {years[1]} · {escape(unit)} <span class="pill">{status}</span>'+
            ('<span class="pill good">✓ &nbsp; Both years balanced</span>' if balanced else '<strong>Out of balance</strong>')+'</div>')
    symbol="$" if unit=="USD" else unit+" "
    fmt=",.2f" if active else ",.0f"
    cards([("Accounts analyzed",len(table),"Across both years",2,"blue"),
           ("Flagged accounts",len(flagged),"For investigation",10,"amber"),
           ("At planning level",int(table.Planning.sum()),f"Change ≥ {symbol}{limits.planning:,}",11,"purple"),
           ("Largest movement",symbol+format(table.Change.abs().max(),fmt),"Absolute change",5,"teal")])
    charts(table,flagged,years,unit)
    st.subheader("Audit workflow")
    if demo:
        st.caption("Explore independent fictional cases. Juniper Forge demonstrates import checks. Harborline supplies trial balances, variances and workpapers. Alder Mill supplies statements and ratios. Journals use a separate practice ledger.")
    for col,label,page in zip(st.columns(5),["01   Import","02   Validate","03   Analyze","04   Review","05   Export"],[1,1,3,7,8]):
        with col:
            link(label,page)
    st.caption("Import and Validate share the validation page. Analyze opens variance analysis. Review opens the assistant.")
    st.subheader("Largest flagged movements")
    if flagged.empty:
        st.info("No movements meet the current investigation rules.")
    for row in flagged.head(5).itertuples():
        with st.expander(f"{row.Account} · {row.Description}   |   {row.Change:+,.2f} {unit}   |   {row.Priority}"):
            st.text(row.Reason)
            st.text(row.Inquiry)
    st.caption("Both change screens together, the investigation threshold alone, new nonzero balances, reversals or faster receivables growth trigger review. Planning materiality is a reference point. A flagged movement requires review and does not establish a misstatement.")
    additional(demo)
