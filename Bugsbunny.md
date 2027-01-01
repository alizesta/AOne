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
| 1 | P0 | [~] | یکپارچگی هویت AOne/A1/Avan در Chat و Live | پایهٔ شخصیت |
| 2 | P0 | [~] | پایداری نشست Gemini Live و بازیابی اتصال | پایهٔ Live برای Vision |
| 3 | P0 | [~] | شناسهٔ یکتای هر اجرای Vision و رد فریم‌های قدیمی | پیش‌نیاز امن restart |
| 4 | P0 | [~] | هماهنگی lifecycle دوربین Android با Live | 2 و 3 |
| 5 | P1 | [~] | خطای موقت IPC نباید کل Live Vision را متوقف کند | 3 و 4 |
| 6 | P1 | [~] | صحت وضعیت و تحویل واقعی Live Vision | 2 تا 5 |
| 7 | P1 | [~] | تشخیص قطعی HTTP 400 / INVALID_ARGUMENT | مستقل |
| 8 | P1 | [~] | عنوان موضوعیِ تدریجی با حفظ rename دستی | مستقل |
| 9 | P1 | [~] | کندی، بسته‌شدن درخواست و تشخیص علت | مستقل |
| 10 | P1 | [~] | retrieval کاندیدمحور و embedding محدود در Memory؛ wiring production/Live باقی است | مستقل |
| 12 | P1 | [~] | جلوگیری از موفقیت کاذب پاسخ خالی/ناقص Provider | مستقل |
| 13 | P1 | [~] | گزارش صحیح شکست ذخیرهٔ پاسخ دستیار | مستقل |
| 14 | P1 | [~] | صف بدون drop، retry، idempotency و drain تاریخچهٔ Live | مستقل |
| 15 | P2 | [~] | تفکیک خطای دیتابیس از تاریخچهٔ خالی Live | مستقل |
| 16 | P1 | [~] | اتصال end-to-end کتابخانهٔ Skills به نصب و prompt | یکپارچه‌سازی Runtime |
| 17 | P2 | [ ] | backend آماده؛ گسترش custom provider به Chat نیازمند تصمیم مالک است | مستقل |
| 18 | P2 | [~] | جلوگیری از نمایش ورود Firebase در build بدون تنظیمات | مستقل |
| 22 | P1 | [~] | Android SAF picker، MIME واقعی و basename امن برای پیوست‌ها | مستقل |

ترتیب ۲ تا ۶ عمدی است: ابتدا نشست Live، سپس هویت مستقل هر اجرای Vision، lifecycle و retry اندروید، و در پایان صحت انتهابه‌انتهای فریم. باگ‌های ۱۲ تا ۱۸ مستقل از زنجیرهٔ Vision هستند و می‌توانند موازی بررسی شوند. منشأ دقیق قطع‌های گزارش‌شده هنوز با trace واقعی دستگاه اثبات نشده؛ موارد زیر رفتارهای کد و شکاف‌های آزمونِ مشاهده‌شده‌اند، نه ادعای علت قطعی شبکه.
---

## 1. BUG-001 — یکپارچگی هویت واحد AOne/A1/Avan در Chat و Gemini Live

**اولویت:** P0 — بحرانی  
**پلتفرم:** Windows و Android؛ مسیرهای Chat و Gemini Live  
**وضعیت:** [~]  

**قرارداد هویت:** نام‌های **AOne**، **A1** و **Avan** به یک هویت واحد اشاره می‌کنند. این‌ها محصول‌ها، شخصیت‌ها، نقش‌ها یا personaهای جداگانه نیستند. رابط کاربری، پروفایل ذخیره‌شده، Chat و Live می‌توانند با توجه به زمینه از هر یک از این نام‌ها استفاده کنند، اما نباید آن‌ها را از هم تفکیک یا به هویت‌های متفاوت تبدیل کنند.

