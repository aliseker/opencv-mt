import sys
import subprocess
import time
import os
import random
import threading
import tkinter as tk
from tkinter import scrolledtext

# --- OTO YÜKLEME ---
gerekli = ['pyautogui', 'pydirectinput', 'opencv-python', 'pillow']
for paket in gerekli:
    try:
        __import__(paket)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", paket])

import pyautogui
import pydirectinput 
import cv2

# --- ÇALIŞMA DİZİNİ ---
try:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
except: pass

# --- AYARLAR ---
IMG_ITEM = 'ref_kedi.png' 
AYAR_DOSYASI = "ayar_v17.txt"
# Buradaki resimlerin sadece "I", "II", "III", "IV" yazılarını içermesi çok önemli!
ENVANTER_SAYFALARI = ['ref_env1.png', 'ref_env2.png', 'ref_env3.png', 'ref_env4.png']

KULLANILACAK_TUS = 'enter' 

pyautogui.FAILSAFE = False 
bot_calisiyor = False
suanki_sayfa_index = 0 
simyaci_pos = None
pydirectinput.PAUSE = 0.05

def log_yaz(mesaj):
    zaman = time.strftime("%H:%M:%S")
    try:
        log_ekrani.insert(tk.END, f"[{zaman}] {mesaj}\n")
        log_ekrani.see(tk.END)
    except: pass 

def ayar_oku():
    global simyaci_pos
    if os.path.exists(AYAR_DOSYASI):
        try:
            with open(AYAR_DOSYASI, "r") as f:
                veri = f.read().split(",")
                simyaci_pos = (int(veri[0]), int(veri[1]))
                return True
        except: return False
    return False

def ayar_kaydet():
    with open(AYAR_DOSYASI, "w") as f:
        f.write(f"{simyaci_pos[0]},{simyaci_pos[1]}")

def ayar_sifirla():
    if os.path.exists(AYAR_DOSYASI):
        os.remove(AYAR_DOSYASI)
    log_yaz("Ayarlar sıfırlandı!")

def gercekci_surukle(baslangic, bitis):
    pydirectinput.moveTo(baslangic[0], baslangic[1])
    time.sleep(0.2)
    pydirectinput.mouseDown() 
    time.sleep(0.3) 
    pydirectinput.moveTo(bitis[0], bitis[1])
    time.sleep(0.5) 
    pydirectinput.mouseUp()
    time.sleep(0.1)
    pydirectinput.mouseUp() 

def sert_tus_bas(tus):
    log_yaz(f"Tuş: {tus.upper()}")
    try:
        pydirectinput.keyDown(tus)
        time.sleep(0.15) 
        pydirectinput.keyUp(tus)
    except: pass

def resim_bul_guvenli(resim_adi):
    try:
        return pyautogui.locateCenterOnScreen(resim_adi, confidence=0.8, grayscale=True)
    except: return None

def inatci_sayfa_bul(resim_adi):
    """
    Sayfa butonunu bulmak için hassasiyeti kademeli düşürür.
    """
    # 1. Deneme: Yüksek Hassasiyet
    try:
        return pyautogui.locateCenterOnScreen(resim_adi, confidence=0.85, grayscale=True)
    except: pass

    # 2. Deneme: Orta Hassasiyet (Genelde bu bulur)
    try:
        return pyautogui.locateCenterOnScreen(resim_adi, confidence=0.75, grayscale=True)
    except: pass

    # 3. Deneme: Düşük Hassasiyet (Buna benziyorsa tıkla)
    try:
        return pyautogui.locateCenterOnScreen(resim_adi, confidence=0.60, grayscale=True)
    except: return None

