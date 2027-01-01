# Bugsbunny — Active Defect Ledger

این فایل فقط باگ‌هایی را نگه می‌دارد که هنوز پیاده‌سازی، بررسی فنی یا آزمون لازم دارند. موارد تکمیل‌شده حذف می‌شوند؛ مواردی که فقط پذیرش مالک باقی دارند با وضعیت `[a]` مشخص می‌شوند.

**آخرین بازبینی:** 2027-01-01  
**HEAD مبنای بازبینی مستندات:** 22c4320293f7d59d8cd5a4959984c02615341b15؛ آخرین ثبت همین ledger در `d89c40596a7681d77e3691664d8ae68e86a40abf` انجام شده است.  
**آخرین commit تغییر سورس برنامه:** 1848aa3fae8392bf5cac9660fa1ee2acd018c8a3؛ پس از آن فقط مستندات و workflow موقت تغییر کرده‌اند.  
**CI و شواهد اخیر:** Android APK #186 روی commit سورس بالا موفق شد؛ مراحل UI typecheck/tests، آماده‌سازی Android، Release APK و بررسی package ID و امضای Release همگی موفق‌اند. Gemini Provider Reliability روی commit `83ac77f` در Windows و Ubuntu موفق است. Windows Desktop Installer روی همان commit به‌علت UI typecheck شکست خورد؛ تعریف TypeScript جاافتاده در `1848aa3` اصلاح شد، اما اجرای مجدد Windows پس از آن هنوز مشاهده نشده است. CI برای commit مستندات فعلی اجرا نشده؛ موفقیت CI به معنی پذیرش سخت‌افزار واقعی نیست.

**راهنمای وضعیت:** `[~]` کار فنی/تستی باقی است · `[a]` فقط پذیرش مالک باقی است.  
**اولویت:** P0 بحرانی · P1 زیاد · P2 متوسط. شماره‌های این فایل از ۱ شروع شده‌اند؛ شناسه‌های قبلی در هر مورد برای حفظ ارجاع اسناد دیگر آمده‌اند.

## خلاصه و ترتیب اجرا

| شماره | اولویت | وضعیت | عنوان | پیش‌نیاز |
|---:|---|---|---|---|
| 1 | P0 | [~] | جداسازی هویت محصول AOne از شخصیت Avan | پایهٔ شخصیت |
| 2 | P0 | [~] | پایداری نشست Gemini Live و بازیابی اتصال | پایهٔ Live برای Vision |
| 3 | P0 | [~] | شناسهٔ یکتای هر اجرای Vision و رد فریم‌های قدیمی | پیش‌نیاز امن restart |
| 4 | P0 | [~] | هماهنگی lifecycle دوربین Android با Live | 2 و 3 |
| 5 | P1 | [~] | خطای موقت IPC نباید کل Live Vision را متوقف کند | 3 و 4 |
| 6 | P1 | [~] | صحت وضعیت و تحویل واقعی Live Vision | 2 تا 5 |
| 7 | P1 | [~] | تشخیص قطعی HTTP 400 / INVALID_ARGUMENT | مستقل |
| 8 | P1 | [~] | کیفیت و به‌روزرسانی عنوان خودکار گفتگو | مستقل |
| 9 | P1 | [~] | کندی، بسته‌شدن درخواست و تشخیص علت | مستقل |
| 10 | P1 | [~] | اتصال واقعی Memory معنایی به Chat/Live و حذف full scan | مستقل |
| 12 | P1 | [~] | جلوگیری از موفقیت کاذب پاسخ خالی/ناقص Provider | مستقل |
| 13 | P1 | [~] | گزارش صحیح شکست ذخیرهٔ پاسخ دستیار | مستقل |
| 14 | P1 | [~] | جلوگیری از گم‌شدن turnهای تاریخچهٔ Live | مستقل |
| 15 | P2 | [~] | تفکیک خطای دیتابیس از تاریخچهٔ خالی Live | مستقل |
| 16 | P1 | [~] | اتصال end-to-end کتابخانهٔ Skills به نصب و prompt | یکپارچه‌سازی Runtime |
| 17 | P2 | [~] | قرارداد Thinking Effort برای مدل‌ها و Providerهای پشتیبانی‌شده | مستقل |
| 18 | P2 | [~] | جلوگیری از نمایش ورود Firebase در build بدون تنظیمات | مستقل |

