import os

def toplu_video_adlandir(klasor_yolu, on_ek="VID_"):
    """
    Belirtilen klasördeki video dosyalarını sıralı olarak yeniden adlandırır.
    Örnek: VID_001.mp4, VID_002.mp4, ...
    """
    
    # Hangi dosya türlerinin video olarak kabul edileceği
    # İhtiyacınıza göre bu listeyi güncelleyebilirsiniz (örn: '.mov', '.wmv')
    video_uzantilari = ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv']
    
    print(f"İşlem başlatıldı: {klasor_yolu}")
    
    # Dosyaları listele ve sadece video olanları filtrele
    try:
        dosyalar = os.listdir(klasor_yolu)
    except FileNotFoundError:
        print(f"HATA: Klasör bulunamadı: {klasor_yolu}")
        return
    except Exception as e:
        print(f"HATA: Klasör okunurken bir hata oluştu: {e}")
        return

    video_dosyalari = []
    for dosya in dosyalar:
        # Dosya adını ve uzantısını ayır
        dosya_adi, uzanti = os.path.splitext(dosya)
        
        # Uzantı, video uzantıları listesindeyse (küçük/büyük harf duyarsız)
        if uzanti.lower() in video_uzantilari:
            video_dosyalari.append(dosya)
            
    # Videoları isimlerine göre sırala (işlem sırasının tutarlı olması için)
    video_dosyalari.sort()
    
    # Yeniden adlandırma sayacı
    sayac = 1
    
    if not video_dosyalari:
        print("Klasörde yeniden adlandırılacak video dosyası bulunamadı.")
        return

    # Filtrelenen video dosyalarını yeniden adlandır
    for eski_dosya_adi in video_dosyalari:
        
        # Dosyanın mevcut uzantısını al
        uzanti = os.path.splitext(eski_dosya_adi)[1]
        
        # Yeni dosya adını oluştur (örn: VID_001.mp4)
        # :03d formatı, sayıyı 3 basamağa tamamlar (001, 002, ..., 010, ..., 100)
        yeni_dosya_adi = f"{on_ek}{sayac:03d}{uzanti}"
        
        # Eski ve yeni dosya yollarını tam olarak belirle
        eski_yol = os.path.join(klasor_yolu, eski_dosya_adi)
        yeni_yol = os.path.join(klasor_yolu, yeni_dosya_adi)
        
        # Yeniden adlandırma işlemi
        try:
            os.rename(eski_yol, yeni_yol)
            print(f"BAŞARILI: '{eski_dosya_adi}' -> '{yeni_dosya_adi}' olarak değiştirildi.")
            sayac += 1
        except FileExistsError:
            print(f"HATA: '{yeni_dosya_adi}' adında bir dosya zaten var. '{eski_dosya_adi}' atlandı.")
        except Exception as e:
            print(f"HATA: '{eski_dosya_adi}' yeniden adlandırılırken bir hata oluştu: {e}")

    print(f"\nİşlem tamamlandı. Toplam {sayac - 1} adet video yeniden adlandırıldı.")

# --- KODU ÇALIŞTIR ---

# Windows'ta dosya yollarını yazarken başına 'r' koymak
# '\' karakterlerinin doğru yorumlanmasını sağlar.
ana_klasor = r"C:\Users\HP\Desktop\Work\Cow Lameness Detection"

# Yedek aldıysanız fonksiyonu çalıştırabilirsiniz
toplu_video_adlandir(ana_klasor)