# Smart Feedback Analyzer

**Streamlit Community Cloud üçün demo budağı.** Python 3.13 və `app.py` seçin. Bu demo rəyləri serverdə, hər dəfə iki mətndən ibarət qruplarla emal edir. Yalnız anonim nümunələrdən istifadə edin. Aşağıdakı ekran görüntüləri və qiymətləndirmə [lokal versiyaya](https://github.com/allahverdi20242024-create/smart-feedback-analyzer/tree/main) aiddir.

Azərbaycan dilində onlayn mağaza rəylərini təhlil edən lokal Streamlit tətbiqi. Alıcı məhsuldan razı qalıb çatdırılmadan şikayət edə bilər. Buna görə alət ümumi emosional tonu və qeyd edilən mövzuları ayrı hesablayır.

**20 yeni rəydə** emosional ton 19 dəfə (95%), mövzuların tam siyahısı 16 dəfə (80%) düzgün tapıldı. Mövzu üzrə micro F1 92% oldu. [Proqnozlar](results/predictions.csv) · [Metrikalar](results/evaluation_results.json) · [Demo görüntüsü](docs/batch.png)

## Quraşdırma və işə salma

Yoxlanmış mühit Windows 11 x64, Python 3.13.14, Intel Core i7-14650HX və 16 GB RAM-dır. GPU, hesab və API açarı tələb olunmur. Aşağıdakı PowerShell əmrlərini layihənin kökündə icra edin. Mövcud virtual mühit varsa, ilk əmri keçin.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

Brauzerdə [lokal tətbiqi](http://127.0.0.1:8501) açın. Serveri dayandırmaq üçün terminalda Ctrl+C basın. Linux və macOS-da virtual mühitin Python yolu `.venv/bin/python` olur. Bu platformalarda ayrıca sınaq aparılmayıb.

İlk analizdə internet lazımdır. Hugging Face-dən LocalDoc çəkiləri (təxminən 1,11 GB) və tokenizer yüklənir. Model lokal keşdə qalır. Rəylər CPU-da emal olunur. Təkrar istifadədə interneti tam söndürmək üçün modeli endirdikdən sonra PowerShell-də `$env:HF_HUB_OFFLINE="1"` təyin edib eyni əmri işlədin. Yükləmə alınmasa, tətbiq xəta göstərir. Baseline avtomatik işə düşmür.

## Məxfilik və təhlükəsizlik

Lokal server əsas budağın standart ayarları ilə yalnız `127.0.0.1` ünvanında açılır. Model faylları sabit reviziyadan Safetensors formatında yüklənir. Model deposundan əlavə Python kodunun icrası söndürülüb.

[Onlayn demo](https://smart-feedback-analyzer.streamlit.app/) ayrıca `codex/streamlit-cloud` budağından işləyir. Brauzerə daxil edilən mətn və CSV faylları Streamlit serverinə göndərilir. Yalnız anonim nümunələrdən istifadə edin. Tətbiq rəyləri fayla və ya verilənlər bazasına yazmır. Analiz nəticələri sessiya daxilində saxlanır. CSV yükləmək üçün əlavə sütunları silib yalnız anonim `review` sütununu saxlamaq tövsiyə olunur.

## İstifadə və demo

![Analiz ekranı və interaktiv rəy nümunələri](docs/front.png)

- **Single Review Analysis** bölməsində rəyi yazıb **Analyze** düyməsinə basın. İlkin mətn, yekun sentiment, mövzu siyahısı və modelin öz sinfi üçün balı göstərilir. Nümunə kartına klikləsəniz, həmin rəy dərhal analiz olunur.
- **Batch Analysis** bölməsində **Siyahı** seçib hər sətrə bir rəy yazın, **CSV faylı** seçib fayl yükləyin və ya **Demo** seçin. **Rəyləri analiz et** düyməsinə basın. Eyni mənbədə dəyişiklik tətbiq ediləndə nəticələr yenilənir. Mətn sahəsindən çıxmaq üçün Tab düyməsindən istifadə edə bilərsiniz.
- **Rəylər üzrə nəticələr** cədvəlində sentiment filtri yalnız göstərilən sətirləri dəyişir. Ümumi statistika və qrafiklər bütün etibarlı rəylər üzrə qalır. Hər səhifədə ən çox 12 rəy göstərilir.
- [Demo faylında](data/sample_reviews.csv) 12 rəy var. Lokal icrada 5 Positive, 3 Neutral, 4 Negative alındı. Delivery 5 rəydə qeyd edildi. Bu rəqəmlər modelin proqnozlarıdır. Demo etiketli test kimi istifadə olunmur.

### Tək rəy nümunəsi

> Çatdırılma çox gecikdi, amma məhsul keyfiyyətlidir.

Yekun ton **Neutral**, mövzular **Quality** və **Delivery** oldu. LocalDoc ilkin olaraq **Positive** seçdi (99,98%). Balans qaydası yekun sinfi dəyişdi. Ekrandakı 99,98% ilkin Positive proqnozuna aiddir. Neutral üçün əlavə bal yaradılmır.

![Tək rəyin lokal analizində ilkin və yekun qərarlar](docs/single.png)

### CSV formatı və giriş yoxlamaları

UTF-8 və ya UTF-8 BOM, vergül ayırıcı və bir `review` başlığı istifadə edin. Əlavə unikal başlıqlara icazə verilir. Vergüllü və çoxsətirli rəyi qoşa dırnağa alın.

```csv
review
"Qiymətə çatdırılma daxildir?"
"Kuryer çox nəzakətli idi, təşəkkürlər!"
```

Fayl həddi 2 MiB, bir dəfəyə ən çox 500 etibarlı rəy, hər rəydə ən çox 4000 simvoldur. Siyahı sahəsi 2 milyon simvolla məhdudlaşır. Boş sətirlər, `null`, `NaN`, `N/A` kimi itkin dəyərlər, hərfsiz və həddən uzun rəylər ötürülür. Buna görə sırf emoji ilə yazılan rəylər də sayılmır. Təkrarlanan etibarlı sətirlər ayrıca sayılır. Yanlış kodlaşdırma, pozulmuş dırnaqlar, əskik başlıq və uyğunsuz sütun sayı bütün fayl üçün xəta verir. Tam boş yükləmə də rədd edilir.

### Statistika

Hər sentimentin faizi həmin sinfin sayının **yalnız analiz edilmiş rəy sayına** nisbətinin 100-ə hasilidir. Ekranda yuvarlaqlaşdırma səbəbilə cəm 100%-dən az fərqlənə bilər. Sentiment Distribution halqası bu sayları, Topic Distribution sütunları isə hər mövzunun rast gəlindiyi rəy sayını göstərir.

Eyni mövzu bir rəydə üç dəfə çəkilsə də bir dəfə sayılır. Bir rəy dörd mövzunu da qeyd edə bilər. Buna görə mövzu saylarının cəmi rəy sayını keçə bilər. Maksimum eynidirsə, bütün liderlər göstərilir. Uyğunluq yoxdursa, mövzu siyahısı boş qalır.

![Demo rəylərinin toplu təhlili, statistika, iki qrafik və nəticə cədvəli](docs/batch.png)

## Arxitektura və texnologiyalar

`Giriş → mətnin hazırlanması → sentiment modeli və qərar qaydaları → mövzular → nəticələr → statistika`

| Fayl | Vəzifə |
| --- | --- |
| [app.py](app.py), [ui.py](src/ui.py), [style.css](style.css) | Streamlit interfeysi, sessiya daxilində nəticələr, `st.cache_resource` ilə ortaq model |
| [inputs.py](src/inputs.py), [preprocessing.py](src/preprocessing.py) | CSV, giriş yoxlamaları, Unicode və ayrıca qayda mətnləri |
| [sentiment_analyzer.py](src/sentiment_analyzer.py) | Hugging Face Transformers, SentencePiece və PyTorch ilə üç sinifli XLM-R |
| [baseline.py](src/baseline.py), [decisions.py](src/decisions.py), [analyzer.py](src/analyzer.py) | Lüğət müqayisəsi, qərar qaydaları, yoxlama xəbərdarlıqları, ilkin və yekun qərarın saxlanması |
| [topic_classifier.py](src/topic_classifier.py) | Müstəqil mövzu qaydaları |
| [statistics.py](src/statistics.py), [charts.py](src/charts.py) | Saylar, faizlər və Plotly qrafikləri |
| [evaluation](evaluation), [tests](tests) | Pandas ilə cədvəllər, scikit-learn ilə metrikalar, pytest ilə yoxlamalar |

Model üçün `eval()` və `torch.inference_mode()` istifadə olunur. Eyni anda 8 mətnə qədər, hər mətn üçün xüsusi tokenlər daxil olmaqla maksimum 512 token emal edilir. Daha uzun mətnin sonu sentiment modelinə çatmır. Mövzu qaydaları bütün rəyi görür. CPU paralelliyi ən çox 4 hesablama axını ilə məhdudlaşdırılıb.

## Model seçimi və development nəticələri

[24 development rəyi](data/development_reviews.csv) əvvəlcədən hər sinfə 8 nümunə ayrılaraq yazılıb. [Hər iki modelin proqnozları](results/development.csv) eyni mətnlər üzrə çıxarılıb. Hər iki modeldə sinif sırası 0 Negative, 1 Neutral, 2 Positive-dir. LocalDoc konfiqurasiyasında ümumi LABEL adları olduğuna görə sıra model kartından götürülüb.

| Yanaşma | Düzgün | Accuracy | Keşdən yükləmə | 24 rəy, CPU |
| --- | ---: | ---: | ---: | ---: |
| CardiffNLP | 18/24 | 75,00% | 4,98 s | 0,54 s |
| LocalDoc | 19/24 | 79,17% | 1,55 s | 0,43 s |
| LocalDoc və qərar qaydaları | 23/24 | 95,83% | — | — |
| Lüğət baseline | 22/24 | 91,67% | — | — |

Vaxtlar keş hazır olduqdan sonra bir lokal icrada ölçülüb. İdxal və internetdən yükləmə bu vaxta daxil deyil. Modellərin işə salınma sırası da vaxta təsir edə bilər. RAM üçün minimum tələb ölçülməyib. Hər iki modelin çəkisi ayrı-ayrılıqda təxminən 1,11 GB-dır. Çəkilərdən əlavə kitabxana, tokenizer və aralıq hesablamalar üçün yaddaş lazımdır.

- **[CardiffNLP twitter-XLM-RoBERTa](https://huggingface.co/cardiffnlp/twitter-xlm-roberta-base-sentiment)** təxminən 198 milyon tvit üzərində təlim keçib. Sentiment üçün əlavə təlimin səkkiz dili arasında Azərbaycan dili yoxdur. [Üç sinif uyğun gəlir](https://huggingface.co/cardiffnlp/twitter-xlm-roberta-base-sentiment/blob/main/config.json), ancaq tvit və mağaza rəyi fərqli mətn növləridir. Yoxlanmış kartda çəkilər üçün ayrıca lisenziya göstərilməyib. Açıq yükləmə sərbəst kommersiya icazəsi kimi qəbul edilməyib.
- **[LocalDoc sentiment_analysis_azerbaijani](https://huggingface.co/LocalDoc/sentiment_analysis_azerbaijani)** təxminən 278 milyon parametrli XLM-RoBERTa modelidir. [Azərbaycan dili məlumatları](https://huggingface.co/datasets/LocalDoc/sentiments_dataset_azerbaijani) üzərində əlavə təlim keçib. Mağaza rəyləri üzrə ayrıca zəmanət yoxdur. Kartda [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) göstərilir. Burada LocalDoc-un orijinal çəkiləri dəyişdirilmədən qeyri-kommersiya tədris demosu üçün istifadə olunur. Kommersiya tətbiqi üçün uyğun icazə və ya başqa model lazımdır. Repo çəkiləri paylamır.

**Seçim.** LocalDoc Azərbaycan dili üçün uyğunlaşdırılıb, eyni avadanlıqda işləyir və development dəstində CardiffNLP-dən bir rəy çox tapdı. Bu fərq statistik üstünlük sübut etmir. Lüğət development mərhələsində hazırlandığı üçün bu nəticənin yeni mətnlərə keçəcəyi məlum deyildi. Məsələn, “Heç kim zəngimə cavab vermədi.” üçün lüğət Neutral, hər iki model isə düzgün Negative verdi. Kontekst və həqiqi sinif balları üçün LocalDoc seçildi. Hər iki modelin konkret reviziyası kodda sabitdir.

## Azərbaycan dili, inkar və qarışıq rəylər

Orijinal mətn çıxışda qalır. Model üçün NFC normalizasiyası aparılır, ardıcıl boşluqlar birləşdirilir. Böyük hərflər, durğu işarələri, “deyil”, “yox”, “amma” və “lakin” qorunur. Qaydalar üçün ayrıca nüsxədə əvvəlcə İ → i və I → ı tətbiq olunur. Sonra ə/ı/ö/ü/ğ/ş/ç kimi hərflər sadələşdirilir. Beləliklə, məsələn, “ÇATDIRILMA” və “catdirilma” eyni qaydaya düşür. Bu sadələşdirmə fərqli sözləri də birləşdirə bilər.

- **Baseline** öyrədilməyib. Tanınan müsbət və mənfi sözlər +1 və −1 səs verir. Dərhal sonra gələn “deyil” və “yox” səsi çevirir. Cəm sıfırdırsa Neutral seçilir. Uzaq inkar, “razı qalmadım” kimi fel formaları, ironiya və fikirlərin fərqli çəkisi çətinlik yaradır.
- **Hibrid sentiment** bütün mətni modelə verir. Sonra [qərar qaydaları](src/decisions.py) açıq imtinanı, nasazlığı, mümkün istehzanı və balanslı fikirləri yoxlayır. Tək bir “amma”, “lakin” və ya “ancaq” bağlayıcısının hər tərəfində dəqiq bir tanınan əks qiymət varsa, daha güclü hökm olmadıqda Neutral seçilə bilər. “Ucuzdur, amma işləmir. Bir daha almaram!” cümləsində açıq imtina üstün gəlir. “Bahadır, amma çox rahat və möhkəmdir, yenə alaram.” isə Positive qalır. Bəzi şərt, inkar və problemin həllini bildirən ifadələr avtomatik düzəlişin qarşısını alır.
- **Mövzular** qiymət (Price), xidmət (Service), keyfiyyət (Quality) və çatdırılma (Delivery) üçün ayrı-ayrılıqda yoxlanır. Söz başlanğıcları bəzi şəkilçiləri və yazılış fərqlərini əhatə edir. Məsələn, “bağlamanı gətirəcəklər” çatdırılma göstəricisidir. “Məhsul xoşuma gəldi” ifadəsində eyni məna yoxdur. “Məhsul” təkbaşına Quality yaratmır. Bu yanaşma tam morfoloji analiz aparmır.
- **Kontekst** üçün rəy durğu işarələri və bağlayıcılarla hissələrə ayrılır. Hər hissənin mövzuları sonda birləşdirilir. “Geri ödəniş” prosedur kimi Service sayılır. Məbləğ də göstərilirsə, Price əlavə olunur. Qutuda detalın çatışmaması Quality sayılır. “Xidmət mərkəzi işləyir?” ilə “Cihaz işləyir?” suallarını ayırmaq üçün felin yaxınlığındakı sözlər yoxlanır.

## Müstəqil qiymətləndirmə

[İlk sınağın](results/previous/evaluation_results.json) nəticələri sentiment üzrə 90%, mövzular üzrə 85% idi. [İkinci sınaqda](results/previous/v2/evaluation_results.json) hər iki göstərici 95% oldu. Hər dəfə fərqli 20 rəy işlədilib. Bu faizləri birbaşa tutuşdurmaqla versiyalar arasında üstünlük müəyyən etmək olmaz.

Yeniləmə zamanı [10 çətin nümunə](data/context_checks.csv) üzərində işlədik. Əvvəlki versiya tonu 9, mövzuları 6 rəydə düzgün tapmışdı. Hazırkı versiya həmin 10 rəyi və [5 reqressiya nümunəsini](data/regression_reviews.csv) hər iki meyar üzrə düzgün emal etdi. Bunlar qaydaların hazırlanmasında istifadə edildiyi üçün müstəqil sınağa daxil edilməyib.

Model, qaydalar və qiymətləndirmə kodu sabitləşdirildikdən sonra [20 yeni test rəyi](data/test_reviews.csv) yazıldı. Etiketlər proqnozlardan əvvəl məna əsasında təyin edildi. Nümunələr layihə üçün tərtib edilib, real müştəri bazasından götürülməyib və ikinci annotator tərəfindən təsdiqlənməyib. Skript normallaşdırılmış mətni development, demo, reqressiya, kontekst yoxlamaları və hər iki əvvəlki test dəsti ilə müqayisə edir. Tam təkrar olduqda qiymətləndirmə dayandırılır. Nəticələri gördükdən sonra qaydalar və düzgün cavablar dəyişdirilmədi.

- 7 Positive, 6 Neutral və 7 Negative. Faktlar, emosiyasız suallar və balanslı fikirlər Neutral, istehza ilə çatdırılan narazılıq Negative kimi işarələnib.
- 6 Price, 6 Service, 7 Quality və 6 Delivery, cəmi 25 mövzu qeydi. 7 rəydə iki, 11 rəydə bir mövzu var. 2 rəydə mövzu yoxdur. CSV-də `|` ayırıcıdır, boş xana boş çoxluqdur.

### Eyni 20 rəy üzrə nəticələr

| Yanaşma | Sentiment Accuracy | Topic Exact Match |
| --- | ---: | ---: |
| Sadə lüğət baseline | 14/20 · 70% | — |
| LocalDoc, düzəlişsiz | 17/20 · 85% | — |
| Əvvəlki tətbiq | 19/20 · 95% | 14/20 · 70% |
| **Yenilənmiş tətbiq** | **19/20 · 95%** | **16/20 · 80%** |

[Əvvəlki versiya](results/previous/paired_predictions.csv) dəyişikliklərdən öncə saxlanmış ZIP-dən çıxarılıb və [hazırkı versiya](results/predictions.csv) ilə eyni 20 rəydə işlədilib. [Əvvəlki](results/previous/paired_results.json) və [cari](results/evaluation_results.json) hesabatlarda test faylının SHA-256 dəyəri eynidir. İlkin modelin sinifləri eyni qaldı. Kitabxanalar yenilənəndən sonra iki rəyin model balında 0,000002-dən kiçik fərq yarandı. Cari skript yalnız cari nəticələri yenidən yaradır. Lüğət və düzəlişsiz model yalnız sentiment üçündür.

Sentiment Accuracy düzgün tonların sayının bütün rəylərə nisbətidir. Topic Exact Match üçün mövzu çoxluqları eyni olmalıdır. Sıra nəzərə alınmır. Micro göstəriciləri bütün rəy–mövzu cütləri üzrə hesablanır. 23 düzgün, 2 artıq və 2 buraxılmış mövzu qeydi var.

| Mövzu göstəricisi | Hesab | Nəticə |
| --- | ---: | ---: |
| Micro precision | 23 / 25 | 92% |
| Micro recall | 23 / 25 | 92% |
| Micro F1 | 46 / 50 | 92% |

Precision tapılanların, recall gözlənilənlərin hansı hissəsinin düzgün olduğunu göstərir. F1 bu iki göstəricinin harmonik ortasıdır.

**Sentiment üzrə qarışıqlıq matrisi** sətirdə gözlənilən, sütunda yekun sinfi göstərir.

| Gözlənilən | Negative | Neutral | Positive |
| --- | ---: | ---: | ---: |
| Negative | 6 | 0 | 1 |
| Neutral | 0 | 6 | 0 |
| Positive | 0 | 0 | 7 |

### Səhvlər və düzəlişlər

- **1-ci rəy.** Qulaqcığın səsinin təmiz olması keyfiyyət əlamətidir. Qaydalar yalnız Price tapdı və Quality mövzusunu buraxdı.
- **2-ci rəy.** Filialın iş saatı barədə sualda “neçəyə” sözü vaxt bildirir. Service düzgün tapıldı, amma Price artıq əlavə edildi. Əvvəlki versiya Price və Quality vermişdi.
- **6-cı rəy.** Hədiyyənin bayramdan iki həftə sonra gətirilməsinə görə istehzalı təşəkkür Negative və Delivery gözləntisi daşıyırdı. Model 99,98% balla Positive seçdi. “Hədiyyəni ... gətirdiniz” ifadəsi çatdırılma və gözləmə qaydalarına düşmədi. Mövzu boş qaldı və xəbərdarlıq yaranmadı.
- **17-ci rəy.** “servis berbad isleyir” xidmət haqqındadır. Qayda “işləyir” felini cihazın işi kimi də oxudu və Service ilə birlikdə artıq Quality verdi.
- **8 və 15-ci rəylər.** Qutuda kabelin olmaması Quality, geri ödəniş üçün qəbz tələbi Service kimi düzgün müəyyən edildi. Bu iki rəy eyni dəstdə mövzu dəqiqliyini 10 faiz bəndi artırdı.
- **12 və 14-cü rəylər.** Əks fikirlərin tarazlığı ilkin Negative qərarını Neutral etdi. Fincanın tutacağının qopması ilkin Positive qərarını Negative etdi. İkinci nümunədə ton düzəlsə də, sarkazm xəbərdarlığı yaranmadı.

İki sarkastik rəydən birində yekun ton düzgün tapıldı. Heç biri yoxlama üçün işarələnmədi. Bir rəy 5 faiz bəndinə bərabərdir. Bu kiçik sınaq real mağaza rəylərində eyni nəticəyə zəmanət vermir.

## Sarkazm, confidence və insan yoxlaması

> Əla, sifarişim cəmi 3 həftəyə gəldi.

Gözlənilən və yenilənmiş tətbiqdə alınan nəticə **Negative / Delivery**-dir. Bu rəy development nümunəsidir. CardiffNLP Positive (47,18%), LocalDoc Positive (99,98%) verdi. “Əla” səthi tərifdir. “Cəmi” ifadəsinin ironiyasını anlamaq üçün üç həftənin müştərinin gözlədiyindən uzun ola biləcəyini nəzərə almaq lazımdır.

![Təriflə gecikmə arasındakı ziddiyyət, modelin ilkin balı və insan yoxlaması xəbərdarlığı](docs/irony.png)

**Qərar necə verilir?** Təriflə yanaşı aydın nasazlıq və ya sifariş/gözləmə kontekstində ən azı beş günlük müddət görünəndə sistem mümkün istehzanı işarələyə bilər. Təkcə müddət səbəbindən ton çevrilmir. Nasazlıq, “cəmi”, “guya”, “bravo” kimi əlavə işarə və ya sifarişin gözlənilən tədbirdən sonra gəlməsi mənfi qərara səbəb ola bilər. Beş gün sadə demo həddidir. Vəd edilmiş tarix, əvvəlki dialoq və səs tonu əlçatan deyil. Beynəlxalq sifarişdə uzun müddət normal ola bilər. Sarkazm problemi açıq qalır.

**Balın mənası.** Modelin üç xam çıxışına softmax tətbiq edilir. `model_sentiment` ən böyük qiymətin sinfi, `confidence` həmin faktiki qiymətdir (0–1). `predicted_sentiment` yekun qərardır. Qaydalar sinfi dəyişsə də ilkin balı dəyişmir. `reason` qərar dəyişikliyini, `warning` insan yoxlamasının səbəbini saxlayır. Bu bal mövzu və ya qaydanın etibarlılığını ölçmür.

Yeni 20 rəydə orta model balı 98,41% idi, ilkin modelin faktiki dəqiqliyi 85% oldu. Üç ilkin səhvdən ikisində bal 90%-dən yüksək idi. Buna görə yüksək bal dəqiqlik zəmanəti vermir. Aşağı bal siniflərin bir-birinə yaxın ola biləcəyini göstərir. 60%-dən aşağı bal üçün xəbərdarlıq verilir. Bu, statistik kalibrləmə deyil, yoxlamaya yönləndirmə üçün seçilmiş həddir.

**İnsan yoxlaması.** Toplu nəticələrdə işarələnmiş sətir varsa “Yalnız yoxlama tələb edən rəylər” seçimi görünür. Filtr cədvəli daraldır, ümumi statistikanı dəyişmir. Operator mətni və sifarişin vəd edilmiş tarixini tutuşdura bilər. Yekun sınaqda 20 rəydən heç birinə xəbərdarlıq verilmədi. Buna görə vaxtaşırı işarəsiz rəylərdən də nümunə yoxlamaq lazımdır.

## Testləri və nəticələri təkrarlamaq

Layihənin kökündən PowerShell-də işlədin. İlkin quraşdırmada interneti açıq saxlayın.

```powershell
.\.venv\Scripts\python.exe -m compileall -q app.py src evaluation tests
$env:RUN_MODEL_TESTS="1"
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m evaluation.evaluate
```

`RUN_MODEL_TESTS` verilmədikdə iki real model testi ötürülür. Qiymətləndirmə əmri həmişə real modeli işlədir, [JSON hesabatını](results/evaluation_results.json) və [CSV proqnozlarını](results/predictions.csv) yenidən yazır. JSON-da test faylının SHA-256 dəyəri və model reviziyası var. Hesablama platforması dəyişəndə son onluq rəqəmlərdə fərq mümkündür.

İki namizədin müqayisəsini təkrarlamaq üçün aşağıdakı ayrıca əmri işlədin. CardiffNLP keşdə yoxdursa, əlavə təxminən 1,11 GB endiriləcək. Bu skript test dəstini oxumur.

```powershell
.\.venv\Scripts\python.exe -m evaluation.development
```

**Lokal QA nəticəsi.** İki real model testi daxil olmaqla 81 test keçdi. `pip check`, sintaksis, Ruff kod və format yoxlamaları keçdi. Ruff və brauzer sınağı üçün istifadə edilən Playwright əlavə yoxlama vasitələridir, tətbiqin asılılıqları deyil. Chrome-da tək rəy, nümunə seçimi, demo, siyahı redaktəsi, fayl yükləmə, yanlış CSV xəbərdarlığı, sarkazm xəbərdarlığı, yoxlama və ton filtrləri, səhifələmə sınaqdan keçirildi. İki bölmənin düzülüşü 320–1280 piksel aralığında səkkiz ekran enində yoxlanıldı. Eyni mühitdə oflayn təkrar qiymətləndirmə eyni JSON və CSV fayllarını verdi.

## Növbəti təkmilləşdirmələr

1. Müxtəlif mağazalardan icazəli, anonimləşdirilmiş Azərbaycan dili rəyləri toplamaq. Sarkazm və qarışıq rəyləri iki annotatorla ayrıca işarələmək.
2. Yeni development dəstində söz formalarını və dolayı mövzu ifadələrini yoxlamaq, kifayət qədər etiket olduqda domenə uyğun model və bal kalibrləməsini müqayisə etmək.
3. Bu sınağın səhvləri gələcək dəyişikliklərə istiqamət verərsə, növbəti qiymətləndirmə üçün toxunulmamış yeni test dəsti ayırmaq.
