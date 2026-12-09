from float8 import topla as float8_topla, ondalik_yap


class CPU:
    def __init__(self, bellek, baslangic_adresi=0):
        self.bellek = bellek
        self.yazmaclar = [0] * 16              
        self.sayac = baslangic_adresi & 255    
        self.cikti = []                        
        self.izleme = []                      
        self.durma_sebebi = ""

    def isaretli_yap(self, sayi):
        if sayi >= 128:
            return sayi - 256
        return sayi

    def calistir(self):
        adim = 0

        while True:
            if adim >= 1000:
                self.durma_sebebi = "STEP LIMIT REACHED"
                self.izleme.append(f"  {adim:<4} STEP LIMIT REACHED")
                break

            adim += 1
            mevcut_pc = self.sayac

            bayt1 = self.bellek.oku(mevcut_pc)
            bayt2 = self.bellek.oku(mevcut_pc + 1)
            ir = (bayt1 << 8) | bayt2

            self.sayac = (self.sayac + 2) & 255

            op = (bayt1 >> 4) & 15
            r = bayt1 & 15
            x = (bayt2 >> 4) & 15
            y = bayt2 & 15
            xy = bayt2

            komut_metni = ""
            etki_metni = ""

            if op == 1:
                deger = self.bellek.oku(xy)
                self.yazmaclar[r] = deger
                komut_metni = f"LOAD R{r:X} <- [{xy:02X}]"
                etki_metni = f"R{r:X} <- {deger:02X}"

            elif op == 2:
                self.yazmaclar[r] = xy
                komut_metni = f"LOAD R{r:X} <- {xy:02X}"
                etki_metni = f"R{r:X} <- {xy:02X}"

            elif op == 3:
                deger = self.yazmaclar[r]
                self.bellek.yaz(xy, deger)
                komut_metni = f"STORE [{xy:02X}] <- R{r:X}"
                etki_metni = f"[{xy:02X}] <- {deger:02X}"

            elif op == 4:
                deger = self.yazmaclar[x]
                self.yazmaclar[y] = deger
                komut_metni = f"MOVE R{y:X} <- R{x:X}"
                etki_metni = f"R{y:X} <- {deger:02X}"

            elif op == 5:
                s1 = self.isaretli_yap(self.yazmaclar[x])
                s2 = self.isaretli_yap(self.yazmaclar[y])
                toplam_isaretli = s1 + s2
                sonuc = (self.yazmaclar[x] + self.yazmaclar[y]) & 255
                self.yazmaclar[r] = sonuc
                komut_metni = f"ADD R{r:X} <- R{x:X} + R{y:X}"
                if toplam_isaretli < -128 or toplam_isaretli > 127:
                    etki_metni = f"R{r:X} <- {sonuc:02X} (overflow)"
                else:
                    etki_metni = f"R{r:X} <- {sonuc:02X}"

            elif op == 6:
                sonuc = float8_topla(self.yazmaclar[x], self.yazmaclar[y])
                komut_metni = f"ADDF R{r:X} <- R{x:X} + R{y:X}"
                if sonuc == "OVERFLOW":
                    self.sayac = mevcut_pc
                    self.durma_sebebi = "FLOAT OVERFLOW"
                    etki_metni = "FLOAT OVERFLOW"
                    self.izleme.append(f"  {adim:<4} {mevcut_pc:02X}   {ir:04X}  {komut_metni:<18} {etki_metni}")
                    break
                self.yazmaclar[r] = sonuc
                etki_metni = f"R{r:X} <- {sonuc:02X}"

            elif op == 7:
                sonuc = self.yazmaclar[x] | self.yazmaclar[y]
                self.yazmaclar[r] = sonuc
                komut_metni = f"OR R{r:X} <- R{x:X} | R{y:X}"
                etki_metni = f"R{r:X} <- {sonuc:02X}"

            elif op == 8:
                sonuc = self.yazmaclar[x] & self.yazmaclar[y]
                self.yazmaclar[r] = sonuc
                komut_metni = f"AND R{r:X} <- R{x:X} & R{y:X}"
                etki_metni = f"R{r:X} <- {sonuc:02X}"

            elif op == 9:
                sonuc = self.yazmaclar[x] ^ self.yazmaclar[y]
                self.yazmaclar[r] = sonuc
                komut_metni = f"XOR R{r:X} <- R{x:X} ^ R{y:X}"
                etki_metni = f"R{r:X} <- {sonuc:02X}"

            elif op == 10:  
                deger = self.yazmaclar[r]
                kaydirma = y & 7
                sonuc = ((deger >> kaydirma) | (deger << (8 - kaydirma))) & 255
                self.yazmaclar[r] = sonuc
                komut_metni = f"ROR R{r:X}, {y:X}"
                etki_metni = f"R{r:X} <- {sonuc:02X}"

            elif op == 11:  
                komut_metni = f"JMP R{r:X} == R0 -> {xy:02X}"
                if self.yazmaclar[r] == self.yazmaclar[0]:
                    self.sayac = xy
                    etki_metni = f"PC <- {xy:02X}"
                else:
                    etki_metni = "no jump"

            elif op == 12:  
                self.sayac = mevcut_pc
                komut_metni = "HALT"
                etki_metni = "halted"
                self.durma_sebebi = "HALT"
                self.izleme.append(f"  {adim:<4} {mevcut_pc:02X}   {ir:04X}  {komut_metni:<18} {etki_metni}")
                break

            elif op == 13:  
                hedef_adres = self.yazmaclar[y]
                deger = self.bellek.oku(hedef_adres)
                self.yazmaclar[r] = deger
                komut_metni = f"LOADI R{r:X} <- [R{y:X}]"
                etki_metni = f"R{r:X} <- [{hedef_adres:02X}] ({deger:02X})"

            elif op == 14:  
                hedef_adres = self.yazmaclar[y]
                deger = self.yazmaclar[r]
                self.bellek.yaz(hedef_adres, deger)
                komut_metni = f"STOREI [R{y:X}] <- R{r:X}"
                etki_metni = f"[{hedef_adres:02X}] <- {deger:02X}"

            elif op == 15:  
                deger = self.yazmaclar[r]
                if y == 0:
                    metin = f"{deger:02X}"
                    mod_adi = "hex"
                elif y == 1:
                    metin = str(self.isaretli_yap(deger))
                    mod_adi = "dec"
                elif y == 2:
                    metin = chr(deger)
                    mod_adi = "char"
                elif y == 3:
                    metin = ondalik_yap(deger)
                    mod_adi = "float"
                else:
                    self.sayac = mevcut_pc
                    self.durma_sebebi = f"INVALID INSTRUCTION at PC={mevcut_pc:02X}"
                    self.izleme.append(f"  {adim:<4} {mevcut_pc:02X}   {ir:04X}  {self.durma_sebebi}")
                    break

                self.cikti.append(metin)
                komut_metni = f"OUT R{r:X} ({mod_adi})"
                etki_metni = f"out '{metin}'"

            else:
                self.sayac = mevcut_pc
                self.durma_sebebi = f"INVALID INSTRUCTION at PC={mevcut_pc:02X}"
                self.izleme.append(f"  {adim:<4} {mevcut_pc:02X}   {ir:04X}  {self.durma_sebebi}")
                break

            self.izleme.append(f"  {adim:<4} {mevcut_pc:02X}   {ir:04X}  {komut_metni:<18} {etki_metni}")