**شواهد ریشه‌ای که اصلاح شد:**
- در `rust/aone_host/src/chat.rs`، اگر بازیابی پروفایل شکست می‌خورد یا شناسه پیدا نمی‌شد، `ProfilePrompt` از `unwrap_or_default()` استفاده می‌کرد و prompt canonical پروفایل را از دست می‌داد.
- در `rust/aone_host/src/device.rs`، fallback نشست Gemini Live یک `CharacterProfile` ناقص با `system_prompt` خالی می‌ساخت؛ بنابراین مسیر خطا همان دستور هویت کامل را دریافت نمی‌کرد.
- متن هویت canonical و آزمون آن در `rust/aone_app/src/character_profile_bootstrap.rs` اکنون هر سه نام را صریحاً نام‌های جایگزین یک هویت واحد تعریف می‌کند.

**اصلاح انجام‌شده:**
- پروفایل canonical می‌گوید AOne/A1/Avan یک هویت واحدند و در برابر تبدیل‌شدن به personaهای جداگانه مقاومت می‌کند.
- fallback مسیر Chat هنگام نبود پروفایل، system prompt همان پروفایل canonical را استفاده می‌کند.
- fallback مسیر Gemini Live خود پروفایل canonical را برمی‌گرداند؛ دیگر یک پروفایل محلی ناقص با prompt خالی نمی‌سازد.
- شناسهٔ قدیمی `kira`، کلیدهای پایدار و داده‌های گفتگو/حافظه تغییر یا حذف نشده‌اند؛ migration مخرب لازم نیست.

**پذیرش:**
- prompt پروفایل تازه، پروفایل ذخیره‌شده و fallback هر دو مسیر Chat و Live، AOne/A1/Avan را یک هویت واحد معرفی کند.
- شکست یا نبود پروفایل باعث حذف prompt canonical یا تغییر نام هویت نشود.
- پاسخ فارسی و انگلیسی به پرسش مستقیم دربارهٔ هویت، نام‌های AOne/A1/Avan را طبیعی و سازگار به‌کار ببرد و دربارهٔ AI بودن صادق بماند.
- شناسهٔ `kira` و گفتگوها/حافظهٔ موجود بدون migration مخرب حفظ شوند.
- regression test برای نام‌های هم‌ارز و fallback پروفایل اجرا شود.

## 2. BUG-002 — ناپایداری نشست Gemini Live و بازیابی اتصال

**اولویت:** P0 — بحرانی  
**پلتفرم:** Windows و Android  
**وضعیت:** [~]  
**ارجاع قبلی:** مرتبط با بخش Live از BUG-110 و BUG-125

**رفتار گزارش‌شده:** Live مرتب قطع و دوباره متصل می‌شود؛ شروع، ادامه یا پایان نشست قابل اتکا نیست.

**علت قطعی در کد که اصلاح شد:**
- Settings schema و migration مقدار اصلی `gemini-live-1` را تثبیت کرده بودند، اما `rust/aone_host/src/device.rs::configured_live_model` مقدار خالی را به `gemini-4-live` تبدیل می‌کرد و انتخاب صریح `gemini-live-1` یا `gemini-3.8-live` را نیز بی‌صدا به 4 بازنویسی می‌کرد.
- `rust/aone_host/src/voice_live.rs` هم مدل 4 را primary و زنجیره را 4 → 1 → 3.8 تعریف می‌کرد؛ بنابراین قرارداد Settings و runtime متناقض بودند.
- transport در `rust/aone_voice_live_bridge/src/transport.rs` reconnect، session resumption و fallback را اجرا می‌کند؛ سقف فعلی reconnect برابر پنج تلاش و بودجهٔ کل startup برابر ۷۵ ثانیه است.

**اصلاح انجام‌شده:**
- runtime در نبود مقدار معتبر، `gemini-live-1` را انتخاب می‌کند و مقدار صریح مدل را بدون تبدیل نگه می‌دارد.
- مدل اصلی در Host برابر `gemini-live-1` است؛ fallbackهای startup به‌ترتیب `gemini-4-live` و `gemini-3.8-live` هستند.
- مدل صریح دیگر، از جمله `gemini-4-live` یا `gemini-3.8-live`، بی‌صدا به مدل دیگری تبدیل نمی‌شود و fallback ضمنی دریافت نمی‌کند.
- تست‌های `device.rs` و `voice_live_tests.rs` برای default، ترتیب مدل‌ها، fallback سفارشی و حفظ انتخاب صریح به‌روزرسانی شدند.