ترتیب ۲ تا ۶ عمدی است: ابتدا نشست Live، سپس هویت مستقل هر اجرای Vision، lifecycle و retry اندروید، و در پایان صحت انتهابه‌انتهای فریم. باگ‌های ۱۲ تا ۱۸ مستقل از زنجیرهٔ Vision هستند و می‌توانند موازی بررسی شوند. منشأ دقیق قطع‌های گزارش‌شده هنوز با trace واقعی دستگاه اثبات نشده؛ موارد زیر رفتارهای کد و شکاف‌های آزمونِ مشاهده‌شده‌اند، نه ادعای علت قطعی شبکه.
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

## 8. BUG-008 — عنوان خودکار فقط بریدۀ اولین پیام است، نه عنوان موضوعی و قابل به‌روزرسانی

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android  
**وضعیت:** [~]  
**ارجاع قبلی:** BUG-124

**اصلاح تشخیص قبلی:** عنوان خودکار واقعاً در SQLite ذخیره می‌شود؛ ادعای ذخیره‌نشدن عنوان درست نبود. در rust/aone_host/src/sqlite_store/messages.rs، داخل تراکنش append_turn برای اولین پیام معنادار کاربر topic_title(text) اجرا و عنوان placeholder ذخیره می‌شود. این رفتار باید حفظ شود.

**نقص باقی‌مانده:** topic_title فقط متن اولین پیام معنادار را به حداکثر ۴۰ نویسه کوتاه می‌کند. عنوان با شکل‌گیری موضوع گفتگو بازبینی نمی‌شود؛ بنابراین پیام اول ممکن است مقدمه یا درخواست کلی باشد و عنوان ضعیف تا پایان بماند. این عنوان موضوعی/هوشمند نیست.

**کار لازم:**
- عنوان اولیهٔ سریع و deterministic فعلی باقی بماند؛ ایجاد گفتگو نباید به درخواست مدل اضافه وابسته شود.
- پس از جمع‌شدن شواهد کافی از چند پیام اول، عنوان کوتاه موضوعی به‌روزرسانی شود؛ استخراج محلی/ساختاریافته در اولویت باشد.
- مشخص شود عنوان خودکار است یا دستی؛ عنوان دستی مالک هرگز overwrite نشود.
- update عنوان اتمیک، conversation-scoped و در restart پایدار بماند.
- سلام، پیام کوتاه، slash command، پیوست‌محور و تغییر موضوع رفتار مشخص داشته باشند.

**پذیرش:**
- عنوان اولیه داخل تراکنش پیام اول پایدار بماند.
- بعد از شکل‌گیری موضوع، عنوان بهتر ذخیره شود و بعد از restart نیز دیده شود.
- عنوان دستی هرگز overwrite نشود.
- تست فارسی/انگلیسی، پیام مبهم، پیوست، چندموضوعی و رقابت update دستی/خودکار اضافه شود.

## 9. BUG-009 — کندی، بسته‌شدن درخواست و تشخیص علت بدون شاهد

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android  
**وضعیت:** [~]  
**ارجاع قبلی:** BUG-125

