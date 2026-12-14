"""Shared visual components. Only static icons and escaped text enter HTML."""
from html import escape
from pathlib import Path
from base64 import b64encode
import streamlit as st

LOGO=Path(__file__).with_name("auditlens.png")
TAG="Financial Audit Intelligence"
PAGES=["Overview","Data Import & Validation","Trial balance","Variance analysis",
       "Financial Statement Analysis","Financial Ratios & Trends","Journal Entry Testing",
       "AI Audit Assistant","Audit workpapers","Methodology & help"]
TITLES=["Overview","Data Import & Validation","Trial Balance","Variance Analysis","Financial Statements",*PAGES[5:8],"Audit Workpapers","Methodology & Help"]
PATHS=[
"M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
"M12 16V3m-5 5 5-5 5 5M4 14v6h16v-6",
"M3 4h18v16H3zM3 9h18M3 14h18M10 9v11",
"M4 20v-7m7 7V9m7 11V4",
"M5 3h10l4 4v14H5zM14 3v6h5M9 13h6m-6 4h6",
"M2 18l7-8 4 4 8-9m-6 0h6v6",
"M5 3h14v18H5zM3 8h4m-4 8h4m3-4 2 2 4-5",
"M10 4Q11 12 19 13Q11 14 10 22Q9 14 1 13Q9 12 10 4ZM19 2v6m-3-3h6",
"M3 6h7l2 3h9v11H3zM3 12h18",
"M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M9 9a3 3 0 1 1 4 3l-1 1v1m0 3v.1",
"M5 22V3q4-2 8 0t7 0v10q-3 2-7 0t-8 0",
"M12 2v20m5-15c0-4-10-4-10 1 0 5 10 3 10 8 0 5-10 5-10 1"]
def icon(i):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="{PATHS[i]}" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    return "url(data:image/svg+xml;base64,"+b64encode(svg.encode()).decode()+")"

def setup():
    st.set_page_config(page_title="AuditLens · "+TAG,page_icon=str(LOGO),layout="wide")
    rules=""
    for i in range(len(PAGES)):
        selector=f'.st-key-section label:has(input[value="{i}"])'
        rules+=selector+"::before{mask:"+icon(i)+" center/contain no-repeat}"
        if i in (0,4,7,9):
            group={0:"Workspace",4:"Analytics",7:"Audit tools",9:"Resources"}[i]
            rules+=selector+'{margin-top:36px!important}'+selector+'::after{content:"'+group+'";position:absolute;top:-25px;left:12px;font-size:11px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;color:#aec2de}'
    st.html("<style>"+LOGO.with_name("theme.css").read_text()+rules+"</style>")

def sidebar(demo,restricted,switch):
    with st.sidebar:
        src=b64encode(LOGO.read_bytes()).decode()
        st.html(f'<div class="brand"><img alt="" width="42" src="data:image/png;base64,{src}"><div>AuditLens<small>{TAG}</small></div></div>')
        view=st.radio("Dashboard",PAGES,key="section",label_visibility="collapsed",
                      format_func=lambda v:TITLES[PAGES.index(v)])
        st.divider()
        if not restricted:
            st.toggle("Portfolio demo",key="portfolio_switch",on_change=switch,
                      help="Switching clears imported data and drafts. Demo uses fictional files and offline rules only.")
        st.caption("Fictional data  ·  Offline" if demo else "Local workspace  ·  Education")
    return view

def go(page):
    st.session_state.section=PAGES[page]

def cards(items):
    html='<div class="cards">'
    for label,value,hint,i,color in items:
        html+=f'<div class="tile {color}"><i aria-hidden="true" style="mask:{icon(i)} center/contain no-repeat"></i>{escape(label)}<strong>{escape(str(value))}</strong><small>{escape(hint)}</small></div>'
    st.html(html+"</div>")

def ratio_cards(values,keys,year):
    from ratios import DEFINITIONS
    cards([(k,f"{values[k]:,.2f} {DEFINITIONS[k][2]}" if k in values else "Unavailable",str(year),5,"blue") for k in keys])