**محدودیت شواهد و باقی‌مانده:**
این اصلاح یک ناسازگاری قطعی configuration را رفع می‌کند، اما ثابت نمی‌کند علت قطع‌های گزارش‌شده فقط مدل بوده است. هنوز trace واقعی Android و Windows لازم است تا handshake، setup، resume، quota، شبکه، audio runtime و cancellation از هم تفکیک شوند. رخدادهای startup باید مدل و شمارهٔ slot کلید (بدون secret)، مرحله، مدت، علت و یک شناسهٔ هم‌بستهٔ نشست را ثبت کنند.

**پذیرش:**
- تست‌های fake transport برای قطع قبل/بعد از setup، رد resume، quota، قطع شبکه، stop حین reconnect و پایان سقف retry اجرا شوند.
- پس از reconnect فقط یک نشست فعال بماند و transcript، پاسخ نیمه‌تمام، tool call یا صوت قدیمی به نشست تازه نشت نکند.
- Windows و Android علت پایان نشست را به‌شکل قابل ردیابی گزارش کنند.
- trace واقعی از یک گوشی و یک Windows برای قطع گزارش‌شده بررسی شود؛ تا پیش از آن این مورد باز می‌ماند.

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

## 8. BUG-008 — عنوان موضوعیِ تدریجی با حفظ rename دستی

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android  
**وضعیت:** [~]  
**ارجاع قبلی:** BUG-124

**واقعیت مسیر قبلی:** عنوان خودکار در SQLite ذخیره می‌شد، اما فقط از ۴۰ نویسهٔ اول اولین پیام معنادار ساخته می‌شد و بعداً بهبود نمی‌یافت. rename دستی نیز از طریق `chat.update_conversation` به SQLite می‌رسید.

**اصلاح انجام‌شده:**
- با هر پیام کاربر، یک انتخاب‌گر قطعی و محدود، حداکثر ۸ پیام اول کاربر (هرکدام حداکثر ۵۱۲ نویسه) را بررسی می‌کند و پیام موضوعی‌تر را برای عنوان کوتاه انتخاب می‌کند.
- بررسی داخل تراکنش append و بدون فراخوانی مدل، شبکه یا اسکن کل تاریخچه انجام می‌شود.
- منبع عنوان در metadata داخلی گفتگو ثبت می‌شود: عنوان خودکار قابل refinement است؛ `chat.update_conversation` با تغییر title، مالکیت را `manual` می‌کند و هیچ refinement بعدی آن را بازنویسی نمی‌کند.
- عنوان دستی اولیه‌ای که از قبل وجود دارد و marker ندارد، حفظ می‌شود. عنوان‌های خودکار قدیمی نیز با الگوریتم قبلی شناسایی می‌شوند تا پس از ادامهٔ گفتگو بتوانند به‌روزرسانی شوند.
- metadata معتبر دیگر حفظ می‌شود؛ marker در همان JSON metadata ذخیره می‌شود و به UI افشا نمی‌شود.

**آزمون‌های regression اضافه‌شده:**
- سلام و دستور slash عنوان تولید نکنند؛ عبارت‌های آغازین رایج حذف شوند.
- عنوان خودکار با روشن‌شدن موضوع در پیام‌های بعدی بهتر شود.
- rename دستی پس از پیام‌های جدید ثابت بماند.
- عنوان سفارشی موجود بدون marker دست‌نخورده بماند.

**پذیرش باقی‌مانده:** تست‌های Cargo مربوط به SQLite باید اجرا شوند؛ CI فعلی برای Windows و Android هنوز در صف است. پس از PASS، سناریوی rename و عنوان فارسی/انگلیسی روی هر دو UI نیز باید تأیید شود.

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
## 10. BUG-010 — Memory معنایی در مسیر واقعی Chat/Live و هزینهٔ ساخت context

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android؛ Chat و Gemini Live  
**وضعیت:** [~]  
**ارجاع قبلی:** BUG-128

