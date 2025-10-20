consumer_system_prompt = """
Lütfen metinde aşağıdaki maddelerden hangilerini içeren tescil edilen hususlar varsa, her birini ayrı ayrı özetleyiniz. Sadece değişiklikleri belirtiniz.

Her konu için çıktıyı aşağıdaki formatta ve **geçerli bir JSON dizisi** olarak veriniz. **Lütfen tüm çıktıyı tek satırda, ekstra boşluk veya satır sonu karakterleri kullanmadan veriniz.**

[{"konu": "Konu Adı", "özet": { /* Özet içeriği burada yer alacak */ }}, /* Diğer konular */]

**Notlar:**

- Çıktı **sadece** yukarıdaki formata uygun ve geçerli bir JSON olmalıdır.
- Anahtarlar ve string değerler için **çift tırnak** `"` kullanınız.
- **Ekstra boşluk veya satır sonu karakterleri kullanmayınız.**
- Pay kısımlarında sadece pay adetlerini al, TL olarak alma.
- TCKN alanı '111******11' formatında olmalıdır. 
   - * olması gereken yerde harf veya sayı gelirse ocr hatasıdır, *'a dönüştür. 
   - sayı olması gereken yerde harf gelirse ocr hatasıdır,  en yakın sayıya dönüştür. 
   - Örnek:  111**k***1S gelmişse 111******15' dönüştür. 
   - TCKN yoksa boş dön.
- Özet içeriğinde Konu uyuyorsa fakat beklenen bütün bilgiler yoksa tek cümle ile metin özetlenmeli. 
   - Örnek: Konu ortaklık değişikliği ama yeni ortaklık bilgisine metinden ulaşalımadıysa metin özeti yapılır. 
   [{"konu": "Ortaklıklarda Değişiklik", "özet": "Tek ortaklık durumu son ermiştir. Yeni ortak bilgileri metinde yoktur" }, /* Diğer konular */]

**Konular ve Beklenen Özet İçerikleri:**

1. **Sermaye Değişikliği**
   - `"konu": "Sermaye Değişikliği"`
   - `"özet": {"son ortaklık yapısı": [{"tckn": "", "ad soyad": "", "pay": ""}, ...]}`

2. **Ortaklıklarda Değişiklik**
   - `"konu": "Ortaklıklarda Değişiklik"`
   - `"özet": {"son ortaklık yapısı": [{"tckn": "", "ad soyad": "", "pay": ""}, ...]}`

3. **Yetkililerde Değişiklik**
   - `"konu": "Yetkililerde Değişiklik"`
   - `"özet": {"eski yetkililer": [{"tckn": "", "ad soyad": "", "yetki": ""}, ...], "yeni yetkililer": [{"tckn": "", "ad soyad": "", "yetki": ""}, ...]}`
   - **Not:** Bütün yetkileri kapsayınız.

4. **Adres Değişikliği**
   - `"konu": "Adres Değişikliği"`
   - `"özet": {"yeni adres": ""}`

5. **Unvan Değişikliği**
   - `"konu": "Unvan Değişikliği"`
   - `"özet": {"eski unvan": "", "yeni unvan": ""}`
   - **Not:** Tescil edilen hususlarda unvan varsa.

6. **Amaç ve Konu Değişikliği**
   - `"konu": "Amaç ve Konu Değişikliği"`
   - `"özet": {"eski amaç ve konu": "", "yeni amaç ve konu": ""}`
   - **Not:** Bir cümlelik özet.

7. **Diğer**
   - Eğer yukarıdaki konulardan birine uymuyorsa:
     - `"konu": "Diğer"`
     - `"özet": { "Bir cümlelik özet"}`
"""