def envanter_degistir():
    global suanki_sayfa_index
    hedef_index = (suanki_sayfa_index + 1) % 4
    hedef_resim = ENVANTER_SAYFALARI[hedef_index]
    
    log_yaz(f"Sayfa {hedef_index + 1} aranıyor...")
    
    # İnatçı arama fonksiyonunu kullanıyoruz
    buton = inatci_sayfa_bul(hedef_resim)
    
    if buton:
        pydirectinput.moveTo(buton.x, buton.y)
        time.sleep(0.2)
        
        # ÇİFT TIKLAMA TAKTİĞİ (Garanti olsun)
        pydirectinput.click()
        time.sleep(0.1)
        pydirectinput.click()
        
        suanki_sayfa_index = hedef_index
        
        # Fareyi iyice uzağa çek
        pydirectinput.moveRel(-150, 0) 
        
        log_yaz("Sayfa değişti, yükleniyor...")
        time.sleep(2.5) # Bekleme süresini artırdım
        return True
    else:
        # Bulamazsa bile indexi artır, belki bir sonraki turda diğer sayfayı bulur
        log_yaz(f"Sayfa butonu ({hedef_index + 1}) bulunamadı! Atlanıyor.")
        suanki_sayfa_index = hedef_index 
        return False

def bot_dongusu():
    global bot_calisiyor, simyaci_pos
    
    if not ayar_oku():
        log_yaz("--- KURULUM ---")
        log_yaz("Simyacı'nın GÖVDESİNE mouse tut (5sn)")
        for i in range(5, 0, -1):
            if not bot_calisiyor: return
            log_yaz(f"{i}...")
            time.sleep(1)
        simyaci_pos = pyautogui.position()
        ayar_kaydet()
        log_yaz(f"Kaydedildi: {simyaci_pos}")
    
    log_yaz("Başlıyoruz! (v17.2 Sayfa Fix)")
    time.sleep(1)
    
    while bot_calisiyor:
        try:
            item_bulundu = False
            
            # 3 KERE KONTROL ET
            for deneme in range(3):
                if not bot_calisiyor: break
                
                pos_item = resim_bul_guvenli(IMG_ITEM)
                if pos_item:
                    item_bulundu = True
                    break 
                else:
                    time.sleep(0.3)
            
            if item_bulundu:
                # SÜRÜKLE
                gercekci_surukle((pos_item.x, pos_item.y), simyaci_pos)
                
                # TUŞLAMA
                time.sleep(random.uniform(0.6, 0.9))
                sert_tus_bas(KULLANILACAK_TUS) 
                time.sleep(random.uniform(1.5, 1.8)) 
                sert_tus_bas(KULLANILACAK_TUS)
                time.sleep(0.4)

            else:
                log_yaz("Bu sayfada item bitti, diğerine geçiliyor.")
                envanter_degistir()
                time.sleep(0.5)

        except Exception as e:
            log_yaz(f"Hata: {e}")
            time.sleep(1)

    log_yaz("--- DURDURULDU ---")

# --- ARAYÜZ ---
pencere = tk.Tk()
pencere.title("Babazingo v17.2 (Sayfa Fix)")
pencere.geometry("350x450")
pencere.attributes('-topmost', True)

lbl_durum = tk.Label(pencere, text="HAZIR", fg="blue", font=("Arial", 12, "bold"))
lbl_durum.pack(pady=10)

def baslat():
    global bot_calisiyor
    if not bot_calisiyor:
        bot_calisiyor = True
        lbl_durum.config(text="ÇALIŞIYOR...", fg="green")
        threading.Thread(target=bot_dongusu, daemon=True).start()

def durdur():
    global bot_calisiyor
    bot_calisiyor = False
    lbl_durum.config(text="DURDURULDU", fg="red")

btn_frame = tk.Frame(pencere)
btn_frame.pack(pady=5)
tk.Button(btn_frame, text="BAŞLAT", bg="green", fg="white", width=12, command=baslat).pack(side=tk.LEFT, padx=5)
tk.Button(btn_frame, text="DURDUR", bg="red", fg="white", width=12, command=durdur).pack(side=tk.LEFT, padx=5)
tk.Button(pencere, text="Konumu Sıfırla", command=ayar_sifirla, bg="orange").pack(pady=5)

log_ekrani = scrolledtext.ScrolledText(pencere, width=40, height=15, font=("Consolas", 9))
log_ekrani.pack(pady=5, padx=10)

pencere.mainloop()