**اصلاحات ثبت‌شده در سورس:**
- برای درخواست Gemini، مهلت سکوت مدل به ۴۰ ثانیه محدود شده است؛ وقتی کاربر برای همان مدل Effort از نوع HIGH یا XHIGH انتخاب کرده باشد، مهلت کامل درخواست حفظ می‌شود. این محدودیت فقط زمان انتظار برای اولین پاسخ مدل ساکت را کوتاه می‌کند و محدودیت deep thinking را تغییر نمی‌دهد. (`881e4c3`)
- اگر یک مدل timeout شود و route جایگزینِ قابل استفاده وجود داشته باشد، همان مدل در همان نوبت دوباره امتحان نمی‌شود؛ مدل ساکت برای ۱۸۰ ثانیه در cooldown قرار می‌گیرد تا پیام بعدی دوباره روی آن معطل نشود. اگر route جایگزین موجود نباشد، منطق retry معمول حفظ می‌شود. (`83ac77f`)
- تست regression `a_silent_model_is_not_asked_twice_while_another_can_answer` اضافه شده است. هر دو job از workflow مربوط به Gemini Provider Reliability روی Windows و Ubuntu موفق شده‌اند.

**باقی‌مانده:**
- یک trace واقعی از درخواست کند یا `That request failed and is closed` لازم است تا cancel، timeout، stream، Provider یا race از هم تفکیک شوند.
- خلاصهٔ تشخیصی همان درخواست باید فقط مراحل اجراشده، مدت‌ها، خطا و correlation ID را به مدل بدهد.
- regression برای پرسش‌های «چرا طول کشید؟» و «آیا فیلتر امنیتی فعال شد؟» وقتی telemetry وجود ندارد، اضافه شود.
- اثر مهلت ۴۰ ثانیه‌ای بر مدل‌های کند اما سالم و مسیرهای بدون route جایگزین با trace واقعی بررسی شود؛ موفقیت تست Provider به‌تنهایی پذیرش latency روی دستگاه نیست.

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

## 12. BUG-012 — Provider می‌تواند پاسخ خالی یا ناقص را موفق اعلام کند

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android؛ Gemini، OpenAI-compatible و Anthropic  
**وضعیت:** [~]
**برداشته‌شده توسط:** کلاود ۳ (۱ ژانویه ۲۰۲۷)  

**شواهد:**
- rust/aone_providers/src/gemini.rs: read_stream_reader، با وجود اعتبارسنجی STOP، متن خالی و بدون function call را به TurnOutput موفق تبدیل می‌کند.
- rust/aone_providers/src/openai.rs: وجود هر string در finish_reason مقدار finished را true می‌کند؛ length و content_filter از stop موفق جدا نشده‌اند. [DONE] نیز به‌تنهایی finished می‌کند.
- rust/aone_providers/src/anthropic.rs: message_stop پایان را ثبت می‌کند ولی message_delta.stop_reason را بررسی نمی‌کند؛ max_tokens از تکمیل عادی تفکیک نمی‌شود.
- rust/aone_chat/src/gateway.rs و tools.rs خروجی خالی و بدون tool call را می‌توانند Completed کنند؛ rust/aone_host/src/chat/worker.rs آن را ذخیره و request_completed منتشر می‌کند.

**اثر:** پاسخ خالی یا ناقص به‌عنوان جواب موفق ثبت می‌شود و fallback اجرا نمی‌شود.

**کار لازم:** terminal reason هر Provider مطابق پروتکل اعتبارسنجی شود؛ خالی‌بودن هم‌زمان text و calls success نباشد؛ truncation، content filter، cancellation و stream interruption خطای typed داشته باشند. پس از tool side-effect فقط replay امن مجاز باشد.

**پذیرش:** تست fake stream برای Gemini STOP خالی، OpenAI length/content_filter/DONE بدون finish reason و Anthropic max_tokens/message_stop خالی؛ هیچ پاسخ خالی با status=completed ذخیره نشود.

## 13. BUG-013 — شکست ذخیرهٔ پاسخ دستیار پنهان می‌شود و درخواست موفق اعلام می‌شود

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android؛ Chat  
**وضعیت:** [~]
**برداشته‌شده توسط:** کلاود ۳ (۱ ژانویه ۲۰۲۷)  

**شواهد قطعی:** در rust/aone_host/src/chat/worker.rs شاخهٔ Run::Completed شکست store.append_turn برای پیام assistant را فقط به reply_saved=false تبدیل می‌کند. با این حال همان مسیر finish(Status::Completed, request_completed, Outcome::Completed, ...) را اجرا می‌کند و خطای persistence را منتشر نمی‌کند.