**شواهد ریشه‌ای:**
- `MemoryHandle::build_context` قبلاً فقط `prompt::build_block` را صدا می‌زد و vector binding را به builder نمی‌داد؛ متد جداگانهٔ `retrieve_with_embedding` در مسیر context تولیدی مصرف نمی‌شد.
- bootstrap تولیدی `MemoryEmotionServices::new_with_legacy_files` را بدون embedding binding می‌ساخت. در کل درخت سورس، implementation واقعی `MemoryEmbeddingPort` برای provider تولیدی وجود ندارد؛ فقط مرز interface و fake provider تست دیده می‌شود.
- Gemini Live فقط هنگام ساخت setup و پیش از دریافت گفتار کاربر، یک memory block بدون query می‌گیرد.
- `prompt/build.rs` پیش از اصلاح، برای هر turn حداکثر ۱۰٬۰۰۰ Fact و ۱۰٬۰۰۰ Summary را از SQLite می‌خواند، حتی وقتی retrieval فقط چند candidate برمی‌گرداند.

**اصلاحات انجام‌شده در این مرحله:**
- prompt query-aware اکنون ابتدا `retrieve_hybrid` را اجرا می‌کند و فقط Factهای candidate را با `facts_by_ids` از SQLite بارگذاری می‌کند؛ رکورد کامل شامل تاریخ اعتبار، وضعیت، tier، منبع و زنجیرهٔ supersedes حفظ می‌شود.
- ساخت prompt بدون query نیز پنجرهٔ bounded از Factهای اخیر می‌خواند و حداکثر سه Fact هویتی pinned را جداگانه حفظ می‌کند؛ full scan ده‌هزار‌تایی حذف شده است.
- بارگذاری Summary از ۱۰٬۰۰۰ به ۶۴ رکورد محدود شده است؛ query و rank فقط روی همین پنجرهٔ محدود انجام می‌شود.
- `MemoryHandle::build_context` اکنون در صورت وجود embedding binding معتبر، query embedding را با deadline مستقل ۲۵ms می‌گیرد و model tag، index version و flat-index cap همان binding را به `build_block_hybrid` می‌دهد. نبود provider، خطای embed، پاسخ ناقص یا deadline expiry به retrieval lexical محدود fallback می‌کند.
- آزمون `memory_embedding_provider_indexes_and_query_failure_falls_back_to_lexical` اکنون prompt production را هم از مسیر hybrid و هم از مسیر timeout/fallback بررسی می‌کند.

**باقی‌ماندهٔ بحرانی:**
- هنوز هیچ adapter واقعی برای provider embedding در سورس نیست و bootstrap production binding نمی‌سازد؛ بنابراین مسیر فعلی در production همچنان lexical است تا provider معتبر و تنظیمات/credential آن اضافه و تزریق شوند. Fake تست جای provider واقعی نیست.
- Live query-less می‌ماند؛ API فعلی `LiveMemoryProvider` هنگام ایجاد session یک رشتهٔ ثابت می‌دهد و query گفتار جاری را دریافت نمی‌کند. برای retrieval موضوعی در طول Live، باید قرارداد تازه‌ای برای به‌روزرسانی امن memory با query هر turn طراحی و در Android/Windows یکسان اجرا شود.
- deadline/cancellation فعلی ۲۵ms فقط فراخوانی embedding query را محدود می‌کند؛ deadline سراسریِ SQL retrieval، ranking، summary و prompt assembly از مرز Chat/Live تا انتها هنوز اثبات یا اضافه نشده است.
- benchmark قابل تکرار ۱k/۱۰k/۱۰۰k Fact و تست isolation/version mismatch/expiry/cancellation در مسیر production باقی است.

