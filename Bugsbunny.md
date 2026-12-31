# Bugsbunny — Active Defect Ledger

این فایل فقط باگ‌هایی را نگه می‌دارد که هنوز پیاده‌سازی، بررسی فنی یا آزمون لازم دارند. موارد تکمیل‌شده حذف می‌شوند؛ مواردی که فقط پذیرش مالک باقی دارند با وضعیت `[a]` مشخص می‌شوند.

**آخرین بازبینی:** 2027-01-01  
**HEAD سورس بررسی‌شده:** `f5059d1ec79220aa6dc7b36a892b7525bd6957e5` (`new-main`؛ آخرین commit فقط workflow موقت Firebase را حذف کرده است).  
**HEAD مبنای شواهد اجرایی:** `f5059d1ec79220aa6dc7b36a892b7525bd6957e5`؛ در این commit هشت بررسی CI موفق‌اند (Android APK، Eye Vision Runtime، Gemini Provider Reliability، Desktop Pointer Regression، Emotion Persistence، IPC، Secret Lifecycle و BUG-044) و Windows Desktop Installer هنگام آخرین مشاهده Pending بود. برای HEAD مستندات، CI اجرایی تازه‌ای گزارش نشده است. موفقیت CI به معنی پذیرش سخت‌افزار واقعی نیست.

**راهنمای وضعیت:** `[~]` کار فنی/تستی باقی است · `[a]` فقط پذیرش مالک باقی است.  
**اولویت:** P0 بحرانی · P1 زیاد · P2 متوسط. شماره‌های این فایل از ۱ شروع شده‌اند؛ شناسه‌های قبلی در هر مورد برای حفظ ارجاع اسناد دیگر آمده‌اند.

## خلاصه و ترتیب اجرا

| شماره | اولویت | وضعیت | عنوان | پیش‌نیاز |
|---:|---|---|---|---|
| 1 | P0 | [~] | هویت و شخصیت واقعی Avan در تمام مسیرهای Chat/Live | پایهٔ شخصیت |
| 2 | P0 | [~] | پایداری نشست Gemini Live و بازیابی اتصال | پایهٔ Live برای Vision |
| 3 | P0 | [~] | شناسهٔ یکتای هر اجرای Vision و رد فریم‌های قدیمی | پیش‌نیاز امنِ restart |
| 4 | P0 | [~] | هماهنگی چرخهٔ عمر Android Camera/Vision با Live | 2 و 3 |
| 5 | P1 | [~] | تاب‌آوری در برابر خطای موقت IPC فریم Android | 3 و 4 |
| 6 | P1 | [~] | صحت وضعیت و تحویل واقعی Live Vision در Windows/Android | 2 تا 5 |
| 7 | P1 | [~] | تشخیص قطعی HTTP 400 / INVALID_ARGUMENT | مستقل |
| 8 | P1 | [~] | عنوان خودکار موضوعی گفتگو | مستقل |
| 9 | P1 | [~] | تشخیص علت کندی و بسته‌شدن درخواست‌ها | مستقل |
| 10 | P1 | [~] | بازیابی معنایی و محدودیت زمانی Memory | مستقل؛ بهبود Chat/Live |
| 11 | P2 | [a] | پذیرش روی دستگاه برای ناوبری Android Settings/Back | پیاده‌سازی و CI انجام شده |

ترتیب ۲ تا ۶ عمدی است: ابتدا باید نشست Live قابل اتکا باشد، سپس هر اجرای Vision هویت مستقل داشته باشد، بعد lifecycle و retry اندروید اصلاح شوند و در پایان صحت انتهابه‌انتهای فریم سنجیده شود. منشأ دقیق قطع‌های گزارش‌شده هنوز با trace واقعی دستگاه اثبات نشده؛ موارد زیر رفتارهای کد و شکاف‌های آزمونِ مشاهده‌شده‌اند، نه ادعای علت قطعی شبکه.

---

