# MAE YouTube Agent

MAE anime evreni için Android telefonda tarayıcı üzerinden kullanılabilen Türkçe içerik ajanı. Bölüm fikri, yaklaşık 1 dakikalık altı sahneli senaryo, sahne görsel/animasyon komutları, seslendirme metni ve YouTube/TikTok/Instagram başlık-açıklama taslakları üretir.

## Gereksinimler

- Python 3.10 veya üzeri
- Aynı Wi-Fi ağındaki bilgisayar ve Android telefon
- Ek Python paketi gerekmez

## Çalıştırma

1. Depo klasöründe `.env.example` dosyasını `.env` adıyla kopyalayın.
2. Ücretsiz, dış servise bağlanmayan varsayılan mod için ayarları değiştirmeden bırakın.
3. Sunucuyu başlatın:

   ```sh
   python3 app.py
   ```

4. Bilgisayarda `http://localhost:8000` adresini açın. Telefonda, bilgisayarın yerel ağ IP adresini kullanın; örneğin `http://192.168.1.20:8000`. Gerekirse işletim sistemi güvenlik duvarında yerel ağdan 8000 portuna erişim izni verin.
5. MAE karakterlerini, onaylanmış hikâye kanonunu ve korunacak ayrıntıları girin; bunlar tarayıcının yerel depolamasında saklanır. Fikir önerin veya kendi fikrinizi yazıp içerik paketini üretin. Sonucu `.md` dosyası olarak indirebilirsiniz.

## Üretim modu ve API anahtarı

Varsayılan `AI_PROVIDER=template` modu ücretsiz, anahtarsız ve tamamen yerel şablon üretimidir; hikâye kanonu depoda bulunmadığı için kanon bilgisi girilmezse taslaklar genel/yer tutucu kalır.

İsteğe bağlı olarak `.env` içinde `AI_PROVIDER=openai`, `OPENAI_API_KEY` ve tercihen `OPENAI_MODEL` ayarlanabilir. **OpenAI API kullanımı ücret doğurabilir.** Bu entegrasyon varsayılan olarak kapalıdır; ücretli servise otomatik kayıt yapılmaz ve kullanıcı açıkça bu modu etkinleştirmedikçe dış istek gönderilmez. Anahtar tarayıcıya aktarılmaz.

`.env` dosyasını paylaşmayın veya depoya eklemeyin. Bu uygulama video üretmez ve YouTube, TikTok veya Instagram'a otomatik yayın yapmaz.

## Testler

```sh
python3 -m unittest discover -s tests -v
```


## MAE v3 (telefon kurulumu)

- Karakterler, dünya kanonu ve korunacak tasarım bilgileri ilk açılışta hazır gelir.
- Boş konsept alanı yerine Kael hikâyesi için bir sonraki bölüm fikri yazılabilir.
- Ücretsiz şablon modu Kael ve Gölge Lordu için altı sahnelik bir bölüm taslağı verir.
- Bu sürüm gerçek video/ses üretmez ve sosyal platformlarda yayın yapmaz. Bunlar için ayrıca video/ses sağlayıcıları ve izinli hesap bağlantıları gerekir.
- AI_PROVIDER=openai yalnızca geçerli API anahtarıyla çalışır ve kullanım ücretli olabilir.


## Yardımcı ajan iş akışı

`agent_pipeline.py`, bölüm üretimini yedi denetlenebilir role ayırır: Hikâye, Senaryo, Görsel, Animasyon, Ses, Kalite ve Yayın Hazırlık. Bunlar ayrı barındırılan modeller değil, mevcut üretim motorunu sırayla çalıştıran yerel yazılım aşamalarıdır. Üretilen rapor panelde gösterilir; eksik kanon ve şablon modu sınırlamaları uyarı olarak belirtilir.

Gerçek video/ses üretimi ve sosyal ağlarda otomatik paylaşım bu pakette etkin değildir. Bunun için harici sağlayıcı entegrasyonları, API anahtarları/ücretleri ve hesap izinleri gerekir.
