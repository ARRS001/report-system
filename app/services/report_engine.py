import os
import shutil
from datetime import datetime
from openpyxl import load_workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Font, Border, Side, PatternFill
from app.config import TEMPLATE_DIR, OUTPUT_DIR


class ReportEngine:
    """Fill an XLSX template with inspection data and return the output path."""

    # Mapping of variable names to cell coordinates in the template
    # Coordinates are (row, col) 1-indexed for the 立会検査報告書 sheet
    HEADER_MAP = {
        "{{report_no}}": (1, 1),
        "{{inspection_date}}": (4, 1),
        "{{region}}": (4, 2),
        "{{manufacturer}}": (4, 3),
        "{{po_no}}": (5, 1),
        "{{production_lot}}": (5, 3),
        "{{product_code}}": (8, 2),
        "{{product_name}}": (8, 3),
        "{{order_qty}}": (8, 9),
        "{{completed_qty}}": (8, 10),
        "{{sample_qty}}": (8, 11),
    }

    def __init__(self, template_name: str = "冰箱_检品报告模板.xlsx"):
        self.template_path = os.path.join(TEMPLATE_DIR, template_name)
        if not os.path.exists(self.template_path):
            raise FileNotFoundError(f"模板文件不存在: {self.template_path}")

    def generate(self, inspection) -> str:
        """Generate report from inspection data, return output file path."""
        shutil.copy(self.template_path, os.path.join(OUTPUT_DIR, "_temp.xlsx"))
        wb = load_workbook(os.path.join(OUTPUT_DIR, "_temp.xlsx"))

        self._fill_main_sheet(wb, inspection)
        self._fill_key_parts_sheet(wb, inspection)
        self._fill_temperature_sheet(wb, inspection)

        report_no = inspection.report_no or f"REPORT-{inspection.id}"
        safe_name = report_no.replace("/", "-").replace("\\", "-")
        output_path = os.path.join(OUTPUT_DIR, f"{safe_name}.xlsx")
        wb.save(output_path)
        os.remove(os.path.join(OUTPUT_DIR, "_temp.xlsx"))
        return output_path

    def _fill_main_sheet(self, wb, inspection):
        """Fill the 立会検査報告書 sheet."""
        sheet_names = wb.sheetnames
        ws = wb[sheet_names[0]]

        # Fill header fields by cell coordinates
        header_data = {
            (1, 1): getattr(inspection, 'report_no', '') or '',
            (4, 1): getattr(inspection, 'inspection_date', '') or '',
            (4, 2): getattr(inspection, 'region', '') or '',
            (4, 3): getattr(inspection, 'manufacturer', '') or '',
            (5, 1): f"PO：{getattr(inspection, 'po_no', '')}" if getattr(inspection, 'po_no', '') else '',
            (5, 3): f"生産ロット：{getattr(inspection, 'production_lot', '')}" if getattr(inspection, 'production_lot', '') else '',
            (8, 2): getattr(inspection, 'product_code', '') or '',
            (8, 3): getattr(inspection, 'product_name', '') or '',
            (8, 9): float(getattr(inspection, 'order_qty', 0) or 0),
            (8, 10): float(getattr(inspection, 'completed_qty', 0) or 0),
            (8, 11): float(getattr(inspection, 'sample_qty', 0) or 0),
        }

        inspector = getattr(inspection, 'inspector', None)
        if inspector:
            header_data[(4, 4)] = inspector.name

        for (row, col), val in header_data.items():
            ws.cell(row=row, column=col, value=val)

        # Fill inspection items starting from row 13
        items = sorted(inspection.items, key=lambda x: x.sort_order)
        base_row = 13
        for i, item in enumerate(items):
            row = base_row + i * 2  # Each item takes 2 rows
            ws.cell(row=row, column=1, value=item.category or '')
            ws.cell(row=row, column=2, value=item.item_name or '')
            ws.cell(row=row, column=3, value=item.standard_value or '')
            ws.cell(row=row, column=9, value=item.actual_result or '')
            ws.cell(row=row, column=27, value=item.result or '')

            # Insert photo if exists
            if item.result_photo_path and os.path.exists(item.result_photo_path):
                try:
                    img = XLImage(item.result_photo_path)
                    img.width = 120
                    img.height = 90
                    cell_ref = f"M{row}"
                    ws.add_image(img, cell_ref)
                except Exception:
                    pass

    def _fill_key_parts_sheet(self, wb, inspection):
        """Fill the 重要部品確認 sheet."""
        sheet_name = wb.sheetnames[1] if len(wb.sheetnames) > 1 else None
        if not sheet_name:
            return
        ws = wb[sheet_name]

        parts = sorted(inspection.key_parts, key=lambda x: x.sort_order)
        base_row = 3  # Data starts at row 3 (0-indexed in original: row 3)
        for i, part in enumerate(parts):
            row = base_row + i
            ws.cell(row=row, column=1, value=part.part_position or '')
            ws.cell(row=row, column=2, value=part.part_name or '')
            ws.cell(row=row, column=3, value=part.part_spec or '')
            ws.cell(row=row, column=4, value=part.supplier or '')
            ws.cell(row=row, column=11, value=getattr(inspection, 'inspection_date', '') or '')
            ws.cell(row=row, column=12, value=part.result or '')

            # Insert sample photo
            if part.sample_photo_path and os.path.exists(part.sample_photo_path):
                try:
                    img = XLImage(part.sample_photo_path)
                    img.width = 100
                    img.height = 75
                    ws.add_image(img, f"E{row}")
                except Exception:
                    pass
            # Insert production photo
            if part.production_photo_path and os.path.exists(part.production_photo_path):
                try:
                    img = XLImage(part.production_photo_path)
                    img.width = 100
                    img.height = 75
                    ws.add_image(img, f"H{row}")
                except Exception:
                    pass

    def _fill_temperature_sheet(self, wb, inspection):
        """Fill the 冷凍温度測定表 sheet."""
        if len(wb.sheetnames) < 3:
            return
        ws = wb[wb.sheetnames[2]]

        records = inspection.temp_records
        base_row = 9  # Data starts at row 9 (1-indexed)
        for i, rec in enumerate(records):
            row = base_row + i
            ws.cell(row=row, column=1, value=i + 1)
            ws.cell(row=row, column=2, value=rec.serial_no or '')
            ws.cell(row=row, column=3, value=rec.fridge_temp or '')
            ws.cell(row=row, column=4, value=rec.freezer_temp or '')
            ws.cell(row=row, column=5, value=rec.gear_position or '')
