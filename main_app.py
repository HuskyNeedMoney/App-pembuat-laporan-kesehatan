import math
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, Label, Button
from textual.containers import ScrollableContainer, Grid, Vertical

class KesehatanApp(App):
    CSS = """
    Screen {
        align: center middle;
        padding: 1;
    }
    #main-container {
        width: 85;
        height: 85%;
        border: solid $accent;
        background: $panel;
    }
    #form-container {
        width: 100%;
        height: auto;
        padding: 1 2;
    }
    #title-label {
        margin-bottom: 1;
        text-style: bold;
    }

    #form-grid {
        grid-size: 2;          
        grid-columns: 28 48;    
        grid-rows: 3;          
        grid-gutter: 1;        
        height: auto;
        width: 100%;
        margin-bottom: 1; 
    }
    #form-grid Label {
        text-style: bold;
        height: 3;
        content-align: left middle; 
    }
    #form-grid Input {
        width: 100%;           
    }
    #btn_hitung {
        margin-top: 1;
        margin-bottom: 1;
        width: 100%;
        height: 3;
    }
    """

    TITLE = "Program Penghitung Indikator Kesehatan"
    BINDINGS = [("q", "quit", "Keluar")]

    def compose(self) -> ComposeResult:
        yield Header()
        
        with ScrollableContainer(id="main-container"):
            with Vertical(id="form-container"):
                yield Label("[b]FORM DATA KESEHATAN[/b]\n", id="title-label")

                with Grid(id="form-grid"):
                    yield Label("Nama:")
                    yield Input(placeholder="Masukkan Nama", id="nama")
                    
                    yield Label("Umur:")
                    yield Input(placeholder="Contoh: 21", id="umur")
                    
                    yield Label("Jenis Kelamin (L/P):")
                    yield Input(placeholder="L atau P", id="jk")
                    
                    yield Label("Berat Badan (kg):")
                    yield Input(placeholder="Contoh: 70", id="berat")
                    
                    yield Label("Tinggi Badan (cm):")
                    yield Input(placeholder="Contoh: 170", id="tinggi")
                    
                    yield Label("Lingkar Leher (cm):")
                    yield Input(placeholder="Contoh: 38", id="leher")
                    
                    yield Label("Lingkar Pinggang (cm):")
                    yield Input(placeholder="Contoh: 80", id="pinggang")
                    
                    yield Label("Lingkar Pinggul (cm):")
                    yield Input(placeholder="Khusus Perempuan (P)", id="pinggul")

                yield Button("Hitung & Simpan Data", variant="primary", id="btn_hitung")

        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn_hitung":
            try:
                # 1. Ambil data dari widget Input
                nama = self.query_one("#nama", Input).value.strip()
                umur_str = self.query_one("#umur", Input).value.strip()
                jk = self.query_one("#jk", Input).value.strip().upper()
                berat_str = self.query_one("#berat", Input).value.strip()
                tinggi_str = self.query_one("#tinggi", Input).value.strip()
                leher_str = self.query_one("#leher", Input).value.strip()
                pinggang_str = self.query_one("#pinggang", Input).value.strip()
                pinggul_str = self.query_one("#pinggul", Input).value.strip()

                # Validasi nama kosong
                if not nama:
                    self.notify("Nama tidak boleh kosong!", title="Kesalahan Input", severity="error")
                    return

                # Konversi tipe data
                umur = int(umur_str)
                berat = float(berat_str)
                tinggi = float(tinggi_str)
                leher = float(leher_str)
                pinggang = float(pinggang_str)
                
                pinggul = 0.0
                if jk == 'P':
                    if not pinggul_str:
                        self.notify("Lingkar pinggul wajib diisi untuk Perempuan!", title="Kesalahan Input", severity="error")
                        return
                    pinggul = float(pinggul_str)

                # Validasi jenis kelamin
                if jk not in ['L', 'P']:
                    self.notify("Jenis Kelamin harus L atau P!", title="Kesalahan Input", severity="error")
                    return

                # 2. Perhitungan Rumus
                tinggi_m = tinggi / 100
                bmi = berat / (tinggi_m ** 2)

                if jk == 'L':
                    bmr = (10 * berat) + (6.25 * tinggi) - (5 * umur) + 5
                    body_fat = 495 / (1.0324 - 0.19077 * math.log10(pinggang - leher) + 0.15456 * math.log10(tinggi)) - 450
                else:
                    bmr = (10 * berat) + (6.25 * tinggi) - (5 * umur) - 161
                    body_fat = 495 / (1.29579 - 0.35004 * math.log10(pinggang + pinggul - leher) + 0.22100 * math.log10(tinggi)) - 450

                # Kategori BMI
                if bmi < 18.5:
                    kat_bmi = "Underweight"
                elif 18.5 <= bmi <= 24.9:
                    kat_bmi = "Normal"
                else:
                    kat_bmi = "Overweight"

                # Kategori Body Fat
                if jk == 'L':
                    if body_fat < 14:
                        kat_fat = "Rendah"
                    elif 14 <= body_fat <= 24:
                        kat_fat = "Ideal"
                    else:
                        kat_fat = "Tinggi"
                else:
                    if body_fat < 21:
                        kat_fat = "Rendah"
                    elif 21 <= body_fat <= 31:
                        kat_fat = "Ideal"
                    else:
                        kat_fat = "Tinggi"

                # Logic saran
                saran = ""
                if kat_bmi == "Normal" and kat_fat == "Tinggi":
                    saran = (
                        "Kondisi: Skinny Fat (Berat normal, lemak tinggi).\n"
                        f"Saran Nutrisi: Lakukan Body Recomposition. Konsumsi kalori harian di angka Maintenance (sekitar TDEE), tinggikan protein (1.6-2g/kg BB). JANGAN makan di bawah BMR ({bmr:.0f} kkal).\n"
                        "Saran Latihan: Fokus latihan beban (Resistance Training) 3-4x seminggu untuk bangun otot, batasi kardio berlebih."
                    )
                elif kat_bmi == "Overweight" or kat_fat == "Tinggi":
                    saran = (
                        "Kondisi: Overweight / Kadar Lemak Tinggi.\n"
                        f"Saran Nutrisi: Lakukan Defisit Kalori (kurangi 300-500 kkal dari TDEE). Batas suci konsumsi harian Anda adalah BMR ({bmr:.0f} kkal), jangan kurang dari itu agar metabolisme tidak rusak.\n"
                        "Saran Latihan: Kombinasikan latihan beban untuk menjaga massa otot dengan kardio intensitas sedang (jalan cepat, bersepeda) 150 menit/minggu."
                    )
                elif kat_bmi == "Underweight" or kat_fat == "Rendah":
                    saran = (
                        "Kondisi: Underweight / Kurang Massa Otot & Lemak.\n"
                        f"Saran Nutrisi: Lakukan Surplus Kalori (Lean Bulking), makan 300-500 kkal di atas TDEE (Otomatis di atas BMR Anda yaitu {bmr:.0f} kkal). Fokus makanan padat gizi.\n"
                        "Saran Latihan: Fokus utama pada latihan beban dengan prinsip progressive overload (naik beban bertahap). Kurangi kardio berintensitas tinggi."
                    )
                else:
                    saran = (
                        "Kondisi: Prima / Ideal (Kondisi Maintenance).\n"
                        f"Saran Nutrisi: Konsumsi kalori sesuai TDEE Anda untuk mempertahankan berat badan saat ini. Jaga kualitas makanan makro & mikro.\n"
                        "Saran Latihan: Lanjutkan pola latihan Anda. Fokus pada peningkatan performa, kekuatan, atau ketahanan fisik."
                    )

                # 3. Format Teks untuk File
                hasil_teks = (
                    f"Nama: {nama}\n"
                    f"BMI: {bmi:.2f} ({kat_bmi})\n"
                    f"BMR: {bmr:.2f} kkal/hari\n"
                    f"Body Fat: {body_fat:.2f}% ({kat_fat})\n"
                    f"{saran}\n"
                    f"{'-'*30}\n"
                )

                # Simpan ke file (append mode)
                with open("data_kesehatan.txt", "a") as file:
                    file.write(hasil_teks)
                
                # Memunculkan notifikasi Toast Sukses
                self.notify("Data Telah Disimpan ke 'data_kesehatan.txt'!", title="Sukses Perhitungan", timeout=4)

                # Reset form input untuk orang berikutnya
                self.query_one("#nama", Input).value = ""
                self.query_one("#umur", Input).value = ""
                self.query_one("#jk", Input).value = ""
                self.query_one("#berat", Input).value = ""
                self.query_one("#tinggi", Input).value = ""
                self.query_one("#leher", Input).value = ""
                self.query_one("#pinggang", Input).value = ""
                self.query_one("#pinggul", Input).value = ""

            except ValueError:
                self.notify("Mohon masukkan angka yang valid untuk data numerik.", title="Error Konversi", severity="error")
            except Exception as e:
                self.notify(f"Terjadi kesalahan: {e}", title="Error Sistem", severity="error")

if __name__ == "__main__":
    app = KesehatanApp()
    app.run()
