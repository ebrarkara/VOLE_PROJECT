import sys
from memory import Memory
from cpu import CPU


def hex2(sayi):
    return f"{sayi & 255:02X}"


def main():
    if len(sys.argv) < 2:
        print("Usage: python vole.py <program.txt> [--trace] [--start XY]")
        return

    dosya_yolu = sys.argv[1]
    izleme_acik = "--trace" in sys.argv
    baslangic_adresi = 0

    if "--start" in sys.argv:
        indeks = sys.argv.index("--start")
        if indeks + 1 >= len(sys.argv):
            print("Error: --start requires a two-digit hex address.")
            return
        adres_metni = sys.argv[indeks + 1]
        if len(adres_metni) != 2:
            print("Error: --start address must be exactly 2 hex digits.")
            return
        try:
            baslangic_adresi = int(adres_metni, 16)
        except ValueError:
            print("Error: Invalid --start hex address.")
            return

    bellek = Memory()
    if not bellek.dosya_oku(dosya_yolu):
        return

    islemci = CPU(bellek, baslangic_adresi)
    islemci.calistir()

    print("OUTPUT:")
    if len(islemci.cikti) == 0:
        print("  (none)")
    else:
        for satir in islemci.cikti:
            print(f"  {satir}")

    if izleme_acik:
        print("\nTRACE:")
        print("  STEP PC   IR    INSTRUCTION        EFFECT")
        for adim_satiri in islemci.izleme:
            print(adim_satiri)

    print("\nFINAL STATE:")
    print(f"  PC = {hex2(islemci.sayac)}   Status = {islemci.durma_sebebi}")

    for satir_bas in range(0, 16, 4):
        parcalar = []
        for i in range(satir_bas, satir_bas + 4):
            parcalar.append(f"R{i:X}={hex2(islemci.yazmaclar[i])}")
        print("  " + "  ".join(parcalar))

    degisenler = bellek.degisenleri_bul()
    if len(degisenler) == 0:
        print("  Changed memory: none")
    else:
        print("  Changed memory: " + " ".join(degisenler))


if __name__ == "__main__":
    main()
