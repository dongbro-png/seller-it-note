# -*- coding: utf-8 -*-
"""첫 글의 예시 엑셀 파일을 만든다. 수식은 글에 적은 것과 같다."""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

out = Path(__file__).parent.parent / "static" / "assets" / "files" / "smartstore-fee-sample.xlsx"
wb = Workbook()
ws = wb.active
ws.title = "수수료계산"
head_fill = PatternFill("solid", fgColor="0F5F5A")
in_fill = PatternFill("solid", fgColor="FFF7DD")
calc_fill = PatternFill("solid", fgColor="E7F1EF")
thin = Side(style="thin", color="D5DBD9")
border = Border(left=thin, right=thin, top=thin, bottom=thin)

ws["A1"], ws["B1"], ws["C1"] = "Npay 수수료율", 0.01947, "영세 등급 예시값. 내 요율로 바꾸세요 (정산관리 > 정산 내역 > 나의 수수료 정보)"
ws["A2"], ws["B2"], ws["C2"] = "판매수수료율", 0.03, "판매자 마케팅 링크로 들어온 주문은 1%"
for r in (1, 2):
    ws[f"A{r}"].font = Font(bold=True)
    ws[f"B{r}"].number_format = "0.000%"
    ws[f"B{r}"].fill = in_fill
    ws[f"B{r}"].border = border
    ws[f"C{r}"].font = Font(color="6F7B79", size=10)

heads = ["상품명", "판매가", "즉시할인", "구매자가 낸 배송비", "원가", "포장비", "실제 택배비", "결제가", "Npay 수수료", "판매수수료", "개당 남는 돈", "마진율"]
for i, h in enumerate(heads, 1):
    c = ws.cell(row=4, column=i, value=h)
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = head_fill
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = border
rows = [("예시 상품 (유료배송)", 20000, 1000, 3000, 9000, 400, 3300), ("예시 상품 (무료배송)", 20000, 1000, 0, 9000, 400, 3300)]
for r in range(5, 15):
    vals = rows[r - 5] if r - 5 < len(rows) else None
    if vals:
        for i, v in enumerate(vals, 1):
            ws.cell(row=r, column=i, value=v)
    ws[f"H{r}"] = f'=IF(B{r}="","",B{r}-C{r})'
    ws[f"I{r}"] = f'=IF(B{r}="","",ROUND((H{r}+D{r})*$B$1,0))'
    ws[f"J{r}"] = f'=IF(B{r}="","",ROUND(H{r}*$B$2,0))'
    ws[f"K{r}"] = f'=IF(B{r}="","",H{r}+D{r}-I{r}-J{r}-E{r}-F{r}-G{r})'
    ws[f"L{r}"] = f'=IF(OR(B{r}="",H{r}=0),"",K{r}/H{r})'
    for col in range(1, 13):
        c = ws.cell(row=r, column=col)
        c.border = border
        if 2 <= col <= 7:
            c.fill = in_fill
            c.number_format = "#,##0"
        elif 8 <= col <= 11:
            c.fill = calc_fill
            c.number_format = "#,##0"
        elif col == 12:
            c.fill = calc_fill
            c.number_format = "0.0%"
ws["A16"] = "노란 칸은 직접 넣는 칸, 초록 칸은 수식입니다. 예시 숫자는 설명을 위해 지어낸 값입니다."
ws["A17"] = "개당 남는 돈은 부가세를 정산하기 전 금액입니다. 요율과 기준은 바뀔 수 있으니 판매자센터에서 확인하세요."
ws["A18"] = "셀러 IT 작업노트 · https://dongbro-png.github.io/seller-it-note/"
for r in (16, 17, 18):
    ws[f"A{r}"].font = Font(color="6F7B79", size=10)
widths = [24, 11, 11, 13, 11, 10, 12, 11, 13, 12, 13, 10]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.row_dimensions[4].height = 34
ws.freeze_panes = "B5"
wb.properties.creator = "셀러 IT 작업노트"
wb.properties.lastModifiedBy = "셀러 IT 작업노트"
wb.save(out)
print("saved", out, out.stat().st_size)
