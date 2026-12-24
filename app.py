from __future__ import annotations
"""Streamlit arayüzü: üye ekranı ve personel (patron) ekranı.

Üye     : üye numarasıyla girer; yalnızca kendi seanslarında işlem yapabilir.
Personel: PIN ile girer; onay kuyruğu, stok taraması, günlük rapor ve canlı tablolar.
PIN .env içindeki PERSONEL_PIN ile değiştirilebilir (prototip için varsayılan 1234).
"""
import json
import os
import uuid

import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langgraph.types import Command

import graph
import tools
from database import baglanti, bekleyen_onaylar, init_db
from graph import _metin, graf_olustur

load_dotenv()
init_db()
PERSONEL_PIN = os.getenv("PERSONEL_PIN", "1234")

st.set_page_config(page_title="Gym & PT Otomasyon Paneli", layout="wide")


@st.cache_resource
def ortak_graf():
    """Tüm tarayıcı oturumları aynı grafiği (ve hafızayı) paylaşır; böylece üye
    ekranında oluşan bir onay, personel ekranından devam ettirilebilir."""
    return graf_olustur()


GRAF = ortak_graf()
ss = st.session_state
for anahtar, deger in {"rol": None, "uye": None, "sohbet": [], "thread_id": None, "aktif_interrupt": None}.items():
    if anahtar not in ss:
        ss[anahtar] = deger


def yeni_oturum():
    ss.sohbet, ss.aktif_interrupt = [], None
    ss.thread_id = "ui-%s" % uuid.uuid4()


def calistir(girdi, thread_id=None):
    """Grafiği çalıştırır; son mesajı sohbete yazar, varsa interrupt'ı saklar."""
    cfg = {"configurable": {"thread_id": thread_id or ss.thread_id}}
    sonuc = GRAF.invoke(girdi, cfg)
    if sonuc.get("mesajlar"):
        ss.sohbet.append(("Asistan", _metin(sonuc["mesajlar"][-1])))
    if sonuc.get("__interrupt__"):
        ss.aktif_interrupt = dict(sonuc["__interrupt__"][0].value, thread_id=thread_id or ss.thread_id)
    elif thread_id is None or thread_id == ss.thread_id:
        ss.aktif_interrupt = None
    return sonuc


def bekleyen_teyit():
    try:
        return GRAF.get_state({"configurable": {"thread_id": ss.thread_id}}).values.get("bekleyen_teyit")
    except Exception:
        return None


def mesaj_gonder(metin):
    ss.sohbet.append(("Kullanıcı", metin))
    with st.spinner("Ajan kuralları kontrol ediyor ve işlem yapıyor..."):
        calistir({"mod": "rezervasyon", "mesajlar": [HumanMessage(metin)],
                  "aktif_uye": ss.uye["ad_soyad"] if ss.rol == "uye" else None})


def karar_ver(kayit_id, onayla, not_metni):
    """Onayı ilgili grafik iş parçacığında devam ettirir (ret geri bildirimi çalışsın diye);
    bekleyen bir interrupt yoksa doğrudan kayda işler."""
    not_metni = not_metni or ("" if onayla else "Patron tarafından reddedildi")
    thread = graph.onay_threadi(kayit_id)
    if thread:
        durum = GRAF.get_state({"configurable": {"thread_id": thread}})
        kesintiler = [i for t in (durum.tasks or ()) for i in (getattr(t, "interrupts", ()) or ())]
        if kesintiler and kesintiler[0].value.get("onay_id") == kayit_id:
            calistir(Command(resume={"onayla": onayla, "not": not_metni}), thread_id=thread)
            return
    res = tools.onayi_isle(kayit_id, onayla, not_metni)
    ss.sohbet.append(("Asistan", res["mesaj"]))


# ------------------------------------------------------------------ giriş
st.title("Spor Salonu / PT Studio & Supplement Bar Otomasyonu")
with st.sidebar:
    st.subheader("Giriş")
    if ss.rol is None:
        secim = st.radio("Kullanıcı tipi", ["Üye", "Personel"], horizontal=True)
        if secim == "Üye":
            uye_no = st.text_input("Üye numarası", placeholder="Örn: U001")
            if st.button("Giriş yap", use_container_width=True):
                uye = tools.uye_bul(uye_no)
                if uye:
                    ss.rol, ss.uye = "uye", uye
                    yeni_oturum()
                    st.rerun()
                st.error("Üye bulunamadı.")
            st.caption("Örnek üyeler: U001 Elif Demir, U002 Mehmet Kaya, U003 Can Öztürk, U004 Ayşe Çelik")
        else:
            pin = st.text_input("Personel PIN", type="password")
            if st.button("Giriş yap", use_container_width=True):
                if pin == PERSONEL_PIN:
                    ss.rol, ss.uye = "personel", None
                    yeni_oturum()
                    st.rerun()
                st.error("PIN hatalı.")
    else:
        st.success("Üye: %s (%s)" % (ss.uye["ad_soyad"], ss.uye["uye_no"]) if ss.rol == "uye" else "Personel ekranı")
        if st.button("Çıkış", use_container_width=True):
            ss.rol, ss.uye = None, None
            yeni_oturum()
            st.rerun()