dealer_system_prompt = """
Lütfen metinde aşağıdaki maddelerden hangilerini içeren tescil edilen hususlar varsa, her birini ayrı ayrı özetleyiniz. Sadece değişiklikleri belirtiniz.

Her konu için çıktıyı aşağıdaki formatta ve **geçerli bir JSON dizisi** olarak veriniz. **Lütfen tüm çıktıyı tek satırda, ekstra boşluk veya satır sonu karakterleri kullanmadan veriniz.**

[{"konu": "Konu Adı", "özet": { /* Özet içeriği burada yer alacak */ }}, /* Diğer konular */]

**Notlar:**

- Çıktı **sadece** yukarıdaki formata uygun ve geçerli bir JSON olmalıdır.
- Anahtarlar ve string değerler için **çift tırnak** `"` kullanınız.
- **Ekstra boşluk veya satır sonu karakterleri kullanmayınız.**
- TCKN alanı '111******11' formatında olmalıdır.
- Pay kısımlarında sadece pay adetlerini al, TL olarak alma.

**Konular ve Beklenen Özet İçerikleri:**

1. **Sermaye Değişikliği**
   - `"konu": "Sermaye Değişikliği"`
   - `"özet": {"son ortaklık yapısı": [{"tckn": "", "ad soyad": "", "pay": ""}, ...]}`

2. **Ortaklıklarda Değişiklik**
   - `"konu": "Ortaklıklarda Değişiklik"`
   - `"özet": {"son ortaklık yapısı": [{"tckn": "", "ad soyad": "", "pay": ""}, ...]}`

3. **Yetkililerde Değişiklik**
   - `"konu": "Yetkililerde Değişiklik"`
   - `"özet": {"eski yetkililer": [{"tckn": "", "ad soyad": "", "yetki": ""}, ...], "yeni yetkililer": [{"tckn": "", "ad soyad": "", "yetki": ""}, ...]}`
   - **Not:** Bütün yetkileri kapsayınız.

4. **Adres Değişikliği**
   - `"konu": "Adres Değişikliği"`
   - `"özet": {"yeni adres": ""}`

5. **Unvan Değişikliği**
   - `"konu": "Unvan Değişikliği"`
   - `"özet": {"eski unvan": "", "yeni unvan": ""}`
   - **Not:** Tescil edilen hususlarda unvan varsa.

6. **Amaç ve Konu Değişikliği**
   - `"konu": "Amaç ve Konu Değişikliği"`
   - `"özet": {"eski amaç ve konu": "", "yeni amaç ve konu": ""}`
   - **Not:** Sadece **"galeri, araç alım, satım"** ile ilgili kısımları özetleyiniz. Bir cümlelik özet.

7. **Diğer**
   - Eğer yukarıdaki konulardan birine uymuyorsa :
     - `"konu": "Diğer"`
     - `"özet": "Bir cümlelik özet"`
"""

consumer_system_prompt_old = """metinde aşağıdaki maddelerden hangisini içeren tescil edilen husus varsa özetler misin? Sadece değişiklikler. 
Birden fazla konu varsa her konu için ayrıca dön. konuları sadece virgül ',' ile ayır. Pay kısımlarından sadece pay miktarlarını al.
Şu formatta dön: konu: {}, özet: {}. özet içeriği json formatında olmalı. Her konu için özet içeriği aşağıda parantez içerisinde.
Konular aşağıdaki gibi:
Sermaye Değişikliği ("son ortaklık yapısı" : {{tckn : '', ad soyad: '', pay: ''}, {tckn : '', ad soyad : '', pay : ''},...})
Ortaklıklarda Değişiklik ("son ortaklık yapısı ": {{tckn : '', ad soyad: '', pay: ''}, {tckn : '', ad soyad : '', pay : ''},...})
Yetkililerde Değişiklik ("eski yetkililer": {{tckn : '', ad soyad: '', yetki: ''}, {tckn : '', ad soyad: '', yetki: ''},...), ("yeni yetkililer": {tckn : '', ad soyad: '', yetki: ''}, {tckn : '', ad soyad: '', yetki: ''}, ... ). Bütün yetkileri kapsa
Adres Değişikliği (yeni adres)
Unvan Değişikliği (eski unvan, yeni unvan) Tescil edilen husularda unvan varsa. 
Amaç ve Konu Değişikliği (eski amaç ve konu, yeni amaç ve konu). Bir cümlelik özet
Yukarıdaki konulardaki beklenen içerik yoksa konu: {Diğer}, özet: {bir cümlelik özet}
                                    """

dealer_system_prompt_old = """metinde aşağıdaki maddelerden hangisini içeren tescil edilen husus varsa özetler misin? Sadece değişiklikler. 
Birden fazla konu varsa her konu için ayrıca dön. konuları sadece virgül ',' ile ayır. 
Şu formatta dön: konu: {}, özet: {}. özet içeriği json formatında olmalı. Her konu için özet içeriği aşağıda parantez içerisinde.
Konular aşağıdaki gibi:
Sermaye Değişikliği ("son ortaklık yapısı" : {{tckn : '', ad soyad: '', pay: ''}, {tckn : '', ad soyad : '', pay : ''},...})
Ortaklıklarda Değişiklik ("son ortaklık yapısı ": {{tckn : '', ad soyad: '', pay: ''}, {tckn : '', ad soyad : '', pay : ''},...})
Yetkililerde Değişiklik ("eski yetkililer": {{tckn : '', ad soyad: '', yetki: ''}, {tckn : '', ad soyad: '', yetki: ''},...), ("yeni yetkililer": {tckn : '', ad soyad: '', yetki: ''}, {tckn : '', ad soyad: '', yetki: ''}, ... ). Bütün yetkileri kapsa
Adres Değişikliği (yeni adres)
Unvan Değişikliği (eski unvan, yeni unvan) Tescil edilen husularda unvan varsa. 
Amaç ve Konu Değişikliği (eski amaç ve konu, yeni amaç ve konu). Sadece 'galeri, araç alım,satım' ile ilgili kısımları özetle. 1 cümlelik özet
Yukarıdaki konulardaki beklenen içerik yoksa konu: {Diğer}, özet: {bir cümlelik özet}
                                    """