## 1. BUG-001 — جداسازی هویت محصول AOne از شخصیت مکالمه‌ای Avan

**اولویت:** P0 — بحرانی  
**پلتفرم:** Windows و Android؛ مسیرهای Chat و Gemini Live  
**وضعیت:** [~]  
**ارجاع قبلی:** مورد مستقل جدید

**رفتار گزارش‌شده:** Avan در مکالمه گاهی به‌جای معرفی طبیعی با نام و شخصیت مورد انتظار، خودش را با نام AOne یا به‌عنوان یک مدل/دستیار عمومی معرفی می‌کند.

**اصلاح در تشخیص:** نام محصول **AOne** و شناسهٔ فنی قدیمی `kira` به‌خودی‌خود باگ نیستند و نباید برای رفع این مورد تغییر یا حذف شوند. مشکل، قاطی‌شدن برند محصول با نام شخصیت مکالمه‌ای است: پروفایل canonical در `rust/aone_app/src/character_profile_bootstrap.rs` نام AOne و دستور «You are AOne» را seed می‌کند و می‌گوید تنها هویت محصول AOne است؛ مسیر Chat از همین پروفایل prompt می‌سازد و مسیر Live نیز در `rust/aone_host/src/device.rs` نام و system prompt همان پروفایل را به Gemini می‌دهد. در مقابل، UI تنظیمات در `ui/src/SettingsSidebar.jsx` برچسب AVAN را نشان می‌دهد. این یعنی نام شخصیت در UI و prompt مکالمه‌ای یک قرارداد واحد ندارند.

**کار لازم:**
- هویت‌ها تفکیک و در یک قرارداد مشترک ثبت شوند: نام محصول/اپ **AOne** باقی بماند؛ نامی که شخصیت هنگام مکالمه با آن خود را معرفی می‌کند **Avan** باشد.
- شناسهٔ ذخیره‌شدهٔ `kira`، کلیدهای دیتابیس، session scope و داده‌های قدیمی حفظ شوند؛ تغییر نام شخصیت نباید migration مخرب یا شکستن داده‌های موجود ایجاد کند.
- Chat و Live از یک منبع canonical برای نام مکالمه‌ای، توصیف، لحن و دستور شخصیت استفاده کنند؛ تنظیمات و fallback نیز نباید دوباره AOne را به‌عنوان نام شخصیت تزریق کنند.
- معرفی عادی نباید بی‌دلیل به «من یک مدل هوش مصنوعی هستم» منحرف شود؛ اگر کاربر مستقیماً دربارهٔ ماهیت فنی سؤال کرد، پاسخ همچنان صادقانه باشد و ادعای انسان‌بودن نکند.
- پروفایل قدیمی یا تنظیمات ذخیره‌شده نباید بی‌صدا قرارداد جدید را override کنند.

**پذیرش:**
- پرسش «تو کی هستی؟» و معادل انگلیسی در Chat و Live، با پروفایل تازه و موجود، نام Avan را طبیعی و یکسان برگرداند؛ برند اپ همچنان AOne بماند.
- شروع Live، reconnect، تغییر conversation و راه‌اندازی مجدد به معرفی AOne/Kira به‌عنوان نام شخصیت مکالمه‌ای برنگردد.
- migration پروفایل‌های موجود، شناسهٔ `kira`، گفتگوها و حافظه را حفظ کند.
- تست‌های prompt assembly، profile migration و regression فارسی/انگلیسی برای Chat و Live اضافه شوند.

## 2. BUG-002 — ناپایداری نشست Gemini Live و بازیابی اتصال

**اولویت:** P0 — بحرانی  
**پلتفرم:** Windows و Android  
**وضعیت:** [~]  
**ارجاع قبلی:** مرتبط با بخش Live از BUG-110 و BUG-125

**رفتار گزارش‌شده:** Live مرتب قطع و دوباره متصل می‌شود؛ شروع، ادامه یا پایان نشست قابل اتکا نیست.

