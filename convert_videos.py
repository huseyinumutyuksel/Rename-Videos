import ffmpeg
import os
import sys
import shutil  # Dosya kopyalamak için bu kütüphaneyi ekliyoruz


def process_videos_to_mp4(ana_klasor):
    """
    Belirtilen klasördeki videoları işler:
    - .mov dosyalarını .mp4 formatına dönüştürür.
    - .mp4 dosyalarını doğrudan hedef klasöre kopyalar.
    - Hedefte zaten var olan dosyaları atlar.
    - Sonunda detaylı bir rapor sunar.
    """

    hedef_klasor = os.path.join(ana_klasor, "mp4_converted")
    os.makedirs(hedef_klasor, exist_ok=True)

    print(f"İşlem başlatıldı. Kaynak: {ana_klasor}")
    print(f"Hedef: {hedef_klasor}\n")

    # 1. Hedef klasörde zaten var olanları kontrol et
    try:
        mevcut_mp4_dosyalar_raw = os.listdir(hedef_klasor)
        mevcut_mp4_set = {os.path.splitext(f)[0] for f in mevcut_mp4_dosyalar_raw if f.lower().endswith('.mp4')}
        print(f"{len(mevcut_mp4_set)} adet dosya hedef klasörde zaten mevcut. Bunlar atlanacak.")
    except Exception as e:
        print(f"HATA: Hedef klasör okunurken hata: {e}")
        mevcut_mp4_set = set()

    # 2. Kaynak dosyaları kategorize et
    mov_dosyalari = []
    mp4_dosyalari_kaynakta = []
    diger_dosyalar = []

    try:
        kaynak_dosyalar = os.listdir(ana_klasor)
    except FileNotFoundError:
        print(f"HATA: Kaynak klasör bulunamadı: {ana_klasor}")
        return

    for dosya in kaynak_dosyalar:
        # Kendisi bir klasörse veya hedef klasörün kendisiyse atla
        if os.path.isdir(os.path.join(ana_klasor, dosya)):
            if dosya.lower() == "mp4_converted":
                continue  # Hedef klasörün kendisini listeye alma
            else:
                diger_dosyalar.append(f"{dosya} (Klasör)")
            continue

        if dosya.lower().endswith('.mov'):
            mov_dosyalari.append(dosya)
        elif dosya.lower().endswith('.mp4'):
            mp4_dosyalari_kaynakta.append(dosya)
        else:
            # .txt, .py, .avi, .mkv vb. diğer her şey
            diger_dosyalar.append(dosya)

    print(
        f"\nKaynakta bulundu: {len(mov_dosyalari)} .mov, {len(mp4_dosyalari_kaynakta)} .mp4, {len(diger_dosyalar)} diğer dosya/klasör.\n")

    # Raporlama için listeler
    basarili_donusturme = []
    basarili_kopyalama = []
    basarisiz_dosyalar = []
    zaten_mevcut_dosyalar = []

    # 3. .mov dosyalarını DÖNÜŞTÜR
    print("--- .mov dosyaları dönüştürülüyor ---")
    for dosya_adi in mov_dosyalari:
        dosya_adi_temiz = os.path.splitext(dosya_adi)[0]

        if dosya_adi_temiz in mevcut_mp4_set:
            print(f"-> ATLANDI (Mevcut): {dosya_adi}")
            zaten_mevcut_dosyalar.append(dosya_adi)
            continue

        input_path = os.path.join(ana_klasor, dosya_adi)
        output_path = os.path.join(hedef_klasor, f"{dosya_adi_temiz}.mp4")

        print(f"İşleniyor (Dönüştürme): {dosya_adi}")
        try:
            # Strateji 1: Hızlı Kopyalama (Remux)
            ffmpeg.input(input_path).output(output_path, vcodec='copy', acodec='copy').run(capture_stdout=True,
                                                                                           capture_stderr=True,
                                                                                           overwrite_output=True)
            print(f"  BAŞARILI (Hızlı Kopyalama): {dosya_adi}")
            basarili_donusturme.append(dosya_adi)
        except ffmpeg.Error as e_remux:
            try:
                # Strateji 2: Yeniden Kodlama
                print(f"  UYARI: Hızlı kopyalama başarısız. Yeniden kodlama deneniyor...")
                ffmpeg.input(input_path).output(output_path, vcodec='libx264', crf=18, preset='medium',
                                                acodec='aac').run(capture_stdout=True, capture_stderr=True,
                                                                  overwrite_output=True)
                print(f"  BAŞARILI (Yeniden Kodlama): {dosya_adi}")
                basarili_donusturme.append(dosya_adi)
            except ffmpeg.Error as e_transcode:
                print(f"  HATA (Dönüştürme): {dosya_adi} dönüştürülemedi.")
                basarisiz_dosyalar.append(f"{dosya_adi} (Dönüştürme Hatası)")

    # 4. .mp4 dosyalarını KOPYALA
    print("\n--- .mp4 dosyaları kopyalanıyor ---")
    for dosya_adi in mp4_dosyalari_kaynakta:
        dosya_adi_temiz = os.path.splitext(dosya_adi)[0]

        if dosya_adi_temiz in mevcut_mp4_set:
            print(f"-> ATLANDI (Mevcut): {dosya_adi}")
            zaten_mevcut_dosyalar.append(dosya_adi)
            continue

        kaynak_yol = os.path.join(ana_klasor, dosya_adi)
        hedef_yol = os.path.join(hedef_klasor, dosya_adi)

        print(f"İşleniyor (Kopyalama): {dosya_adi}")
        try:
            shutil.copy2(kaynak_yol, hedef_yol)  # copy2 metadata'yı da korur
            print(f"  BAŞARILI (Kopyalandı): {dosya_adi}")
            basarili_kopyalama.append(dosya_adi)
        except Exception as e:
            print(f"  HATA (Kopyalama): {dosya_adi} kopyalanamadı. Hata: {e}")
            basarisiz_dosyalar.append(f"{dosya_adi} (Kopyalama Hatası)")

    # 5. İŞLEM SONU RAPORU
    print("\n" + "=" * 50)
    print("İŞLEM TAMAMLANDI - ÖZET")
    print("=" * 50)

    print(f"Kaynakta bulunan .mov dosyaları:   {len(mov_dosyalari)}")
    print(f"Kaynakta bulunan .mp4 dosyaları:  {len(mp4_dosyalari_kaynakta)}")

    print("---")

    print(f"Başarılı dönüştürme (.mov -> .mp4): {len(basarili_donusturme)}")
    print(f"Başarılı kopyalama (.mp4 -> .mp4):   {len(basarili_kopyalama)}")
    print(f"Atlanan (hedefte zaten mevcut):    {len(zaten_mevcut_dosyalar)}")
    print(f"Başarısız (hata):                {len(basarisiz_dosyalar)}")

    print("---")

    toplam_hedef = len(basarili_donusturme) + len(basarili_kopyalama) + len(zaten_mevcut_dosyalar)
    print(f"Hedef klasördeki toplam .mp4 sayısı: {toplam_hedef}")

    if basarisiz_dosyalar:
        print("\n--- BAŞARISIZ OLANLAR (EKSİK DOSYALAR) ---")
        for dosya in basarisiz_dosyalar:
            print(f" - {dosya}")

    if diger_dosyalar:
        print("\n--- İŞLEM YAPILMAYAN DİĞER DOSYALAR/KLASÖRLER ---")
        for dosya in diger_dosyalar:
            print(f" - {dosya}")

    print("=" * 50)


# --- KODU ÇALIŞTIR ---

kaynak_klasor = r"C:\Users\HP\Desktop\Work\Cow Lameness Detection"

# FFmpeg kurulumunu kontrol et (basit bir kontrol)
try:
    ffmpeg.probe(sys.executable)
except FileNotFoundError:
    print("=" * 50)
    print("HATA: FFmpeg programı bulunamadı.")
    print("Lütfen FFmpeg'i indirip Windows 'Path' ortam değişkenine eklediğinizden emin olun.")
    print("=" * 50)
except Exception:
    pass

if 'ffmpeg' in sys.modules:
    process_videos_to_mp4(kaynak_klasor)