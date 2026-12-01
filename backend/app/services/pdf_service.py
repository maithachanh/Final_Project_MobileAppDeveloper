"""
Professional PDF Travel Itinerary Generator using ReportLab.
Registers full Unicode TrueType fonts (Vietnamese diacritics: Đ, ư, ơ, ả, ã, ỹ, ₫...)
and CJK CID fonts (Japanese Hiragana/Katakana/Kanji, Korean Hangul) so mixed
Vietnamese + Japanese + English itineraries render cleanly with zero UnicodeEncodeError
and zero missing-glyph boxes.
"""
import io
import os
import re
from xml.sax.saxutils import escape as xml_escape
from typing import Dict, Any, Tuple

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

CJK_PATTERN = re.compile(r"([\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]+)")
HANGUL_PATTERN = re.compile(r"([\uac00-\ud7af\u1100-\u11ff]+)")


def _find_unicode_font_paths() -> Tuple[OptionalPath := Any, OptionalPath, OptionalPath, OptionalPath]:
    """Locate regular, bold, italic, and bold-italic TrueType Unicode fonts cross-platform."""
    candidates = [
        # Windows standard Arial (full Vietnamese + currency ₫ + arrows)
        (
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\ariali.ttf",
            r"C:\Windows\Fonts\arialbi.ttf",
        ),
        # Windows Segoe UI
        (
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\segoeuii.ttf",
            r"C:\Windows\Fonts\segoeuiz.ttf",
        ),
        # Linux DejaVu Sans (Docker / Ubuntu / Debian)
        (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf",
        ),
    ]

    # Matplotlib bundled DejaVuSans fallback
    try:
        import matplotlib

        ttf_dir = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
        candidates.append(
            (
                os.path.join(ttf_dir, "DejaVuSans.ttf"),
                os.path.join(ttf_dir, "DejaVuSans-Bold.ttf"),
                os.path.join(ttf_dir, "DejaVuSans-Oblique.ttf"),
                os.path.join(ttf_dir, "DejaVuSans-BoldOblique.ttf"),
            )
        )
    except Exception:
        pass

    for reg, bold, ital, bital in candidates:
        if os.path.exists(reg):
            return (
                reg,
                bold if os.path.exists(bold) else reg,
                ital if os.path.exists(ital) else reg,
                bital if os.path.exists(bital) else (bold if os.path.exists(bold) else reg),
            )
    return (None, None, None, None)