**شواهد سورس:**
- در `rust/aone_host/src/device.rs` تابع `configured_live_model` مقدار پیش‌فرض را `gemini-4-live` می‌گذارد و حتی مقدار صریح `gemini-live-1` یا `gemini-3.8-live` را به `gemini-4-live` تبدیل می‌کند. `rust/aone_host/src/voice_live.rs` نیز زنجیرهٔ startup را 4 → 1 → 3.8 می‌چیند. تست‌های `device.rs` و `voice_live_tests.rs` همین رفتار را تثبیت کرده‌اند. در عین حال comment بالای config در `device.rs` می‌گوید Live 1 مدل اصلی است؛ comment و رفتار واقعی با هم تناقض دارند. این رفتار با انتخاب قبلی مالک برای `gemini-live-1` به‌عنوان مدل اصلی سازگار نیست.
- کل بودجهٔ startup برابر ۷۵ ثانیه است.
- transport پس از حداکثر ۵ تلاش reconnect، خطای نهایی می‌دهد.
- reconnect، session resumption و fallback در `rust/aone_voice_live_bridge/src/transport.rs` انجام می‌شوند.

**نکتهٔ تشخیصی:** سقف پنج تلاش و انتخاب مدل، رفتار قطعی کد هستند؛ اما هنوز trace واقعی Android/Windows نشان نداده که قطع‌های کاربر دقیقاً از کدام عامل (شبکه، API، quota، resume، audio runtime، cancellation یا race) رخ می‌دهند.

**کار لازم:**
- trace هر نشست با شناسهٔ یکتا ثبت شود: مدل، key slot بدون افشای secret، مرحلهٔ handshake، setup، resume، علت disconnect، تعداد تلاش، backoff و نتیجهٔ نهایی.
- خطاهای fatal از retryable و quota از قطع موقت به‌طور دقیق تفکیک شوند.
- lifecycle نشست واحد بماند؛ start تکراری، stop هم‌زمان، reconnect و لغو startup نباید چند مالک یا چند نشست موازی بسازند.
- `gemini-live-1` به‌عنوان مدل اصلی مورد انتظار حفظ شود و فقط پس از شکست handshake، fallbackهای صریحاً تأییدشده امتحان شوند؛ انتخاب صریح کاربر نباید بی‌صدا به 4 بازنویسی شود. commentها، مقدار پیش‌فرض Settings، normalization و تست‌ها باید یک رفتار واحد را تعریف کنند.
- تغییر مدل وسط نشست فقط با سیاست مشخص انجام شود.
- پس از پایان retry، وضعیت نهایی به UI برسد و UI حالت Active کاذب نشان ندهد.
- قطع و وصل transport نباید transcript، پاسخ نیمه‌تمام، ابزارهای در حال اجرا یا صوت قدیمی را به نشست تازه نشت دهد.

**پذیرش:**
- آزمون‌های fake transport برای قطع قبل/بعد از setup، رد resume، quota، قطع شبکه، stop حین reconnect و پایان سقف retry.
- پس از reconnect، فقط یک نشست فعال باشد و پاسخ‌های تکراری یا stale audio تولید نشود.
- Windows و Android دلیل یکسان و قابل ردیابی برای هر پایان نشست نشان دهند.
- یک trace واقعی از گوشی و یک trace واقعی از Windows برای قطع گزارش‌شده ثبت و علت آن مشخص شود.

---

## 3. BUG-003 — نبود شناسهٔ یکتا برای هر اجرای Live Vision

**اولویت:** P0 — بحرانی  
**پلتفرم:** Android؛ قرارداد Host برای هر پلتفرمی که app-frame می‌فرستد  
**وضعیت:** [~]  
**ارجاع قبلی:** مورد مستقل جدید

