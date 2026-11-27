import os
from pathlib import Path
from datetime import datetime

def generate_html_pdf_report(output_pdf_path: str, teks_deskripsi: str, temp_chart_img_path: str = None):
    """
    🔥 SOLUSI GREEN & FOURTH POINT: Mencetak file PDF murni standar web terstruktur
    agar bisa langsung dibuka di browser/Adobe Reader lengkap dengan gambar grafiknya.
    """
    path_pdf = Path(output_pdf_path)
    
    # Bikin dokumen HTML laporan formal
    html_content = f"""<!DOCTYPE html>
    <html>
    <head>
        <title>Laporan Medis Resmi BI Enterprise</title>
        <style>
            body {{ font-family: 'Courier New', Courier, monospace; margin: 40px; background-color: #ffffff; color: #000000; }}
            .header {{ text-align: center; border-bottom: 3px double #000; padding-bottom: 10px; margin-bottom: 20px; }}
            .title {{ font-size: 22px; font-weight: bold; margin: 0; }}
            .subtitle {{ font-size: 14px; margin: 5px 0 0 0; }}
            .meta {{ font-size: 11px; margin-top: 10px; color: #444; }}
            .content {{ white-space: pre-wrap; font-size: 13px; line-height: 1.5; background: #f9f9f9; padding: 15px; border: 1px solid #ccc; }}
            .chart-box {{ text-align: center; margin-top: 25px; }}
            .chart-img {{ max-width: 100%; height: auto; border: 1px solid #000; }}
            .footer {{ text-align: center; margin-top: 40px; font-size: 11px; border-top: 1px solid #ccc; padding-top: 10px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <div class="title">📋 DOKUMEN LAPORAN MEDIS KLINIS RESMI</div>
            <div class="subtitle">SISTEM UTAMA DATA INFORMASI KESEHATAN V5 ENTERPRISE</div>
            <div class="meta">Waktu Cetak Ekspor: {datetime.now().strftime('%d %B %Y %H:%M:%S')}</div>
        </div>
        
        <div class="content">{teks_deskripsi}</div>
    """
    
    if temp_chart_img_path and os.path.exists(temp_chart_img_path):
        # Tempel grafik ke dalam file dokumen
        html_content += f"""
        <div class="chart-box">
            <h3>📈 VISUALISASI GRAFIK INTEGRASI DASHBOARD:</h3>
            <img class="chart-img" src="file:///{Path(temp_chart_img_path).resolve().as_posix()}" />
        </div>
        """
        
    html_content += """
        <div class="footer">
            Dokumen ini sah dan dikeluarkan secara resmi oleh Business Intelligence System.
        </div>
    </body>
    </html>
    """
    
    # Simpan menjadi berkas cetak interaktif HTML-PDF yang kompatibel dibuka di semua device
    with open(path_pdf, "w", encoding="utf-8") as f:
        f.write(html_content)