**پذیرش:**
- adapter واقعی و binding نسخه‌دار از bootstrap production به Memory تزریق شود؛ failure/timeout باید در deadline به lexical fallback منتهی شود.
- Chat از متن همان پیام برای retrieval استفاده کند و Live در هر turn گفتار، query مرتبط داشته باشد، بدون اینکه Memory نامرتبط یا اطلاعات شخصیت دیگر وارد prompt شود.
- هیچ query prompt یا Live startup، corpus کامل Fact/Summary را scan نکند.
- deadline و cancellation کل مسیر و benchmark ۱k/۱۰k/۱۰۰k ثبت شوند.
- تست‌های semantic relevance، identity pinning، expiry، version mismatch، provider unavailable، cancellation و isolation روی مسیر production اجرا شوند.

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

## 14. BUG-014 — جلوگیری از گم‌شدن turnهای تاریخچهٔ Live

**اولویت:** P1 — زیاد  
**پلتفرم:** Windows و Android؛ تاریخچه و Memory مکالمهٔ Live  
**وضعیت:** [~]

**واقعیت قبلی:** `install_composite_tools` از `sync_channel(256)` و `try_send` استفاده می‌کرد؛ صف پر یا receiver قطع‌شده turn را دور می‌انداخت. Writer هم روی خطای `create_conversation` یا `ChatStore::append` فقط log می‌کرد و retry نداشت.

**اصلاحات انجام‌شده:**
- transcript eventهای Gemini Live اکنون `turn_id` پایدار و یکتا دارند و ID مشترک user/assistant در همان turn است.
- `TurnRecorder` این شناسه را تا Host writer عبور می‌دهد؛ event بدون شناسه ثبت نمی‌شود.
- صف محدود و قابل‌پرشدن با `mpsc::channel` جایگزین شد؛ enqueue دیگر به علت ظرفیت صف turn را drop نمی‌کند و منتظر نوشتن دیسک هم نمی‌ماند.
- Writer برای ایجاد conversation و ذخیرهٔ transcript تا پنج بار با backoff محدود retry می‌کند. شکست نهایی با `live_history.persist_turn` و trace ID همان turn به‌صورت وضعیت `failed` ثبت می‌شود.
- `ChatStore::append_turn` اکنون برای همان character، conversation، role و turn ID idempotent است؛ تکرار تحویل، ردیف تکراری نمی‌سازد و user/assistant می‌توانند ID مشترک turn داشته باشند.
- Writer در مالکیت Host نگهداری می‌شود؛ پس از خاموشی Runtime و آزادشدن sender، drop کنترل‌شده صف باقی‌مانده را drain و thread را join می‌کند.
- تست regression برای append تکراری، retry خطای موقت و drain هنگام shutdown افزوده شده است.

**محدودیت باقی‌مانده:**
این queue درون‌حافظه‌ای است. اگر خود فرایند پس از enqueue و پیش از commit SQLite crash کند یا برق قطع شود، رکورد صف به‌تنهایی durable نیست و پس از restart قابل replay نیست. برای تضمین crash-durable، هنوز outbox/spool پایدار روی دیسک با replay و acknowledgement لازم است. در صورت شکست دائمی پس از پنج retry، وضعیت failed با trace ID ثبت می‌شود و turn بی‌صدا حذف نمی‌شود.

**پذیرش باقی‌مانده:** اجرای تست‌های Rust/CI روی Windows و Android؛ آزمون کندی writer، disk full/permission/corruption، crash قبل از commit، replay و بررسی Memory observation پس از retry. تا اضافه‌شدن outbox پایدار و آزمون crash، این مورد باز می‌ماند.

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

## 17. BUG-017 — قرارداد عمومی Thinking Effort و اتصال به مدل/Provider

**اولویت:** P2 — متوسط  
**پلتفرم:** Windows و Android؛ انتخاب مدل و routeهای Provider  
**وضعیت:** [ ] — پیاده‌سازی backend تکمیل؛ گسترش به custom providerهای Chat مسدود به تصمیم مالک  
**ارجاع قبلی:** درخواست مالک برای اعمال Effort روی مدل‌های پشتیبانی‌شده، نه فقط Helium