**شواهد سورس:** در handler مربوط به `vision.start_live` مقدار `request.character_id` به‌عنوان `session_id` استفاده می‌شود. در Android نیز `vision.android_frame` همین character scope را به controller می‌رساند. در نتیجه اجرای متوالی Vision برای یک شخصیت می‌تواند شناسهٔ یکسان داشته باشد؛ این شناسه هویت یک اجرای مشخص دوربین/اشتراک نیست.
- `rust/aone_host/src/vision_live.rs`، handlerهای `vision.start_live` و `vision.android_frame`
- `ui/src/platform/android-vision.js`

**ریسک:** فریم دیررسِ اجرای قبلی با شناسهٔ ثابت شخصیت، از نظر session check به‌سادگی از اجرای تازه قابل تفکیک نیست.

**هماهنگی با Tracker:** بخش اجرای Camera/Vision با `LIVE-3` و `ANDROID-PRIVACY` در `PROJECT_TRACKER.md` هم‌پوشانی دارد و آن تسک‌ها هنگام این بازبینی به عامل دیگری واگذار شده‌اند؛ این مورد باید به همان اجرای مشترک وصل شود، نه اینکه پیاده‌سازی موازی ایجاد کند.

**کار لازم:**
- هنگام هر start موفق یک run/session token تصادفی و محدود تولید شود؛ character ID فقط scope هویتی بماند.
- token در start response، رویداد Native camera، هر فریم IPC و stop حمل شود.
- Host فقط فریم متعلق به run جاری را بپذیرد؛ token اجرای قبلی، فریم پس از stop و فریم دیررس پس از restart رد شوند.
- در stop، token قبلی فوراً revoke شود؛ start جدید token تازه داشته باشد.
- token و telemetry نباید شامل تصویر، محتوای دوربین یا secret باشند.

**پذیرش:**
- start/stop/start سریع، فریم دیررس و رویدادهای جابه‌جا‌شده نتوانند فریم قدیمی را وارد نشست تازه کنند.
- mismatch در Host به‌صورت قابل مشاهده و بدون crash رد شود.
- تست race و stale-frame در Rust و JavaScript اضافه شود.

---

## 4. BUG-004 — ناهماهنگی lifecycle دوربین Android با Live Vision

**اولویت:** P0 — بحرانی  
**پلتفرم:** Android  
**وضعیت:** [~]  
**ارجاع قبلی:** مورد مستقل جدید؛ مرتبط با LIVE-3

**رفتار گزارش‌شده:** Live Vision درست شروع نمی‌شود، با رفتن به پس‌زمینه قطع می‌شود و پس از برگشت به برنامه به‌درستی برنمی‌گردد.

**شواهد سورس:**
- `KiraNative.kt` در `Activity.onStop()` دوربین را با رویداد `paused` متوقف می‌کند.
- `android-vision.js` در واکنش به `paused` یا hidden شدن document، `stopForBackground()` را اجرا می‌کند.
- `stopForBackground()` دوربین، `vision.stop_live` و `vision.set_eye_enabled(false)` را اجرا می‌کند.
- مسیر متناظر برای reconcile و راه‌اندازی مجدد Vision هنگام برگشت Activity به foreground در همین ماژول دیده نمی‌شود.

**هماهنگی با Tracker:** lifecycle دوربین و سیاست توقف/بازگشت در پس‌زمینه با `ANDROID-PRIVACY` موجود در `PROJECT_TRACKER.md` هم‌پوشانی دارد و در زمان این بازبینی در اختیار عامل دیگری است؛ اجرای موازی نسازید.

**کار لازم:**
- وضعیت Camera، Eye Mode، Vision Controller و Gemini Live از یک state machine مشخص پیروی کند؛ هرکدام نباید مستقل از دیگری Active/Stopped اعلام شوند.
- transitionهای foreground، background، permission revoke، Activity recreation، خطای camera device و پایان Voice session تعریف شوند.
- هنگام رفتن به background دوربین طبق سیاست حریم خصوصی متوقف شود؛ پس از برگشت، وضعیت‌ها reconcile شوند و ادامهٔ اشتراک فقط با رضایت معتبر کاربر و رفتار صریح UI انجام شود. دوربین نباید بی‌صدا یا بدون رضایت دوباره روشن شود.
- stop باید idempotent باشد و پایان واقعی هر مالک را تأیید کند؛ خطای cleanup نباید با گزارش موفقیت پنهان شود.
- Activity recreation و از دست رفتن WebView listener نباید controller یتیم باقی بگذارد.