**اثر:** متن لحظه‌ای در UI دیده می‌شود، اما بعد از refresh/restart در تاریخچه نیست؛ telemetry هم درخواست را موفق می‌شمارد.

**کار لازم:** model_completed و assistant_persisted جدا ثبت شوند؛ failure با request_id به UI/telemetry برسد؛ retry ذخیره idempotent و بدون پیام تکراری باشد؛ متن پاسخ برای بازیابی امن نگه داشته شود.

**پذیرش:** با تزریق شکست append_turn، ذخیره‌شدن موفق گزارش نشود؛ reconnect وضعیت قابل بازیابی داشته باشد؛ retry یک پیام assistant بیشتر نسازد.

## 14. BUG-014 — صف تاریخچهٔ Gemini Live می‌تواند turnهای صوتی را حذف کند

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android؛ تاریخچه و Memory مکالمهٔ Live  
**وضعیت:** [~]

**شواهد قطعی:** در rust/aone_host/src/bootstrap.rs تابع install_composite_tools یک sync_channel با ظرفیت ۲۵۶ برای turnهای صوتی می‌سازد. callback از try_send استفاده می‌کند؛ صف پر یا receiver قطع‌شده پیام را رد می‌کند و فقط eprintln! باقی می‌ماند. Writer نیز شکست create_conversation یا ChatStore::append را فقط log می‌کند و retry ندارد.

**اثر:** در مکالمهٔ طولانی یا کندی دیسک، transcript صوتی ناقص می‌شود؛ چون Memory از پیام commit‌شده observation می‌گیرد، خاطرهٔ همان turn هم از دست می‌رود.

**کار لازم:** تحویل durable/acknowledged، retry محدود، overflow قابل مشاهده و drain کنترل‌شده هنگام shutdown؛ بدون نگه‌داشتن lock صوتی در انتظار دیسک. شناسهٔ turn برای idempotency استفاده شود.

**پذیرش:** writer کند، صف پر، disk error و shutdown آزمون شوند؛ هیچ turn بدون وضعیت dropped/failed حذف نشود؛ retry پیام تکراری نسازد.

## 15. BUG-015 — خطای دیتابیس تاریخچهٔ Live به فهرست خالی تبدیل می‌شود

**اولویت:** P2 — متوسط  
**پلتفرم:** Windows و Android؛ chat.get_messages برای Voice (Live)  
**وضعیت:** [~]  
**برداشته‌شده توسط:** کلاود ۳ (۱ ژانویه ۲۰۲۷)  
**ارجاع قبلی:** مرتبط با HEALTH-0101

**زمینه:** اصلاح اخیر برای polling پیش از اولین turn، نبود گفتگوی Live را به آرایهٔ خالی تبدیل می‌کند که رفتار درستی است.

**شکاف باقی‌مانده:** در rust/aone_host/src/history.rs هر Err از store.messages یا messages_before برای LIVE_VOICE_CONVERSATION به Vec::new() تبدیل می‌شود؛ نه فقط NotFound، بلکه SQLite I/O، corruption، permission و schema failure نیز پنهان می‌شوند.

**کار لازم:** خطای storage typed شود؛ فقط نبود conversation به لیست خالی تبدیل شود و خطای واقعی با کد و telemetry امن به UI برسد.

**پذیرش:** نبود conversation در شروع Live همچنان بی‌خطا باشد؛ SQLite unavailable/corrupt دیگر success-empty نشود؛ هر دو مسیر before_id و after_id تست شوند.

## 16. BUG-016 — کتابخانهٔ Skills به نصب و prompt واقعی Chat/Live متصل نیست

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android؛ Settings، Host، Chat و Gemini Live  
**وضعیت:** [~]

