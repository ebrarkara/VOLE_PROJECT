def parcala(sayi):
    isaret = (sayi >> 7) & 1
    us = ((sayi >> 4) & 7) - 4
    mantis = sayi & 15
    return isaret, us, mantis


def sifir_mi(sayi):
    return (sayi & 15) == 0


def topla(sayi1, sayi2):
    if sifir_mi(sayi1) and sifir_mi(sayi2):
        return 0
    if sifir_mi(sayi1):
        return sayi2 & 255
    if sifir_mi(sayi2):
        return sayi1 & 255

    isaret1, us1, mantis1 = parcala(sayi1)
    isaret2, us2, mantis2 = parcala(sayi2)

    m1 = mantis1 * 256
    m2 = mantis2 * 256

    while us1 < us2:
        m1 = m1 // 2
        us1 += 1
    while us2 < us1:
        m2 = m2 // 2
        us2 += 1

    ortak_us = us1

    if isaret1 == 1:
        m1 = -m1
    if isaret2 == 1:
        m2 = -m2

    toplam = m1 + m2

    if toplam == 0:
        return 0

    if toplam < 0:
        sonuc_isaret = 1
        toplam = -toplam
    else:
        sonuc_isaret = 0

    while toplam >= 16 * 256:
        toplam = toplam // 2
        ortak_us += 1

    while toplam < 8 * 256 and ortak_us > -4:
        toplam = toplam * 2
        ortak_us -= 1

    if toplam < 8 * 256:
        return 0

    # Sinir kontrolleri
    if ortak_us > 3:
        return "OVERFLOW"
    if ortak_us < -4:
        return 0

    sonuc_mantis = (toplam // 256) & 15
    if sonuc_mantis == 0:
        return 0

    sonuc_us = (ortak_us + 4) & 7
    return (sonuc_isaret << 7) | (sonuc_us << 4) | sonuc_mantis


def ondalik_yap(sayi):
    if sifir_mi(sayi):
        return "0.0"
    isaret, us, mantis = parcala(sayi)
    deger = (mantis / 16.0) * (2 ** us)
    if isaret == 1:
        deger = -deger
    return str(deger)
