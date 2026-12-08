class Memory:
    def __init__(self):
        # Vole makinesi icin 256 hucreli bellek olusturuyoruz
        self.bellek = [0] * 256
        # Son durumda degisen hucreleri bulmak icin ilk halini sakliyoruz
        self.baslangic_bellegi = [0] * 256

    def oku(self, adres):
        # Adres 0-255 sinirini asarsa basa sarmasi icin & 0xFF kullaniyoruz
        return self.bellek[adres & 0xFF]

    def yaz(self, adres, deger):
        # Degeri 1 bayt (8 bit) olarak bellege kaydediyoruz
        self.bellek[adres & 0xFF] = deger & 0xFF

    def dosya_oku(self, dosya_adi):
        hatalar = []
        try:
            dosya = open(dosya_adi, "r", encoding="utf-8")
        except FileNotFoundError:
            print(f"Error: File '{dosya_adi}' not found.")
            return False

        satir_no = 0
        for satir in dosya:
            satir_no += 1
            temiz = satir.split(";")[0].strip()
            if temiz == "":
                continue

            if ":" not in temiz:
                hatalar.append(f"  Line {satir_no}: missing ':' in '{temiz}'")
                continue

            sol, sag = temiz.split(":", 1)
            sol = sol.strip()
            sag = sag.strip()

            try:
                adres = int(sol, 16)
                if len(sol) > 2 or adres < 0 or adres > 255:
                    hatalar.append(f"  Line {satir_no}: invalid address '{temiz}'")
                    continue
            except ValueError:
                hatalar.append(f"  Line {satir_no}: invalid address '{temiz}'")
                continue

            try:
                deger = int(sag, 16)
                if len(sag) not in (2, 4):
                    hatalar.append(f"  Line {satir_no}: invalid hex value '{temiz}'")
                    continue
            except ValueError:
                hatalar.append(f"  Line {satir_no}: invalid hex value '{temiz}'")
                continue

            if len(sag) == 4:
                self.yaz(adres, deger >> 8)
                self.yaz(adres + 1, deger & 0xFF)
            else:
                self.yaz(adres, deger)

        dosya.close()

        if len(hatalar) > 0:
            print("LOAD ERRORS:")
            for h in hatalar:
                print(h)
            print(f"{len(hatalar)} error(s) found. Program not run.")
            return False

        self.baslangic_bellegi = self.bellek.copy()
        return True

    def degisenleri_bul(self):
        degisenler = []
        for i in range(256):
            if self.bellek[i] != self.baslangic_bellegi[i]:
                degisenler.append(f"[{i:02X}]={self.bellek[i]:02X}")
        return degisenler