**شواهد سورس:**
- ui/packages/settings/src/domain-panels.tsx فقط skills.list، skills.is_enabled، skills.set_enabled و skills.uninstall را صدا می‌زند؛ UI مسیر نصب Skill ندارد.
- rust/aone_host/src/skills.rs همین چهار command را register می‌کند؛ skills.install IPC ثبت نشده، با اینکه domain API در rust/aone_app/src/skills.rs قابلیت install دارد.
- rust/aone_app/src/skills_service.rs، SkillsRuntimeService و SkillsHandle::prompt_for را با persistence در skills_enablement.json دارد، اما production bootstrap آن را register/inject نمی‌کند.
- مسیر تولیدی rust/aone_host/src/bootstrap.rs مستقیماً SharedSkillService را می‌سازد؛ Host enablement را در skills_state.json می‌خواند/می‌نویسد.
- call-site تولیدی prompt_for(character) در Chat/Live پیدا نشد؛ Skill فعال به prompt مدل اضافه نمی‌شود.
- docs/SHARED_SKILLS.md نصب ZIP/folder و تزریق Skill به Chat را پشتیبانی‌شده معرفی می‌کند؛ wiring فعلی این را اثبات نمی‌کند.

**اثر:** کاربر می‌تواند Skill از قبل نصب‌شده را toggle کند، اما از Settings نمی‌تواند Skill جدید نصب کند و Skill فعال نیز راهنمایی به Chat/Live نمی‌دهد. همچنین دو مسیر persistence/owner برای enablement وجود دارد.

**کار لازم:** یک lifecycle owner و storage واحد؛ مسیر نصب ZIP/folder از UI تا IPC؛ تزریق prompt_for(character) به Chat و Live با سقف و برچسب untrusted؛ حفظ جداسازی capability و approval؛ اصلاح مستندات.

**پذیرش:** نصب/فعال‌سازی/غیرفعال‌سازی/حذف end-to-end کار کند؛ فقط Skill شخصیت جاری و هنگام ارتباط وارد prompt شود؛ Skill هیچ مجوز ابزاری اضافه نکند؛ restart و migration بی‌اتلاف باشند.

## 17. BUG-017 — Thinking Effort قرارداد عمومی ندارد و به adapterهای غیر Gemini نمی‌رسد

**اولویت:** P2 — متوسط  
**پلتفرم:** Windows و Android؛ انتخاب مدل و routeهای Provider  
**وضعیت:** [~]  
**ارجاع قبلی:** درخواست مالک برای اعمال Effort روی مدل‌های پشتیبانی‌شده، نه فقط Helium

**شواهد:** ui/src/chat/effort-picker.js مدل‌ها را به Gemini رایگان با generateContent محدود می‌کند؛ rust/aone_host/src/model_commands.rs انتخاب را به global Gemini setter می‌فرستد؛ rust/aone_providers/src/gemini.rs فقط generationConfig.thinkingConfig را مصرف می‌کند. ModelRequest در rust/aone_chat/src/gateway.rs فقط minimal_thinking: bool دارد؛ adapterهای OpenAI-compatible و Anthropic پارامتر native متناظر ندارند.

**نقص:** انتخاب Effort، قابلیت مدل و اجرای Provider قرارداد یکپارچه ندارند؛ مدل‌های خارج از فهرست پشتیبانی نمی‌شوند و state انتخابی global باید از race بین درخواست‌های هم‌زمان مصون باشد.

**کار لازم:** effort به‌صورت capability اختیاری هر مدل/Provider تعریف شود؛ فقط پارامتر مستند و مجاز همان adapter ارسال شود؛ انتخاب به route واقعی هر درخواست bind شود؛ پشتیبانی‌نشدن شفاف نمایش داده شود.

**پذیرش:** تست contract برای هر مدل/adapter پشتیبانی‌شده؛ مدل نامناسب پارامتر ناسازگار یا 400 نگیرد؛ تغییر Effort یک درخواست دیگر را تغییر ندهد.

## 18. BUG-018 — ورود Firebase در build بدون تنظیمات همچنان قابل کلیک است