**پذیرش:**
- foreground/background چندباره، قفل/بازکردن گوشی، رفتن به Settings سیستم و برگشت از permission dialog آزمون شوند.
- پس از توقف، هیچ frame جدیدی ارسال نشود؛ پس از resume فقط با اقدام مجاز کاربر دوباره شروع شود.
- Live Voice و Live Vision وضعیت‌های مستقل اما سازگار نشان دهند.
- وضعیت UI پس از هر transition از Host/native state خوانده شود، نه فقط از state محلی React.

---

## 5. BUG-005 — توقف کامل Live Vision به‌علت یک خطای موقت IPC فریم

**اولویت:** P1 — زیاد  
**پلتفرم:** Android  
**وضعیت:** [~]  
**ارجاع قبلی:** مورد مستقل جدید

**شواهد سورس:** در `ui/src/platform/android-vision.js` شکست هر فراخوانی `vision.android_frame` وارد `catch` می‌شود و سپس `stopForBackground()` دوربین و Host Vision را متوقف و Eye Mode را غیرفعال می‌کند. بین خطای موقت IPC، timeout، bridge restart و خطای دائمی فریم تفکیک وجود ندارد.

**کار لازم:**
- خطاهای transient و fatal طبقه‌بندی شوند.
- برای timeout یا bridge interruption موقت، retry محدود و قابل لغو انجام شود؛ backlog فریم ساخته نشود و فقط جدیدترین فریم نگه داشته شود.
- خطای permission، camera device، session mismatch یا رد امنیتی باید مسیر توقف امن و قابل مشاهده داشته باشد.
- پس از چند شکست متوالی، Vision با علت دقیق متوقف شود؛ یک خطای منفرد نباید فوراً کل نشست را نابود کند.
- stop کاربر باید retry و frame-in-flight را فوراً لغو کند.

**پذیرش:**
- یک IPC timeout، bridge reconnect و یک frame نامعتبر جداگانه تست شوند.
- خطای موقت باعث stop دائمی نشود؛ خطای fatal باعث ادامهٔ ارسال تصویر نشود.
- هیچ فریم backlog یا فریم قدیمی پس از recovery ارسال نشود.

---

## 6. BUG-006 — صحت وضعیت و تحویل واقعی Live Vision

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android  
**وضعیت:** [~]  
**ارجاع قبلی:** BUG-110 (ادغام بخش Live از BUG-119 و BUG-122)

**رفتار گزارش‌شده:** Eye فعال یا دارای شمارندهٔ فریم است، ولی Gemini تصویر را دریافت/درک نمی‌کند یا آوان به‌اشتباه می‌گوید تصویر را می‌بیند.

**وضعیت پیاده‌سازی:** مسیر telemetry جدیدتر، شمارنده‌های جداگانهٔ queue/write/replace/failure را از transport می‌گیرد و `frames_sent` را به نوشتن موفق روی socket نزدیک‌تر کرده است. بنابراین ادعای قدیمیِ «فقط پذیرش صف شمرده می‌شود» دیگر توصیف دقیقی از سورس فعلی نیست.

**محدودیت باقی‌مانده:** نوشتن موفق WebSocket اثبات دریافت یا فهم تصویر توسط Gemini نیست؛ پروتکل در این مسیر receipt قابل اتکای end-to-end ارائه نمی‌کند.

