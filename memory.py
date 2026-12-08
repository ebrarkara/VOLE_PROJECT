class Memory:
    def __init__(self):
        self.bellek = [0] * 256
        self.baslangic_bellegi = [0] * 256

    def oku(self, adres):
        return self.bellek[adres & 0xFF]

    def yaz(self, adres, deger):
        self.bellek[adres & 0xFF] = deger & 0xFF

    def dosya_oku(self, dosya_adi):
        hatalar = []
        yuklenecekler = []

        try:
            with open(dosya_adi, "r", encoding="utf-8") as dosya:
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
                        if len(sol) != 2 or adres < 0 or adres > 255:
                            hatalar.append(f"  Line {satir_no}: invalid address '{temiz}'")
                            continue
                        if len(sag) == 4 and adres == 255:
                            hatalar.append(f"  Line {satir_no}: address overflow '{temiz}'")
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
                        yuklenecekler.append((adres, deger >> 8))
                        yuklenecekler.append((adres + 1, deger & 0xFF))
                    else:
                        yuklenecekler.append((adres, deger))

        except FileNotFoundError:
            print(f"Error: File '{dosya_adi}' not found.")
            return False

        if len(hatalar) > 0:
            print("LOAD ERRORS:")
            for h in hatalar:
                print(h)
            print(f"{len(hatalar)} error(s) found. Program not run.")
            return False

        for adres, bayt in yuklenecekler:
            self.yaz(adres, bayt)

        self.baslangic_bellegi = self.bellek.copy()
        return True

    def degisenleri_bul(self):
        degisenler = []
        for i in range(256):
            if self.bellek[i] != self.baslangic_bellegi[i]:
                degisenler.append(f"[{i:02X}]={self.bellek[i]:02X}")
        return degisenler