**اولویت:** P2 — متوسط  
**پلتفرم:** Android  
**وضعیت:** [~]
**برداشته‌شده توسط:** کلاود ۳ (۱ ژانویه ۲۰۲۷)  

**شواهد سورس:**
- android/firebase.py::_firebase_values در نبود google-services.json مقادیر خالی برمی‌گرداند؛ android/firebase_test.py عمداً build بدون Firebase را مجاز می‌داند.
- ui/src/pages/SettingsPage.jsx در همهٔ buildهای Android، AndroidFirebaseAccount را mount می‌کند و وضعیت پیکربندی را نمی‌سنجد.
- android/KiraNative.kt::initializeFirebaseAuth با مقادیر خالی بی‌صدا return می‌کند؛ ولی ویجت دکمهٔ Continue with Google را نمایش می‌دهد. کلیک، beginFirebaseGoogleSignIn را اجرا می‌کند و خطای «Firebase Google sign-in is not configured» می‌گیرد.
- firebase.py نبود OAuth web client با client_type=3 را build-time error نمی‌کند؛ Kotlin بعداً به‌خاطر FIREBASE_WEB_CLIENT_ID خالی ورود را رد می‌کند.

**اثر:** در build بدون Firebase، Settings قابلیتی را قابل استفاده جلوه می‌دهد که از ابتدا پیکربندی نشده؛ خطا فقط پس از کلیک معلوم می‌شود.

**کار لازم:** optional بودن Firebase در build/UI صریح شود؛ کنترل ورود در حالت unconfigured قابل کلیک نباشد؛ اگر Firebase فعال اعلام شده، Android client، project/app IDs و OAuth web client پیش از build اعتبارسنجی شوند. هیچ credential یا API key در log/artifact چاپ نشود.

**پذیرش:** build بدون config یا با OAuth ناقص وضعیت «Firebase پیکربندی نشده» بدهد؛ build معتبر ورود و current-user restoration را روی Android تست کند؛ تست Python و UI/native برای unconfigured اضافه شود.

## 19. BUG-019 — دکمهٔ بلندگوی پیام از مسیر TTS مستقل استفاده نمی‌کند

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android؛ Chat و پخش متن پیام  
**وضعیت:** [~]  
**برداشته‌شده توسط:** کلاود (۱ ژانویهٔ ۲۰۲۷)  
**گزارش مالک (۱ ژانویهٔ ۲۰۲۷):** با لمس آیکون بلندگوی پیام، به‌جای خواندن متن پیام خطای `No Voice session is active` نمایش داده می‌شود.

**نقص مورد انتظار:** خواندن یک پیام متنی باید از قابلیت Text-to-Speech مستقل استفاده کند و به فعال بودن نشست Gemini Live/Voice وابسته نباشد. خطای فعلی نشان می‌دهد مسیر دکمه احتمالاً به API یا lifecycle نشست Voice متصل شده یا پیش‌شرط نادرستی دارد؛ ریشهٔ دقیق باید از call path تأیید شود.

**کار لازم:**
- مسیر click بلندگو از UI تا Host و سرویس صوتی ردیابی شود؛ مشخص شود چرا نبود Voice session مانع خواندن متن می‌شود.
- پخش متن پیام از TTS مستقل و lifecycle صحیح آن استفاده کند؛ شروع/پایان خواندن نباید نشست مکالمهٔ زنده را جعل یا الزامی کند.
- توقف، لغو، پخش مجدد و تعویض پیام در حین پخش مدیریت شوند؛ خطای واقعی موتور TTS با پیام قابل فهم نمایش داده شود.
- وضعیت دکمه و منابع صوتی پس از پایان، خطا یا خروج از صفحه آزاد شوند.

**پذیرش:**
- لمس بلندگوی هر پیام در حالی که هیچ Voice/Live session فعالی وجود ندارد، متن همان پیام را بخواند.
- این رفتار در حضور نشست Live نیز بدون تداخل با میکروفون/مکالمه کار کند.
- cancel، پخش مجدد، پیام فارسی و انگلیسی و متن چندخطی تست شوند.
- نبود موتور یا خطای واقعی TTS با علت دقیق گزارش شود، نه خطای «No Voice session is active».