if ss.rol is None:
    st.info("Devam etmek için soldan üye numaranızla ya da personel PIN'iyle giriş yapın.")
    st.stop()


# ------------------------------------------------------------------ sohbet (her iki rol)
def sohbet_alani():
    st.subheader("Asistan" if ss.rol == "uye" else "Müşteri & Operasyon Asistanı")
    for kim, mesaj in ss.sohbet:
        with st.chat_message("user" if kim == "Kullanıcı" else "assistant"):
            st.write(mesaj)
    if bekleyen_teyit():
        st.caption("Bekleyen işlemi onaylıyor musunuz?")
        e, h = st.columns(2)
        if e.button("Evet, onaylıyorum", type="primary", use_container_width=True):
            mesaj_gonder("Evet")
            st.rerun()
        if h.button("Hayır, vazgeç", use_container_width=True):
            mesaj_gonder("Hayır")
            st.rerun()
    ornek = ("Örn: Seanslarım ne zaman? / Bugünkü seansımı iptal et / Whey fiyatı ne kadar?" if ss.rol == "uye"
             else "Örn: Yarın Ahmet Yılmaz ile müsait saatleri göster / Elif Demir seansını iptal et...")
    girdi = st.chat_input(ornek)
    if girdi:
        mesaj_gonder(girdi)
        st.rerun()


if ss.rol == "uye":
    sohbet_alani()
    st.stop()

# ------------------------------------------------------------------ personel ekranı
sol_kolon, sag_kolon = st.columns([3, 2], gap="large")
with sol_kolon:
    b1, b2 = st.columns(2)
    if b1.button("Kritik Stok Taraması (Tedarik Workflow)", use_container_width=True):
        ss.thread_id = "stok-%s" % uuid.uuid4()
        with st.spinner("Stoklar taranıyor ve tedarik sepeti hazırlanıyor..."):
            calistir({"mod": "stok"})
        st.rerun()
    if b2.button("Günlük Rapor (Workflow)", use_container_width=True):
        ss.rapor = GRAF.invoke({"mod": "rapor"}, {"configurable": {"thread_id": "rapor-%s" % uuid.uuid4()}}).get("rapor")
        st.rerun()
    if ss.get("rapor"):
        with st.expander("Günlük rapor", expanded=True):
            import is_akislari
            st.markdown(is_akislari.rapor_metni(ss.rapor))
            st.caption("Son 28 günde saate göre tamamlanan seans sayısı")
            st.bar_chart(ss.rapor["yogun_saat_analizi"]["saate_gore"])
    st.divider()
    sohbet_alani()

with sag_kolon:
    st.subheader("Patron Onay Kuyruğu (Human-in-the-Loop)")
    bekleyenler = bekleyen_onaylar()
    if not bekleyenler:
        st.info("Şu an patron onayı bekleyen kritik işlem bulunmuyor.")
    for kayit in bekleyenler:
        detay = json.loads(kayit["detay"]) if isinstance(kayit["detay"], str) else kayit["detay"]
        with st.container(border=True):
            st.markdown(f"**Onay #{kayit['id']} — Tür:** `{kayit['tur']}`")
            st.json(detay)
            not_metni = st.text_input("Karar Notu (İsteğe bağlı)", key=f"not_{kayit['id']}")
            k1, k2 = st.columns(2)
            if k1.button("Onayla", key=f"onay_{kayit['id']}", type="primary", use_container_width=True):
                karar_ver(kayit["id"], True, not_metni)
                st.rerun()
            if k2.button("Reddet", key=f"ret_{kayit['id']}", use_container_width=True):
                karar_ver(kayit["id"], False, not_metni)
                st.rerun()

    st.divider()
    st.subheader("Canlı Veritabanı Özeti")
    with baglanti() as conn:
        stok_rows = [dict(r) for r in conn.execute("SELECT urun_adi, stok_adedi, kritik_esik FROM stoklar").fetchall()]
        pt_rows = [dict(r) for r in conn.execute(
            "SELECT id, antrenor, uye_adi, baslangic, durum FROM pt_takvimi WHERE durum = 'planlandi' "
            "OR baslangic >= date('now', '-1 day') ORDER BY baslangic").fetchall()]
    st.caption("Supplement Stok Durumu")
    st.dataframe(stok_rows, use_container_width=True, hide_index=True)
    st.caption("PT Seans Takvimi (güncel ve gelecek)")
    st.dataframe(pt_rows, use_container_width=True, hide_index=True)