**کار لازم:**
- stateها به‌صورت صریح بین disabled، starting، streaming، stalled، reconnecting، stopped و error تفکیک شوند.
- سن آخرین فریم، session/run ID، source، queue/write/replace/failure و آخرین خطا با هم سازگار باشند.
- مدل فقط بر اساس شاهد موجود ادعا کند فریم در چه مرحله‌ای است؛ «ارسال‌شده به socket» با «دریافت و تحلیل‌شده توسط Gemini» یکی تلقی نشود.
- فریم stale، توقف capture، قطع/تعویض نشست و frame drop در هر دو سیستم‌عامل پوشش تست بگیرند.
- تست‌های فعلی helper/cache به تست integration با fake Live transport و frame lifecycle گسترش یابند.

**پذیرش:**
- هیچ فریم کهنه یا نشست مرده Active/Seeing گزارش نشود.
- پس از reconnect، اولین فریم تازه به run جدید تعلق داشته باشد.
- Android camera و Windows screen capture هر دو در CI و پذیرش دستگاه واقعی آزمایش شوند.
- نبود receipt از Gemini در UI و پاسخ مدل صریح باقی بماند.

---

## 7. BUG-007 — HTTP 400 / INVALID_ARGUMENT در Chat

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android؛ مسیرهای Chat و screen/tool  
**وضعیت:** [~]  
**ارجاع قبلی:** BUG-121

**وضعیت:** مرتب‌سازی تاریخچه، `thoughtSignature` و سقف `call.id` اصلاح شده‌اند؛ UI مسیر فیلد خراب و شکل درخواست را بدون چاپ متن خصوصی نمایش می‌دهد.

**باقی‌مانده:**
- یک trace واقعی از خطای 400 هنوز برای تعیین فیلد یا محدودیت ردشده لازم است.
- model/route، correlation ID و `fieldViolations` باید redacted ثبت شوند.
- سناریوی سؤال اسم به فارسی/انگلیسی در چت تازه و موجود و مسیر screen تکرار شود.

**معیار بستن:** علت به فیلد یا محدودیت مشخص برسد؛ درخواست معتبر بدون 400 اجرا شود؛ خطا به فیلتر امنیتی یا علت حدسی نسبت داده نشود.

---

## 8. BUG-008 — ذخیره‌نشدن عنوان خودکار گفتگو در دیتابیس

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android  
**وضعیت:** [~]  
**ارجاع قبلی:** BUG-124

**رفتار قطعی در سورس:** وقتی کاربر اولین پیام را می‌فرستد، `ui/src/chat/ChatWorkspace.jsx` گفتگوی تازه را با `chat.create_conversation` و بدون `title` می‌سازد. Host در `rust/aone_host/src/history.rs` عنوان خالی را می‌پذیرد و `rust/aone_host/src/sqlite_store/conversations.rs` همان عنوان خالی را در SQLite ذخیره می‌کند. سپس UI عنوانی کوتاه از متن پیام را فقط در state محلی React قرار می‌دهد؛ مسیر خودکار `chat.update_conversation` وجود ندارد و آن IPC فقط برای تغییرنام دستی و pin استفاده شده است. پس از refresh، بازکردن دوبارهٔ گفتگو یا restart، عنوان محلی از بین می‌رود و UI عنوان جایگزین «گفتگو/Conversation» نشان می‌دهد.

**کار لازم:**
- بعد از ثبت موفق اولین پیام معنادار، عنوان کوتاه موضوعی را از همان متن موجود بساز و از مسیر Host آن را در SQLite ذخیره کن؛ برای این کار درخواست مدل اضافه نفرست.
- عنوان موقت UI فقط تا زمان تأیید Host موقت بماند؛ خطای persist باید قابل retry و قابل مشاهده باشد.
- عنوان دستی را از عنوان خودکار متمایز کن؛ بعد از ویرایش دستی، به‌روزرسانی خودکار نباید آن را overwrite کند.
- اگر پیام اول فقط پیوست یا متن بسیار کوتاه/بی‌معنا بود، fallback پایدار و قابل‌فهم داشته باش؛ عنوان خالی ذخیره نشود.
- عنوان با زبان پیام هماهنگ، کوتاه، بدون newline و محدود به اندازهٔ دیتابیس باشد.