---

## 20. BUG-020 — پاسخ‌های Chat از هویت و دستورالعمل‌های شخصیت Avan پیروی نمی‌کنند

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android؛ Chat و ساخت prompt  
**وضعیت:** [~]  
**برداشته‌شده توسط:** کلاود (۱ ژانویهٔ ۲۰۲۷)  
**گزارش مالک (۱ ژانویهٔ ۲۰۲۷):** پس از پرسش مستقیم دربارهٔ خواندن تنظیمات/دستورالعمل‌ها، Avan پاسخ داده که صرفاً یک دستیار دیجیتال در محیط چت است و به‌جای حفظ هویت و شخصیت تعریف‌شده، آن را انکار کرده است.

**نقص مورد انتظار:** پاسخ نمونه نشان می‌دهد هویت/دستورالعمل‌های شخصیت یا به prompt نهایی نمی‌رسند، یا اولویت و پایداری لازم را ندارند، یا مدل دربارهٔ محتوای تنظیمات ادعای بی‌پشتوانه می‌کند. این گزارش به‌تنهایی علت فنی را اثبات نمی‌کند.

**کار لازم:**
- مسیر واقعی ساخت prompt برای Chat را از تنظیمات ذخیره‌شدهٔ شخصیت تا درخواست نهایی Provider بررسی کن؛ منبع حقیقت، ترتیب پیام‌ها و هر مرحلهٔ truncation/compaction مشخص شود.
- اطمینان حاصل شود هویت و دستورالعمل‌های فعال Avan در تمام turnهای جدید، ادامهٔ گفتگو، تغییر مدل/route و پس از restart حفظ می‌شوند.
- promptهای سیستمی/شخصیتی در برابر متن عادی کاربر و محتوای نقل‌قول‌شده اولویت روشن داشته باشند؛ محتوای نقل‌قول‌شده نباید به‌عنوان دستور جایگزین هویت تلقی شود.
- پاسخ مدل دربارهٔ خواندن فایل یا تنظیمات فقط به شواهدی محدود باشد که واقعاً در context یا ابزار در اختیارش قرار گرفته است؛ ادعای مشاهدهٔ محتوای ناموجود مجاز نباشد.
- تست regression با نمونهٔ گزارش‌شده و پرسش‌های مستقیم دربارهٔ هویت، دستورالعمل‌ها و محدودیت دسترسی اضافه شود.

**پذیرش:**
- در چت تازه و موجود، Avan هویت و شخصیت فعال را حفظ کند و آن را به‌عنوان «صرفاً یک دستیار دیجیتال بدون شخصیت» انکار نکند.
- تغییر مدل، route، restart و compact شدن history باعث حذف دستورالعمل‌های اصلی نشود.
- مدل دربارهٔ تنظیمات/فایل‌هایی که واقعاً به آن ارائه نشده‌اند ادعای خواندن نکند.
- تست‌ها با ورودی فارسی و انگلیسی و متن نقل‌قول‌شده اجرا شوند.

---

## 21. BUG-021 — فاصلهٔ زیاد Composer از کیبورد و رشد ناکافی فیلد چندخطی Chat

**اولویت:** P1 — زیاد  
**پلتفرم:** Android؛ صفحهٔ Chat و کیبورد نرم‌افزاری  
**وضعیت:** [~]  
**برداشته‌شده توسط:** کلاود (۱ ژانویهٔ ۲۰۲۷)  
**گزارش مالک (۱ ژانویهٔ ۲۰۲۷):**
- پس از حذف نوار تب‌ها، جایگاه فیلد چت به پایین منتقل نشده و هنگام باز بودن کیبورد فاصلهٔ زیادی بین Composer و کیبورد باقی می‌ماند.
- با رفتن متن به خط دوم و سوم، ارتفاع فیلد چت به‌اندازهٔ کافی افزایش پیدا نمی‌کند.

