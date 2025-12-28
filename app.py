import streamlit as st
import random

# --- Oyun Verileri (Basitlik İçin Sabit) ---
OYUNCU_ADLARI = ["Ali", "Can", "Eren", "Deniz", "Mert", "Barış", "Arda", "Kemal", "Serkan", "Hasan", "Emre", "Ozan"]
TAKIM_ADLARI = ["Şimşekler", "Kartallar", "Aslanlar", "Kurtlar", "Fırtına", "Devler"]

def oyuncu_yarat(ad=None):
    if ad is None:
        ad = random.choice(OYUNCU_ADLARI) + " " + random.choice("ABCÇDEFG")
    return {
        "ad": ad,
        "saldiri": random.randint(50, 90),
        "savunma": random.randint(50, 90),
        "deger": random.randint(1000, 10000) # Oyuncu değeri
    }

def takim_yarat(ad):
    oyuncular = [oyuncu_yarat() for _ in range(11)] # 11 başlangıç oyuncusu
    return {
        "ad": ad,
        "oyuncular": oyuncular,
        "puan": 0,
        "gol_atti": 0,
        "gol_yedi": 0,
        "galibiyet": 0,
        "beraberlik": 0,
        "maglubiyet": 0,
        "bütçe": 100000 # Başlangıç bütçesi
    }

# --- Oyun Durumu Başlatma ---
if 'game_state' not in st.session_state:
    st.session_state.game_state = {
        'hafta': 0,
        'lig_siralamasi': [],
        'oyuncu_takimi': None,
        'lig_takimlari': [],
        'mesajlar': []
    }

def oyunu_baslat():
    s = st.session_state.game_state
    s['mesajlar'] = []
    s['oyuncu_takimi'] = takim_yarat("Benim Takımım")
    s['lig_takimlari'] = [takim_yarat(t_ad) for t_ad in random.sample(TAKIM_ADLARI, 3)] # 3 rakip takım
    s['lig_takimlari'].append(s['oyuncu_takimi'])
    s['hafta'] = 0
    s['mesajlar'].append("Yeni bir menajerlik kariyerine başladın!")
    st.success("Oyun yeniden başlatıldı!")


# --- Maç Simülasyonu ---
def mac_yap(ev_sahibi, deplasman):
    ev_saldiri_gucu = sum(o["saldiri"] for o in ev_sahibi["oyuncular"]) / 11
    ev_savunma_gucu = sum(o["savunma"] for o in ev_sahibi["oyuncular"]) / 11
    
    dep_saldiri_gucu = sum(o["saldiri"] for o in deplasman["oyuncular"]) / 11
    dep_savunma_gucu = sum(o["savunma"] for o in deplasman["oyuncular"]) / 11

    # Gol hesabı biraz rastgelelik ve takım gücüne bağlı
    ev_gol = max(0, int(random.gauss(ev_saldiri_gucu / dep_savunma_gucu * 2, 1)))
    dep_gol = max(0, int(random.gauss(dep_saldiri_gucu / ev_savunma_gucu * 2, 1)))
    
    sonuc_mesaji = f"{ev_sahibi['ad']} {ev_gol} - {dep_gol} {deplasman['ad']}"
    
    # Puanları ve istatistikleri güncelle
    if ev_gol > dep_gol:
        ev_sahibi["puan"] += 3; ev_sahibi["galibiyet"] += 1
        deplasman["maglubiyet"] += 1
    elif dep_gol > ev_gol:
        deplasman["puan"] += 3; deplasman["galibiyet"] += 1
        ev_sahibi["maglubiyet"] += 1
    else:
        ev_sahibi["puan"] += 1; deplasman["puan"] += 1
        ev_sahibi["beraberlik"] += 1; deplasman["beraberlik"] += 1

    ev_sahibi["gol_atti"] += ev_gol; ev_sahibi["gol_yedi"] += dep_gol
    deplasman["gol_atti"] += dep_gol; deplasman["gol_yedi"] += ev_gol
    
    return sonuc_mesaji

def hafta_atla():
    s = st.session_state.game_state
    if s['oyuncu_takimi'] is None:
        st.warning("Lütfen oyunu başlatın!")
        return
        
    s['hafta'] += 1
    s['mesajlar'].append(f"\n--- HAFTA {s['hafta']} ---")

    # Tüm takımların maç yapmasını sağla
    random.shuffle(s['lig_takimlari'])
    maclar = []
    
    # Basit bir eşleştirme (her takım bir kez oynar)
    for i in range(0, len(s['lig_takimlari']), 2):
        if i+1 < len(s['lig_takimlari']):
            takim1 = s['lig_takimlari'][i]
            takim2 = s['lig_takimlari'][i+1]
            maclar.append((takim1, takim2))
            s['mesajlar'].append(mac_yap(takim1, takim2))
            
    # Lig sıralamasını güncelle
    s['lig_siralamasi'] = sorted(s['lig_takimlari'], key=lambda x: x['puan'], reverse=True)
    
    if s['hafta'] == 10: # Örneğin 10 haftalık bir lig
        s['mesajlar'].append("\n--- SEZON SONU ---")
        st.info("Sezon sona erdi! Kazananı görmek için lig tablosuna bakın.")