**پذیرش:**
- عنوان پس از ارسال پیام، refresh فهرست، بستن و بازکردن اپ و restart همچنان باقی بماند.
- عنوان موضوعی از متن واقعی همان گفتگو ساخته شود، نه از پاسخ حدسی یا دادهٔ گفتگوی دیگر.
- تغییرنام دستی پایدار بماند و هرگز با عنوان خودکار جایگزین نشود.
- تست UI، IPC/Host و persistence برای پیام فارسی، انگلیسی، پیام کوتاه، پیوست‌محور و شکست ذخیره‌سازی اضافه شوند.

## 9. BUG-009 — کندی، بسته‌شدن درخواست و تشخیص علت بدون شاهد

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android  
**وضعیت:** [~]  
**ارجاع قبلی:** BUG-125

**اصلاح ثبت‌شده:** برای Helium و مدل‌های Flash سطح Effort پیش‌فرض صریح‌تر شده؛ telemetry شامل trace_id، queue_wait، first_token، مدت کل و خطا است و مراحل history/compaction/Emotion/Memory را ثبت می‌کند. Commit اخیر همچنین خطای poll مربوط به گفتگوی Voice بدون پیام را رفع کرده و health check مدل‌های thinking را از timeout شبکه تفکیک می‌کند.

**باقی‌مانده:**
- یک trace واقعی از درخواست کند یا `That request failed and is closed` لازم است تا cancel، timeout، stream، Provider یا race از هم تفکیک شوند.
- خلاصهٔ تشخیصی همان درخواست باید فقط مراحل اجراشده، مدت‌ها، خطا و correlation ID را به مدل بدهد.
- regression برای پرسش‌های «چرا طول کشید؟» و «آیا فیلتر امنیتی فعال شد؟» وقتی telemetry وجود ندارد، اضافه شود.

**قاعده:** فقط مشاهدهٔ ثبت‌شده قطعی گفته شود؛ استنباط برچسب احتمال داشته باشد؛ بدون شاهد، علت نامعلوم اعلام شود.

**معیار بستن:** علت با trace تعیین شود، گلوگاه اثبات‌شده اصلاح شود و مدل علت بی‌شاهد نسازد.

---

## 10. BUG-010 — Memory معنایی در مسیر واقعی Chat/Live متصل نیست و ساخت context اسکن گسترده دارد

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android؛ Chat و Gemini Live  
**وضعیت:** [~]  
**ارجاع قبلی:** BUG-128

**شواهد اجرایی بررسی عمیق:**
- `rust/aone_app/src/memory_emotion/memory.rs` متد `build_context` را با `prompt::build_block` اجرا می‌کند؛ این مسیر retrieval برداری را فراخوانی نمی‌کند.
- متد جداگانهٔ `retrieve_with_embedding` در همان ماژول وجود دارد و از `EmbeddingPurpose::Query` و `retrieve_hybrid` استفاده می‌کند، اما در مسیر تولید context چت فراخوانی نمی‌شود.
- `rust/aone_host/src/bootstrap.rs` سرویس production را با `MemoryEmotionServices::new_with_legacy_files` می‌سازد؛ binding اختیاری embedding را تزریق نمی‌کند. تست‌های embedding در `rust/aone_app/src/memory_emotion.rs` از constructor جداگانهٔ `new_with_legacy_files_and_embedding` استفاده می‌کنند و به‌تنهایی اتصال production را اثبات نمی‌کنند.
- مسیر Chat، `memory.build_context(..., Some(user_text), ...)` را صدا می‌زند، اما در نهایت همان مسیر lexical را اجرا می‌کند. مسیر Live در `bootstrap.rs` از `build_context(..., None, ...)` استفاده می‌کند؛ در نتیجه query موضوعی برای انتخاب خاطرات مرتبط نمی‌دهد.
- `rust/memory_engine/src/prompt/build.rs` برای ساخت prompt تا ۱۰٬۰۰۰ Fact و ۱۰٬۰۰۰ Summary را از Store می‌خواند. بنابراین سقف top-k در retrieval مستقل، full-scan ساخت context را برطرف نکرده است.
- مهلت ۲۵ میلی‌ثانیه‌ای موجود مربوط به flush مشاهده‌هاست، نه کل retrieval و ساخت context؛ برای کل مسیر build_context deadline/cancellation سراسری دیده نمی‌شود.

