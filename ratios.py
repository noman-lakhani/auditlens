"""Annual ratios. Opening amounts come only from the immediately preceding year."""

DEFINITIONS={
    "Current ratio":("Current assets","Current liabilities","x"),
    "Quick ratio":("Cash + Short-term investments + Accounts receivable","Current liabilities","x"),
    "Cash ratio":("Cash","Current liabilities","x"),
    "Gross profit margin":("Gross profit","Revenue","%"),
    "Operating profit margin":("Operating income","Revenue","%"),
    "Net profit margin":("Net income","Revenue","%"),
    "Return on assets":("Net income","Average Total assets","%"),
    "Return on equity":("Net income","Average Equity","%"),
    "Receivables turnover":("Net credit sales","Average Accounts receivable","x"),
    "Days sales outstanding":("Average Accounts receivable","Net credit sales","days"),
    "Inventory turnover":("Cost of goods sold","Average Inventory","x"),
    "Days inventory outstanding":("Average Inventory","Cost of goods sold","days"),
    "Debt to equity":("Interest-bearing debt","Equity","x"),
    "Debt to assets":("Interest-bearing debt","Total assets","%"),
    "Interest coverage":("Operating income","Interest expense","x")}


def calculate(data):
    ratios,details={},[]
    for year,d in sorted(data.items()):
        ratios[year]={}
        for name,(num,den,unit) in DEFINITIONS.items():
            missing=[]
            def term(label):
                avg=label.startswith("Average ")
                field=label.removeprefix("Average ")
                vals=[]
                for y in ([year-1,year] if avg else [year]):
                    if field not in data.get(y,{}):
                        missing.append(f"{field} ({y})")
                    else:
                        vals.append(data[y][field])
                return sum(vals)/(2 if avg else 1)
            a=sum(term(x) for x in num.split(" + "))
            num_missing=bool(missing)
            prior_missing=len(missing)
            b=term(den)
            scale={"%":100,"days":365,"x":1}[unit]
            why="Missing "+", ".join(missing) if missing else "Zero denominator" if not b else ""
            if not why and b<0:
                why="Negative denominator • interpret the underlying balances separately"
            if not why and a<0 and name in ("Inventory turnover","Receivables turnover","Days sales outstanding","Days inventory outstanding"):
                why="Negative activity or average balance"
            value=None if why else a/b*scale
            if value is not None:
                ratios[year][name]=value
            details.append({"Year":year,"Ratio":name,"Numerator":num,"Denominator":den,
                            "Numerator value":None if num_missing else a,"Denominator value":None if len(missing)>prior_missing else b,
                            "Scale":scale,"Unit":unit,"Value":value,"Unavailable reason":why})
    return ratios,details


def movements(data,fields,years,threshold,ratio=False):
    out=[]
    for field in fields:
        for i,y in enumerate(sorted(years)):
            now=data[y].get(field)
            old=data.get(y-1,{}).get(field) if y-1 in years else None
            change=now-old if old is not None and now is not None else None
            pct=None if change is None or old==0 else change*100/abs(old)
            status=("Missing" if now is None else "No adjacent base" if old is None else
                    "From zero" if old==0 and now!=0 else "Sign reversal" if old*now<0 else
                    "Threshold met" if pct is not None and abs(pct)>=threshold and change else "Within screen")
            out.append({"Series":field,"Year":y,"Value":now,"Prior":old,"Change":change,"YoY %":pct,
                        "Screen":status,"Unit":DEFINITIONS[field][2] if ratio else "currency"})
    return out


def endpoints(data,fields,years):
    a,b=min(years),max(years)
    for name in fields:
        start,end=data[a].get(name),data[b].get(name)
        growth=(end-start)/abs(start)*100 if start and end is not None else None
        cagr=((end/start)**(1/(b-a))-1)*100 if b>a and start and start>0 and end and end>0 else None
        gaps=[str(y) for y in range(a,b+1) if y not in years or name not in data.get(y,{})]
        coverage="Gap or omitted year: "+", ".join(gaps) if gaps else "Single year" if a==b else "Complete"
        if a==b:
            growth=None
        yield {"Series":name,"Coverage":coverage,"Start":a,"End":b,"Elapsed years":b-a,"Growth %":growth,"CAGR %":cagr}