**کار لازم:**
- محاسبهٔ bottom inset، ارتفاع IME و فضای اشغال‌شدهٔ layout پس از حذف تب‌ها بررسی شود؛ Composer باید در فاصلهٔ طبیعی و ثابت بالای کیبورد قرار بگیرد و فضای خالی ناشی از layout قدیمی حذف شود.
- رفتار باز/بسته شدن کیبورد، تغییر viewport، navigation و نمایش/پنهان‌شدن عناصر پایین صفحه بدون offset یا padding تکراری اصلاح شود.
- textarea با محتوای واقعی رشد کند و تا **حداقل ۹ خط قابل مشاهده** ارتفاع بگیرد؛ پس از رسیدن به سقف، اسکرول داخلی فیلد فعال شود و کل صفحه پرش نکند.
- هنگام تایپ، paste، درج newline، حذف متن و تغییر اندازهٔ صفحه، scroll position و محل caret حفظ شوند.

**پذیرش:**
- در Android با کیبورد باز، فاصلهٔ Composer تا لبهٔ کیبورد طبیعی باشد و فضای خالی قدیمی باقی نماند.
- با واردکردن متن ۲، ۳ و ۹ خطی، ارتفاع فیلد متناسب رشد کند؛ ۹ خط کامل قابل مشاهده باشد.
- برای متن بیش از ۹ خط، اسکرول داخلی بدون بریدن caret یا پرش layout کار کند.
- حالت کیبورد بسته، landscape، نمایش navigation bar و باز/بسته‌کردن متوالی IME regression نداشته باشند.


---

## 21. BUG-021 — فاصلهٔ زیاد Composer از کیبورد و رشد ناکافی فیلد چندخطی Chat

**اولویت:** P1 — زیاد  
**پلتفرم:** Android؛ صفحهٔ Chat و کیبورد نرم‌افزاری  
**وضعیت:** [~]  
**برداشته‌شده توسط:** کلاود (۱ ژانویهٔ ۲۰۲۷)  
**گزارش مالک (۱ ژانویهٔ ۲۰۲۷):**
- پس از حذف نوار تب‌ها، جایگاه فیلد چت به پایین منتقل نشده و هنگام باز بودن کیبورد فاصلهٔ زیادی بین Composer و کیبورد باقی می‌ماند.
- با رفتن متن به خط دوم و سوم، ارتفاع فیلد چت به‌اندازهٔ کافی افزایش پیدا نمی‌کند.

**کار لازم:**
- محاسبهٔ bottom inset، ارتفاع IME و فضای اشغال‌شدهٔ layout پس از حذف تب‌ها بررسی شود؛ Composer باید در فاصلهٔ طبیعی و ثابت بالای کیبورد قرار بگیرد و فضای خالی ناشی از layout قدیمی حذف شود.
- رفتار باز/بسته شدن کیبورد، تغییر viewport، navigation و نمایش/پنهان‌شدن عناصر پایین صفحه بدون offset یا padding تکراری اصلاح شود.
- textarea با محتوای واقعی رشد کند و تا **حداقل ۹ خط قابل مشاهده** ارتفاع بگیرد؛ پس از رسیدن به سقف، اسکرول داخلی فیلد فعال شود و کل صفحه پرش نکند.
- هنگام تایپ، paste، درج newline، حذف متن و تغییر اندازهٔ صفحه، scroll position و محل caret حفظ شوند.

**پذیرش:**
- در Android با کیبورد باز، فاصلهٔ Composer تا لبهٔ کیبورد طبیعی باشد و فضای خالی قدیمی باقی نماند.
- با واردکردن متن ۲، ۳ و ۹ خطی، ارتفاع فیلد متناسب رشد کند؛ ۹ خط کامل قابل مشاهده باشد.
- برای متن بیش از ۹ خط، اسکرول داخلی بدون بریدن caret یا پرش layout کار کند.
- حالت کیبورد بسته، landscape، نمایش navigation bar و باز/بسته‌کردن متوالی IME regression نداشته باشند.