**کار لازم:**
- مسیر production برای هر شخصیت به embedding provider معتبر و قرارداد model/index version متصل شود؛ نبود، timeout، شکست provider یا ناسازگاری نسخه باید به fallback lexical محدود و قابل ردیابی منتهی شود.
- Chat و Live هر دو query واقعی پیام/گفتار جاری را به retrieval بدهند؛ Live نباید بدون دلیل کل حافظه را به‌عنوان context عمومی وارد کند.
- retrieval معنایی/lexical hybrid به‌صورت candidate-based و top-k در مسیر build context مصرف شود؛ خواندن کل ۱۰٬۰۰۰ رکورد در هر پیام حذف یا به کار نگهداریِ خارج از مسیر latency منتقل شود.
- deadline و cancellation از مرز Chat/Live تا embedding، retrieval، ranking و prompt assembly امتداد یابد؛ provider یا worker کند نباید پاسخ را بی‌نهایت معطل کند.
- facts هویتی، داده‌های زمانی منقضی‌شده و خاطرات نامرتبط از محتوای موضوعی جدا شوند؛ دادهٔ یک شخصیت به شخصیت دیگر نشت نکند.
- benchmark روی ۱هزار، ۱۰هزار و ۱۰۰هزار Fact برای حالت lexical، hybrid، provider unavailable و deadline-expired روی Windows ثبت شود.

**پذیرش:**
- trace یک درخواست واقعی Chat و یک نشست Live نشان دهد هر دو query-aware retrieval را از مسیر production مصرف می‌کنند.
- تست production wiring ثابت کند embedding provider در startup واقعی تزریق شده است؛ تست isolated یک constructor به‌تنهایی کافی نیست.
- با قطع یا timeout سرویس embedding، پاسخ با fallback lexical در deadline باقی بماند.
- هیچ full scan حجیم در مسیر synchronous هر پیام باقی نماند؛ benchmark و بودجهٔ زمانی ثبت شده باشد.
- تست‌های semantic relevance، identity pinning، expiry، isolation، version mismatch، cancellation و 100k-record regression موفق باشند.

## 11. BUG-011 — پذیرش نهایی ناوبری Settings و Back در Android

**اولویت:** P2 — متوسط  
**پلتفرم:** Android  
**وضعیت:** [a] — فقط پذیرش مالک باقی است  
**ارجاع قبلی:** BUG-129

**پیاده‌سازی و CI:** جایگاه Settings، state انتخاب‌شدهٔ آن در صفحات مرتبط و مسیر Back سخت‌افزاری/ژستی اصلاح شده‌اند؛ تست واحد تصمیم Back اضافه شده و Android APK CI روی HEAD مبنا موفق است.

**پذیرش باقی‌مانده روی دستگاه:**
- [ ] در حالت عمودی و افقی، Settings آخرین دکمهٔ نوار پایین باشد و در Memory/Voice حالت انتخاب‌شده داشته باشد.
- [ ] Back سخت‌افزاری/ژستی از Assistant، Keys و سایر زیرصفحه‌ها به فهرست Settings برگردد، نه خروج از اپ.
- [ ] Back از Memory و Voice به ریشهٔ Settings برگردد؛ Back در ریشهٔ Settings رفتار پیش‌فرض خروج برنامه را حفظ کند.
- [ ] Back هنگام بازبودن فهرست گفتگوها فقط Drawer را ببندد.

**معیار بستن:** هر چهار مورد روی دستگاه واقعی تأیید شوند. تا پیش از آن، این مورد فقط پذیرش مالک است و کار کدنویسی جدید برایش ثبت نشده است.
