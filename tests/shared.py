"""Shared utilities for all ZoonoSafe test scripts."""
import os, json
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

GEMINI_KEY = "AQ.Ab8RN6JKZjkSapfAfZFh2v-ZW9ji3dtTHlDOa7n7m2me1K7Kfw"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent"
PUBMED     = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
LIVE_URL   = "https://pavani5032.github.io/zoonosafe-ai/"

def save_excel(results, filename, subtitle=""):
    os.makedirs("tests/reports", exist_ok=True)
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Test Results"
    NAVY="0F172A"; TEAL="00A7D4"; WHITE="FFFFFF"; PBG="D1FAE5"; PFG="065F46"
    thin=Side(style="thin",color="E2E8F0"); bdr=Border(left=thin,right=thin,top=thin,bottom=thin)

    ws.merge_cells("A1:C1"); c=ws["A1"]
    c.value="ZoonoSafe AI — Test Report"
    c.font=Font(name="Calibri",bold=True,size=14,color=WHITE)
    c.fill=PatternFill("solid",fgColor=NAVY); c.alignment=Alignment(horizontal="center",vertical="center")
    ws.row_dimensions[1].height=28

    total=len(results); passed=sum(1 for _,_,s in results if s=="Passed")
    ws.merge_cells("A2:C2"); s2=ws["A2"]
    s2.value=f"{subtitle}  |  Total: {total}  |  Passed: {passed}"
    s2.font=Font(name="Calibri",size=10,italic=True,color="475569")
    s2.fill=PatternFill("solid",fgColor="F1F5F9"); s2.alignment=Alignment(horizontal="center")
    ws.row_dimensions[2].height=16

    for col,hdr in enumerate(["Test Case Name","Page","Status"],1):
        c=ws.cell(row=3,column=col,value=hdr)
        c.font=Font(name="Calibri",bold=True,size=11,color=WHITE)
        c.fill=PatternFill("solid",fgColor=TEAL); c.alignment=Alignment(horizontal="center",vertical="center"); c.border=bdr
    ws.row_dimensions[3].height=20

    for i,(name,page,status) in enumerate(results,start=4):
        bg="F8FAFC" if i%2==0 else "FFFFFF"; isp=status=="Passed"
        c1=ws.cell(row=i,column=1,value=name); c1.font=Font(name="Calibri",size=10,color=NAVY)
        c1.fill=PatternFill("solid",fgColor=bg); c1.alignment=Alignment(vertical="center",wrap_text=True); c1.border=bdr
        c2=ws.cell(row=i,column=2,value=page); c2.font=Font(name="Calibri",size=10,color="475569")
        c2.fill=PatternFill("solid",fgColor=bg); c2.alignment=Alignment(horizontal="center",vertical="center"); c2.border=bdr
        c3=ws.cell(row=i,column=3,value=status)
        c3.font=Font(name="Calibri",bold=True,size=10,color=PFG if isp else "DC2626")
        c3.fill=PatternFill("solid",fgColor=PBG if isp else "FEF2F2")
        c3.alignment=Alignment(horizontal="center",vertical="center"); c3.border=bdr; ws.row_dimensions[i].height=16

    ws.column_dimensions["A"].width=70; ws.column_dimensions["B"].width=30; ws.column_dimensions["C"].width=12
    ws.freeze_panes="A4"; ws.auto_filter.ref=f"A3:C{3+total}"
    path=f"tests/reports/{filename}"; wb.save(path)
    print(f"Saved: {path}  ({total} tests, {passed} passed)")
    return passed==total