class PDFService:
    def __init__(self):
        self.base_font = "Helvetica"
        self.bold_font = "Helvetica-Bold"
        self.italic_font = "Helvetica-Oblique"
        self.cjk_font = None
        self.hangul_font = None
        self._register_fonts()

    def _register_fonts(self) -> None:
        reg, bold, ital, bital = _find_unicode_font_paths()
        if reg:
            try:
                pdfmetrics.registerFont(TTFont("ViSans", reg))
                pdfmetrics.registerFont(TTFont("ViSans-Bold", bold))
                pdfmetrics.registerFont(TTFont("ViSans-Italic", ital))
                pdfmetrics.registerFont(TTFont("ViSans-BoldItalic", bital))
                registerFontFamily(
                    "ViSans",
                    normal="ViSans",
                    bold="ViSans-Bold",
                    italic="ViSans-Italic",
                    boldItalic="ViSans-BoldItalic",
                )
                self.base_font = "ViSans"
                self.bold_font = "ViSans-Bold"
                self.italic_font = "ViSans-Italic"
            except Exception as exc:
                print(f"PDF Unicode TTFont registration warning: {exc}")

        try:
            pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))
            self.cjk_font = "HeiseiKakuGo-W5"
        except Exception:
            self.cjk_font = None

        try:
            pdfmetrics.registerFont(UnicodeCIDFont("HYSMyeongJo-Medium"))
            self.hangul_font = "HYSMyeongJo-Medium"
        except Exception:
            self.hangul_font = None

    def format_rich_text(self, text: Any) -> str:
        """
        Safely escape XML characters, strip non-BMP color emojis that render as boxes,
        and wrap Japanese/CJK/Korean runs with appropriate registered CID fonts.
        """
        if text is None:
            return ""
        s = str(text)
        # Strip astral-plane emojis (U+10000+) & variation selectors while keeping BMP text
        s = "".join(
            ch for ch in s if ord(ch) <= 0xFFFF and ch not in ("\ufe0f", "\ufe0e", "\u200d")
        )
        s = xml_escape(s)

        if self.cjk_font:
            s = CJK_PATTERN.sub(rf'<font name="{self.cjk_font}">\1</font>', s)
        if self.hangul_font:
            s = HANGUL_PATTERN.sub(rf'<font name="{self.hangul_font}">\1</font>', s)
        return s

    def generate_itinerary_pdf(
        self, itinerary_data: Dict[str, Any], traveler_name: str = "Nguyễn Văn Du Khách"
    ) -> bytes:
        """Generate a multi-page Unicode travel dossier in PDF format."""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36,
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "DocTitle",
            parent=styles["Heading1"],
            fontName=self.bold_font,
            fontSize=20,
            leading=25,
            textColor=colors.HexColor("#0F172A"),
            spaceAfter=6,
        )
        subtitle_style = ParagraphStyle(
            "DocSubtitle",
            parent=styles["Normal"],
            fontName=self.base_font,
            fontSize=11,
            leading=15,
            textColor=colors.HexColor("#475569"),
            spaceAfter=15,
        )
        section_heading = ParagraphStyle(
            "SectionHeading",
            parent=styles["Heading2"],
            fontName=self.bold_font,
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#1E3A8A"),
            spaceBefore=12,
            spaceAfter=6,
        )
        day_heading = ParagraphStyle(
            "DayHeading",
            parent=styles["Heading3"],
            fontName=self.bold_font,
            fontSize=11.5,
            leading=15,
            textColor=colors.HexColor("#0F766E"),
            spaceBefore=10,
            spaceAfter=4,
        )
        body_style = ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontName=self.base_font,
            fontSize=9.5,
            leading=13,
            textColor=colors.HexColor("#1E293B"),
        )
        bold_style = ParagraphStyle(
            "BoldText",
            parent=body_style,
            fontName=self.bold_font,
        )
        address_style = ParagraphStyle(
            "AddressText",
            parent=body_style,
            fontName=self.italic_font,
            fontSize=8.5,
            leading=11,
            textColor=colors.HexColor("#475569"),
        )
        green_style = ParagraphStyle(
            "Green",
            parent=body_style,
            fontName=self.bold_font,
            textColor=colors.HexColor("#047857"),
        )

        f = self.format_rich_text
        elements = []

        dest = itinerary_data.get("destination", "Điểm đến Du lịch")
        origin = itinerary_data.get("origin", "Việt Nam")
        start_d = itinerary_data.get("start_date", "")
        end_d = itinerary_data.get("end_date", "")
        days_count = itinerary_data.get("duration_days", len(itinerary_data.get("days", [])) or 1)

        elements.append(Paragraph("LỊCH TRÌNH DU LỊCH ĐIỀU PHỐI BỞI AI TRAVEL AGENT", title_style))
        elements.append(
            Paragraph(
                f"Chuyến đi: <b>{f(origin)} → {f(dest)}</b> | Thời lượng: <b>{days_count} Ngày ({f(start_d)} đến {f(end_d)})</b>",
                subtitle_style,
            )
        )
        elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#2563EB"), spaceAfter=12))

        budget_vnd = float(itinerary_data.get("budget_in_vnd") or 0)
        actual_cost = float(itinerary_data.get("actual_total_cost_vnd") or 0)
        currency = itinerary_data.get("user_currency", "VND")
        raw_budget = float(itinerary_data.get("user_declared_budget") or 0)

        summary_data = [
            [
                Paragraph("<b>Du khách:</b>", body_style),
                Paragraph(f(traveler_name), body_style),
                Paragraph("<b>Điểm đến:</b>", body_style),
                Paragraph(f(dest), bold_style),
            ],
            [
                Paragraph("<b>Ngày bắt đầu:</b>", body_style),
                Paragraph(f(start_d), bold_style),
                Paragraph("<b>Ngày kết thúc:</b>", body_style),
                Paragraph(f(end_d), bold_style),
            ],
            [
                Paragraph("<b>Ngân sách dự kiến:</b>", body_style),
                Paragraph(f"{raw_budget:,.0f} {f(currency)} ({budget_vnd:,.0f} ₫)", body_style),
                Paragraph("<b>Tổng chi phí thực tế:</b>", body_style),
                Paragraph(f"<b>{actual_cost:,.0f} ₫</b>", green_style),
            ],
            [
                Paragraph("<b>Trạng thái:</b>", body_style),
                Paragraph("ĐÃ XÁC NHẬN (CONFIRMED)", bold_style),
                Paragraph("<b>Hỗ trợ:</b>", body_style),
                Paragraph("AI Travel Companion 24/7", body_style),
            ],
        ]
        summary_table = Table(summary_data, colWidths=[100, 160, 110, 150])
        summary_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                    ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#CBD5E1")),
                    ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(summary_table)
        elements.append(Spacer(1, 14))

        # Flight & Hotel Section
        elements.append(Paragraph("1. THÔNG TIN CHUYẾN BAY & KHÁCH SẠN", section_heading))
        flight = itinerary_data.get("outbound_flight") or {}
        hotel = itinerary_data.get("hotel") or {}
        f_orig = flight.get("origin") or {}
        f_dest = flight.get("destination") or {}

        service_data = [
            [
                Paragraph("<b>Dịch vụ</b>", bold_style),
                Paragraph("<b>Chi tiết vận chuyển / Lưu trú</b>", bold_style),
                Paragraph("<b>Địa chỉ / Tuyến đường</b>", bold_style),
                Paragraph("<b>Chi phí</b>", bold_style),
            ],
            [
                Paragraph("Chuyến bay đi", body_style),
                Paragraph(
                    f"<b>{f(flight.get('airline', 'Hàng không'))}</b> ({f(flight.get('flight_number', ''))})<br/>"
                    f"Thời gian bay: {f(flight.get('flight_duration_formatted', 'Đang cập nhật'))} ({flight.get('stops', 0)} điểm dừng)<br/>"
                    f"Khởi hành: {f(f_orig.get('departure_time', ''))}",
                    body_style,
                ),
                Paragraph(
                    f"{f(f_orig.get('airport', ''))} → {f(f_dest.get('airport', ''))}",
                    address_style,
                ),
                Paragraph(f"{float(flight.get('total_price_vnd') or 0):,.0f} ₫", body_style),
            ],
            [
                Paragraph("Khách sạn", body_style),
                Paragraph(
                    f"<b>{f(hotel.get('name', 'Khách sạn trung tâm'))}</b> ({hotel.get('stars', 4)} sao)<br/>"
                    f"Check-in: {f(hotel.get('check_in', start_d))} ({hotel.get('nights', max(1, days_count - 1))} đêm)<br/>"
                    f"Đánh giá: {hotel.get('rating', 4.8)}/5.0",
                    body_style,
                ),
                Paragraph(f(hotel.get("address", "Trung tâm thành phố")), address_style),
                Paragraph(f"{float(hotel.get('total_stay_cost_vnd') or 0):,.0f} ₫", body_style),
            ],
        ]
        service_table = Table(service_data, colWidths=[80, 190, 170, 80])
        service_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EFF6FF")),
                    ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#BFDBFE")),
                    ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DBEAFE")),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(service_table)
        elements.append(Spacer(1, 14))

        # Day-by-Day Schedule
        elements.append(Paragraph("2. LỊCH TRÌNH CHI TIẾT TỪNG NGÀY (CÓ ĐỊA CHỈ THỰC TẾ)", section_heading))
        days = itinerary_data.get("days", [])
        for day in days:
            day_num = day.get("day_number", 1)
            day_date = day.get("date", "")
            day_theme = day.get("theme", "")
            elements.append(Paragraph(f"NGÀY {day_num} ({f(day_date)}): {f(day_theme)}", day_heading))

            item_rows = [
                [
                    Paragraph("<b>Giờ</b>", bold_style),
                    Paragraph("<b>Hoạt động & Địa điểm</b>", bold_style),
                    Paragraph("<b>Địa chỉ cụ thể</b>", bold_style),
                    Paragraph("<b>Dự toán</b>", bold_style),
                ]
            ]
            for item in day.get("items", []):
                item_rows.append(
                    [
                        Paragraph(f"{f(item.get('start_time', ''))} - {f(item.get('end_time', ''))}", body_style),
                        Paragraph(f"<b>{f(item.get('title', ''))}</b><br/>{f(item.get('notes', ''))}", body_style),
                        Paragraph(f(item.get("address", "Địa chỉ trung tâm")), address_style),
                        Paragraph(f"{float(item.get('estimated_cost_vnd') or 0):,.0f} ₫", body_style),
                    ]
                )

            day_table = Table(item_rows, colWidths=[65, 205, 175, 75])
            day_table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
                        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
                        ("TOPPADDING", (0, 0), (-1, -1), 4),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ]
                )
            )
            elements.append(day_table)
            elements.append(Spacer(1, 8))

        elements.append(Spacer(1, 10))
        elements.append(Paragraph("3. THÔNG TIN KHẨN CẤP & ĐƯỜNG DÂY NÓNG", section_heading))
        emergency_data = [
            [
                Paragraph("<b>Cấp cứu / Cảnh sát / Y tế:</b>", body_style),
                Paragraph("113 / 115 (Việt Nam) | 999 / 112 (Anh & Châu Âu) | 911 (Hoa Kỳ) | 110 / 119 (Nhật Bản)", body_style),
            ],
            [
                Paragraph("<b>Bảo hộ Công dân Việt Nam:</b>", body_style),
                Paragraph("Tổng đài Bảo hộ Công dân: +84 981 84 84 84 | Đại sứ quán tại London: +44 20 7937 1912", body_style),
            ],
            [
                Paragraph("<b>Hỗ trợ Hành trình AI Agent:</b>", body_style),
                Paragraph("Hoạt động 24/7 qua khung chat ứng dụng, tự động cập nhật thời tiết và lịch trình.", body_style),
            ],
        ]
        emergency_table = Table(emergency_data, colWidths=[180, 340])
        emergency_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FEF2F2")),
                    ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#FCA5A5")),
                    ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#FECACA")),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(emergency_table)

        doc.build(elements)
        buffer.seek(0)
        return buffer.getvalue()


pdf_service = PDFService()
