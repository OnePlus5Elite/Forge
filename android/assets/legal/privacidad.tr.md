# Gizlilik

Sürüm 2 · 18 Ekim 2026 · Hefesto 0.7.6 ve sonrası için geçerlidir.

## Özü

Hefesto verilerinizi toplamaz. Hesap yok, kullanım sayacı yok, reklam veya analiz yok ve uygulamada yaptıklarınızı alan hiçbir proje sunucusu yok. Dışarıya kendiniz gönderdikleriniz dışında her şey telefonunuzda kalır; bunun ne zaman olduğu burada madde madde yazılıdır.

## Telefonunuzda ne saklanır

- Projeleriniz, dosyaları, ajanla sohbetleri, hafızaları (MEMORIA.md) ve çöp kutuları, uygulamanın özel alanında.
- Ayarlarınız: görünüm, dil, seçilen ajan, kaydedilen temalar, arka planlar ve kapaklar (seçilen görsellerin küçültülmüş bir kopyası tutulur).
- Yapay zekâ anahtarlarınız ve Kitaplık kaynaklarının anahtarları ile bağlarsanız GitHub erişimi; şifreli ve Android yedeklerinin dışında.
- Linux ortamı, Agora araçları ve yüklediğiniz modeller.
- Uygulamanın etkinlik günlüğü ve beklenmedik kapanma raporları, bir arızayı inceleyebilmeniz için. Siz göndermedikçe oradan çıkmazlar.

Bunların hiçbiri kendiliğinden hiçbir yere gönderilmez. Uygulamayı kaldırdığınızda Android hepsini siler.

## Telefondan ne zaman bir şey çıkar

Yalnızca siz istediğinizde ve her zaman sizin seçtiğiniz tarafa:

- Yapay zekâ anahtarınızla çalışan ajan: isteğiniz, ajanın okuması gereken proje bağlamı ve verdiğiniz ekler, o anahtarın sağlayıcısına (OpenAI, Google, Anthropic, OpenRouter veya yapılandırdığınız sağlayıcı) onun koşullarıyla gider. Hefesto o konuşmayı telefonunuzun dışında ne görür ne saklar.
- Harici ajanlar (Antigravity, OpenCode vb.): Onları Agora'dan siz yüklersiniz ve kendi hizmetleriyle sizin hesabınızla konuşurlar. Onların koşulları geçerlidir.
- Yerel modeller: telefonda çalışır. İndirmek Hugging Face'e bir bağlantıdır; kullanmak hiçbir yere bağlanmaz.
- GitHub: klonlamak, değişiklik göndermek veya pull request açmak GitHub hesabınızı kullanır. Uygulamaya gizli bilgi koymamak için yetkilendirme alışverişi projenin küçük bir aracısından (Cloudflare Worker) geçer; aracı o adımın durumunu beş dakika tutar ve sonra siler; kodunuzu veya dosyalarınızı asla görmez.
- Agora ve Kitaplık: bir araç veya materyal indirmek, bulunduğu sunucuya (GitHub, Ubuntu depoları, Hugging Face, Sketchfab, Pexels, Pixabay, Freesound, Poly Haven…) bir bağlantıdır. Anahtarlı kaynaklar girdiğiniz anahtarı kullanır.
- Yeni sürüm denetimi: yayımlanan sürümlerin listesi için GitHub'a bir istek. Her bağlantının taşıdığı dışında (IP adresiniz) size ait hiçbir şey taşımaz.
- Sorun bildirme: siz gönderirsiniz. Yazdıklarınızı, Hefesto ve Android sürümünü, telefon modelini, belleği, etkin ajanı ve günlüğün son satırlarını içerir. Anahtarlar, belirteçler ve parolalar, yanlışlıkla yapıştırmış olsanız bile göndermeden önce karartılır. Göndermeden önce tam metni görürsünüz. Bir form hizmeti aracılığıyla yazarın e-postasına ulaşır; göndermek yerine kopyalayabilir veya dilediğiniz gibi paylaşabilirsiniz.
- Projeyi destekleme: düğme tarayıcınızda Ko-fi sayfasını açar. Orada olanlar Ko-fi ile sizin aranızdadır.

## İzinler

- İnternet: yukarıdakilerin tümü için.
- Mikrofon: yalnızca sohbette dikte etmek için, telefonunuzun konuşma tanımasıyla. Mikrofona ilk dokunuşunuzda istenir ve reddedilebilir: uygulama çalışmaya devam eder.
- Bildirimler: ajan bitirdiğinde, izin istediğinde veya başarısız olduğunda haber vermek ve ekran kapalıyken çalışmaya devam etmek için.
- Kamera: Hefesto kamera izni istemez. «Fotoğraf çek» telefonun kamera uygulamasını açar ve fotoğrafı alır.
- Dosyalar: Hefesto Android'in seçicisini kullanır. Yalnızca açmayı, içe veya dışa aktarmayı seçtiğiniz dosyalara dokunur.
- Uygulama yükleme: derlediğiniz APK'ları yükleyebilmeniz için. Her zaman Android yükleyicisi üzerinden.
- Pil sınırı olmadan (isteğe bağlı): Android bir derlemeyi veya uzun bir yanıtı kesmesin diye.

## Çocuklar

Hefesto 16 yaş altına yönelik değildir ve kimseden veri istemez.

## Haklarınız

Hefesto verilerinizi hiçbir yerde saklamadığından, telefonunuzun dışında istenecek veya silinecek bir şey yoktur. İçindekileri silmek için: istediğiniz projeleri silin, Ayarlar › Yardım'dan günlüğü boşaltın veya uygulamayı kaldırın. Bir rapor gönderdiyseniz ve silinmesini istiyorsanız Ayarlar › Yardım'dan yazın; silinir.

## Değişiklikler

Bu metin değişirse sürüm numarası ve tarihi değişir ve uygulama bunu sürümün yeniliklerinde gösterir. Önceki sürümler herkese açık deponun geçmişinde kalır.

## İletişim

Ayarlar › Yardım › Sorun bildir, ya da GitHub'daki herkese açık Hefesto deposu.