**اصلاحات انجام‌شده:**
- `ThinkingEffort` نوع‌دار با سطوح Minimal/Low/Medium/High/XHigh به Route و ModelRequest اضافه شد.
- Gateway Effort را فقط از Route همان درخواست منتقل می‌کند؛ state سراسری و Mutex قبلی حذف و تست جداسازی درخواست‌ها اضافه شد.
- Host انتخاب Effort را از catalog به مدل دقیق route متصل می‌کند.
- Gemini، OpenAI و Anthropic هرکدام whitelist مدل/level مستقل دارند؛ پارامتر native فقط برای endpoint/model پشتیبانی‌شده ارسال می‌شود. OpenAI-compatible proxyها پارامتر اختصاصی OpenAI نمی‌گیرند.
- Minimal در مدل Gemini که پشتیبانی نمی‌کند به پایین‌ترین level مجاز تبدیل می‌شود؛ rolling aliasهایی که باید default provider را حفظ کنند، پارامتر صریح نمی‌گیرند.
- UI picker برای مدل‌های Gemini با backend هم‌تراز شد؛ aliasهای default-only کنترل بی‌اثر نشان نمی‌دهند.

**شواهد آزمون:**
- UI workflow: ۲۲۰ تست JavaScript موفق، typecheck، bridge contract و production build موفق روی commit `2a00ecd6b14734f170ef1f761a79ed6be95509f4`.
- Gemini Provider Reliability: تست‌های Provider/Gateway روی Ubuntu و Windows موفق روی commit `6b63dcff5919e59c0273e96c2252fafbbe1acb55`.
- Android Release APK روی commit `45369e5f8f3b8ab56f8fc874f4065b6a1eeec6c7` ساخته و package ID/certificate بررسی شد.
- Windows integration چند fixture و قرارداد IPC را آشکار کرد که اصلاح شده‌اند؛ اجرای نهایی روی HEAD جدید هنوز در جریان است.

**باقی‌مانده و تصمیم لازم:**
- Chat planner فعلی به‌صورت fail-closed فقط routeهای Google را برای نقش `surface` مجاز می‌کند.
- بازکردن routeهای OpenAI/Anthropic در Chat، متن گفتگو و پیوست‌های کاربر را به سرویس‌دهندهٔ خارجی دیگری می‌فرستد؛ این یک تغییر سیاست حریم خصوصی/شبکه است و بدون تصمیم صریح مالک نباید allowlist را گسترش داد.
- تا زمان تصمیم مالک، adapterهای OpenAI/Anthropic در سطح backend قرارداد و تست دارند، اما از مسیر عادی Chat UI قابل انتخاب نیستند. مدل‌های Gemini فعلی در UI به‌درستی Effort می‌گیرند.

**پذیرش برای بستن کامل:**
- مالک مشخص کند آیا custom providerهای از قبل پیکربندی‌شده مجازند متن Chat را دریافت کنند یا خیر.
- در صورت اجازه، planner، capability contract و UI picker با opt-in روشن و تست رضایت/شبکه گسترش یابد؛ در صورت عدم اجازه، محدودهٔ نهایی به routeهای Google محدود و همین سیاست مستند بماند.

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



## 22. BUG-022 — ردشدن PNG هنگام پیوست Android و افشای path محلی در خطا

**اولویت:** P1 — زیاد  
**پلتفرم:** Android و Desktop؛ انتخاب و ارسال فایل در Chat  
**وضعیت:** [~] — برداشته‌شده توسط ChatGPT (۱ ژانویهٔ ۲۰۲۷)

**گزارش مالک:** انتخاب PNG از `/storage/emulated/0/Pictures/` به `Unsupported file type: %2Fstorage%2F...` منتهی می‌شد.

**علت ریشه‌ای تأییدشده در سورس:**
- `ui/src/platform/native-platform.js::isSupportedAttachment` پسوندهایی مثل `.png` را با allowlistای مقایسه می‌کرد که برای تصاویر MIMEهایی مثل `image/png` دارد؛ در نتیجه فرمت‌های تصویری مجاز رد می‌شدند.
- `fileNameFromPath` مسیر percent-encoded را decode نمی‌کرد و کل path به‌عنوان نام فایل/پیام خطا ظاهر می‌شد.
- Tauri path dialog دسکتاپ برای Android مناسب نبود؛ Android به URIهای scoped از نوع `content://` احتیاج دارد و نباید این URI را به مسیر filesystem فرضی تبدیل کند.