# --- Transfer Ekranı ---
def transfer_ekrani():
    s = st.session_state.game_state
    st.subheader("Transfer Pazarı")
    
    st.write(f"Bütçeniz: {s['oyuncu_takimi']['bütçe']}₺")

    # Satılık oyuncular
    st.markdown("##### Satın Alınabilecek Oyuncular")
    if 'transfer_list' not in st.session_state:
        st.session_state.transfer_list = [oyuncu_yarat() for _ in range(5)] # 5 rastgele oyuncu
    
    for i, oyuncu in enumerate(st.session_state.transfer_list):
        col1, col2, col3, col4, col5 = st.columns([2,1,1,1,1])
        col1.write(oyuncu['ad'])
        col2.write(f"S: {oyuncu['saldiri']}")
        col3.write(f"D: {oyuncu['savunma']}")
        col4.write(f"Değer: {oyuncu['deger']}₺")
        if col5.button(f"Al ({oyuncu['deger']}₺)", key=f"buy_{i}"):
            if s['oyuncu_takimi']['bütçe'] >= oyuncu['deger']:
                s['oyuncu_takimi']['bütçe'] -= oyuncu['deger']
                s['oyuncu_takimi']['oyuncular'].append(oyuncu)
                st.session_state.transfer_list.pop(i) # Oyuncuyu listeden kaldır
                s['mesajlar'].append(f"{oyuncu['ad']} takıma katıldı!")
                st.experimental_rerun()
            else:
                st.warning("Yeterli bütçeniz yok!")

    st.markdown("##### Satılabilecek Kendi Oyuncularınız")
    for i, oyuncu in enumerate(s['oyuncu_takimi']['oyuncular']):
        col1, col2, col3, col4, col5 = st.columns([2,1,1,1,1])
        col1.write(oyuncu['ad'])
        col2.write(f"S: {oyuncu['saldiri']}")
        col3.write(f"D: {oyuncu['savunma']}")
        col4.write(f"Değer: {oyuncu['deger']}₺")
        if col5.button(f"Sat ({oyuncu['deger']}₺)", key=f"sell_{i}"):
            if len(s['oyuncu_takimi']['oyuncular']) > 11: # En az 11 oyuncu kalsın
                s['oyuncu_takimi']['bütçe'] += oyuncu['deger']
                s['oyuncu_takimi']['oyuncular'].pop(i)
                s['mesajlar'].append(f"{oyuncu['ad']} satıldı!")
                st.experimental_rerun()
            else:
                st.warning("Kadronuzda en az 11 oyuncu olmalı.")


# --- Streamlit Arayüzü ---
st.title("⚽ Python Futbol Menajeri")
st.image("https://images.unsplash.com/photo-1549476464-e4c192661585?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=MnwzODU4NDJ8MHwxfHNlYXJjaHw3fHxmdXRib2xsJTIwc3RhZGl1bXxlbnwxfHx8fHwxNjczOTY3Mzc1&ixlib=rb-4.0.3&q=80&w=1080", use_column_width=True) # Örnek bir saha görseli

if st.session_state.game_state['oyuncu_takimi'] is None:
    st.button("Oyunu Başlat", on_click=oyunu_baslat)
else:
    s = st.session_state.game_state
    
    st.sidebar.title("Menü")
    if st.sidebar.button("Yeni Hafta Oyna"):
        hafta_atla()
        
    st.sidebar.button("Transfer Pazarı", key="transfer_btn")

    if 'transfer_btn' in st.session_state and st.session_state.transfer_btn:
        transfer_ekrani()
    else:
        st.subheader(f"Hafta: {s['hafta']}")
        st.write(f"Takımınız: **{s['oyuncu_takimi']['ad']}** | Bütçe: **{s['oyuncu_takimi']['bütçe']}₺**")

        st.subheader("Lig Tablosu")
        if s['lig_siralamasi']:
            st.table([{
                "Takım": t['ad'],
                "Puan": t['puan'],
                "G": t['galibiyet'],
                "B": t['beraberlik'],
                "M": t['maglubiyet'],
                "AG": t['gol_atti'],
                "YG": t['gol_yedi']
            } for t in s['lig_siralamasi']])

        st.subheader("Mesajlar")
        for mesaj in reversed(s['mesajlar']):
            st.write(mesaj)