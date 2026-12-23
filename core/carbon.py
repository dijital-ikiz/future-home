"""Elektrik tüketiminin karbon ayak izi (Issue #30)."""

# Dağıtım hattından bağlı tüketim noktası (evler) için 2023 katsayısı, CO2 eşdeğeri.
# Kaynak: T.C. Enerji ve Tabii Kaynaklar Bakanlığı; ayrıntı: docs/cihaz-kaynaklari.md
CO2_KG_PER_KWH = 0.469


def co2_kg(kwh: float) -> float:
    """Karbon ayak izi (kg CO2 eşdeğeri) = Tüketim (kWh) x katsayı. Azalmalar eksi değer verir."""
    return kwh * CO2_KG_PER_KWH