**اصلاحات انجام‌شده:**
- helper مستقل `ui/src/chat/attachment-file.js` نام مسیر، URIهای `file://`/`content://`، basename، پسوند و MIME را normalize می‌کند؛ فقط آخرین segment و دقیقاً یک بار decode می‌شود.
- تطبیق accept، هم extension و هم MIME معادل را می‌پذیرد؛ allowlist همچنان محدود است و فایل ناشناخته به‌صورت عمومی مجاز نشده است.
- روی Desktop مسیر Tauri و `fs.stat/readFile` حفظ شده، اما نام نمایشی sanitize می‌شود و native File با MIME متناسب ساخته می‌شود.
- روی Android، کلیک ورودی فایل به Native Bridge می‌رسد؛ `KiraNative.kt` از `ACTION_OPEN_DOCUMENT` و `ContentResolver` برای خواندن URI واقعی استفاده می‌کند. نام با `OpenableColumns.DISPLAY_NAME` و MIME با `ContentResolver.getType` گرفته می‌شود؛ fallback MIME فقط برای پسوندهای تصویری شناخته‌شده است.
- Android انتخاب چندفایلی را با سقف ۵ فایل، سقف مجموع ۳ MiB، سقف تصویر ۳ MiB و سقف فایل دیگر ۲ MiB محدود می‌کند. URI خام به UI داده نمی‌شود؛ metadata شامل شناسه، نام، MIME و اندازه با Base64 UTF-8 امن به WebView فرستاده می‌شود. bytes در Native نگه‌داری می‌شوند و UI آن‌ها را با chunkهای ۴۸ KiB از `readPickedFile` می‌خواند؛ `releasePickedFile` و `Activity.onDestroy` حافظهٔ موقت را آزاد می‌کنند.
- UI payload را به Fileهای واقعی تبدیل می‌کند و از همان `addFiles`، preview، محدودیت‌ها و IPC مشترک Chat عبور می‌دهد؛ fallback رویداد `aone-native-files-ready` نیز برای WebViewهایی که DragEvent/DataTransfer ندارند مصرف‌کننده دارد.
- پیام‌های خطای native، FileReader و محدودیت اندازه فقط basename را نشان می‌دهند، نه path داخلی.

**Regression tests اضافه‌شده:**
- مسیر percent-encoded، file URI، content URI، فاصله، backslash و نام فارسی.
- decode ناقص/percent literal بدون crash یا double-decode.
- mapping پسوندهای PNG/JPEG/GIF/WebP به MIME واقعی.
- تطبیق allowlist MIME/extension و رد BMP/extension ناشناخته.
- عدم نمایش path مطلق در native error و انتخاب مسیر picker Android در برابر Desktop.

**شواهد آزمون فعلی:**
- UI checks روی HEAD `fdcbd6e69e85bdcfdf0f12f6073eb9733d92f6db` موفق شد؛ bridge contract، typecheck، UI tests از جمله chunk read/release و production build pass شدند.
- Android APK روی HEAD `fdcbd6e69e85bdcfdf0f12f6073eb9733d92f6db` وارد مرحلهٔ Build Release APK شده؛ نتیجهٔ Kotlin/Gradle، package ID و گواهی Release هنوز دریافت نشده است.
- آزمون واقعی روی دستگاه Android نیز باقی است.

**پذیرش باقی‌مانده:**
- Android APK از HEAD نهایی بدون خطای Kotlin/Gradle ساخته شود.
- روی دستگاه واقعی، انتخاب PNG از Pictures، JPEG، WebP و فایل متنی مجاز از SAF اجرا شود؛ bytes به Host برسد و preview/ارسال Chat انجام شود.
- لغو picker، انتخاب بیش از ۵ فایل، فایل بزرگ، URI با نام غیرلاتین و provider فاقد display name به‌درستی مدیریت شوند.
- فایل غیرمجاز همچنان رد شود و هیچ URI/path محلی در UI یا log افشا نشود.

