import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class AnalyticsDialog(ctk.CTkToplevel):
    def __init__(self, parent, data_row):
        super().__init__(parent)

        self.data_row = data_row
        user_name = str(data_row[1]).upper() if len(data_row) > 1 else "PENGGUNA"

        self.title(f"📊 Health Analytics & Chart - {user_name}")
        self.geometry("700x600")
        self.minsize(600, 500)

        self.transient(parent)
        self.grab_set()

        self._render_charts()

    def _render_charts(self):
        try:
            height_m = float(self.data_row[6]) / 100
            weight = float(self.data_row[7])
            age = int(self.data_row[3])
            gender = str(self.data_row[5])
            
            bmi = round(weight / (height_m ** 2), 1)
            
            # Hitung BMR (Mifflin-St Jeor)
            if "Pria" in gender:
                bmr = (10 * weight) + (6.25 * float(self.data_row[6])) - (5 * age) + 5
            else:
                bmr = (10 * weight) + (6.25 * float(self.data_row[6])) - (5 * age) - 161
            
            tdee = bmr * 1.375 # Kategori moderat standar
            
        except Exception:
            bmi, bmr, tdee = 22.0, 1500, 2000 # Fallback default

        # Styling Matplotlib ke Dark Theme
        plt.style.use('dark_background')
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7, 4.5), facecolor='#1a1a1a')
        fig.tight_layout(pad=4.0)

        # Chart 1: Bar Chart Konsumsi Energi (BMR vs TDEE)
        categories = ['BMR (Basal)', 'TDEE (Daily)']
        values = [bmr, tdee]
        colors = ['#8B5CF6', '#10B981']
        
        bars = ax1.bar(categories, values, color=colors, width=0.5)
        ax1.set_title("Proyeksi Kebutuhan Kalori (kcal)", fontsize=11, fontweight='bold', pad=10)
        ax1.set_facecolor('#1a1a1a')
        ax1.grid(axis='y', linestyle='--', alpha=0.3)
        
        for bar in bars:
            yval = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2, yval + 30, f"{int(yval)}", ha='center', va='bottom', fontsize=9, fontweight='bold')

        # Chart 2: Gauge / Indicator Indeks Massa Tubuh (BMI)
        bmi_categories = ['Underweight', 'Normal', 'Overweight', 'Obesity']
        bmi_values = [18.5, 24.9, 29.9, 35.0]
        
        ax2.axhline(y=bmi, color='#F59E0B', linestyle='-', linewidth=3, label=f'BMI Pasien ({bmi})')
        ax2.set_title(f"Indeks Massa Tubuh (BMI: {bmi})", fontsize=11, fontweight='bold', pad=10)
        ax2.set_facecolor('#1a1a1a')
        ax2.set_xticks([])
        ax2.set_ylim(15, 38)
        
        # Color Bands
        ax2.axhspan(15, 18.5, color='#3B82F6', alpha=0.3, label='Sangat Kurang')
        ax2.axhspan(18.5, 24.9, color='#10B981', alpha=0.3, label='Normal')
        ax2.axhspan(24.9, 29.9, color='#F59E0B', alpha=0.3, label='Kelebihan')
        ax2.axhspan(29.9, 38, color='#EF4444', alpha=0.3, label='Obesitas')
        ax2.legend(loc='upper left', fontsize=8)

        # Embed ke CustomTkinter
        canvas = FigureCanvasTkAgg(fig, master=self)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=15)