> پیش از هر تغییر، [AGENTS.md](AGENTS.md) را بخوانید.

# AOne — Active Tracker

این فایل تنها صف کارهای فعال است. فقط کارهای باز، در حال انجام یا نیازمند پذیرش را نگه دارید و کارهای بسته، تکراری یا خارج از دامنه را برنگردانید. باگ‌های [Bugsbunny.md](Bugsbunny.md) را اینجا تکرار نکنید.

**آخرین بازبینی:** 2026-12-31 (تغییرات Android build/input)  
**شاخه:** `new-main`  
**HEAD مبنا:** `be3b51496274` — تغییر سورس `85af39537253`؛ UI checks #509 موفق؛ Android APK #78 در حال اجرا.

## وضعیت‌ها

`[ ]` باز · `[~]` نیازمند پیاده‌سازی/بررسی/تست ایجنت · `[a]` بررسی و تست ایجنت کامل، فقط پذیرش مالک باقی · `[x]` تست مرتبط اجرا و معیار پذیرش تکمیل شده

عددهای «پذیرش» شماره‌ی مراحل [LOCAL_TESTER.md](LOCAL_TESTER.md) هستند.

## P0 — معماری

- [~] **ANDROID-TOOLCHAIN — ادامهٔ به‌روزرسانی پیش‌نیازهای نیمه‌کارهٔ ChatGPT (کلاود ۴، درخواست مالک ۳۱ دسامبر).** APK #169 چون Kotlin قدیمی AGP در buildSrc بر 2.5.0 می‌چربید شکست خورد؛ gradle_toolchain.py حالا Kotlin را در buildSrc هم پین می‌کند. تا سبز شدن Android APK.
- [~] **ANDROID-PACKAGE-ID — تغییر شناسهٔ اپ Android به `com.AOne.app` در Tauri، Kotlin، Firebase validation، تست‌ها و workflow. برداشته‌شده توسط: ChatGPT، به درخواست مالک ۳۱ دسامبر.** معیار: تمام مسیرهای build و Firebase از شناسهٔ واحد استفاده کنند؛ تست‌های Android و APK package verification موفق شوند؛ شناسهٔ دسکتاپ بدون تغییر بماند.

- [a] **OPT-040 — بازبینی مستقل معماری.** انجام شد (`docs/OPT-040_ARCHITECTURE_REVIEW_2026-12-20.md`؛ نتیجه: NOT CERTIFIED، ۶٫۷ از ۱۰). ریسک‌های باز: استثناهای لایه‌ای OPT-022/023 در `scripts/dependency_rules.json` و بزرگی `bootstrap.rs` (OPT-077، به تعویق مالک). باقی‌مانده: پذیرش مالک و تأیید نهایی مستقل.
- [~] **ANDROID-MERGE — ادغام کامل Android در همین مخزن و روی `new-main` (بدون branch، بدون sync). برداشته‌شده توسط: کلاود ۴ (ادامهٔ کار کلاود چت، به درخواست مالک).** مرحلهٔ ۱ انجام شده: `tauri-ipc.js` همسان‌سازی شده؛ تست گزارش‌شدهٔ Bridge برابر ۷/۷ است. مرحلهٔ تطبیق دو رپو انجام شد: در snapshot بررسی‌شده، ۷۵۵ فایل مشترک یکسان، ۱۲ فایل مشترک متفاوت، ۲۲ فایل Android-only خارج از `legacy-android/` و ۹۶ فایل در `legacy-android/` شناسایی شدند. **هیچ‌یک از این شمارش‌ها به‌تنهایی به معنی ادغام یا تست موفق نیست.**
  - [ ] **M1 — تثبیت مبنا و inventory:** پیش از هر تغییر، HEAD هر دو رپو و فایل‌های هدف را دوباره بخوان؛ اختلاف‌های snapshot را با آخرین commitها تطبیق بده؛ فهرست کامل Android-only، PC-only و مشترکِ متفاوت را در همین تسک نگه دار؛ تغییرات هم‌زمان را حفظ کن.
  - [x] **M2 — ادغام سه‌طرفهٔ کد مشترک:** مبنا = آخرین PC روی `AOne/new-main`، تغییر Android = آخرین `AOne-Android/main`، پایهٔ مشترک = آخرین commit مشترک واقعی (نه حدس از hash فایل). برای هر فایل، diff سه‌طرفه و call-siteها را بررسی کن؛ هیچ نسخه‌ای را کورکورانه overwrite نکن. فایل‌های اولویت‌دار: `rust/aone_host/src/device.rs`، `vision_live.rs`، `vision_runtime.rs`، `provider_test.rs`، `ui/packages/settings/src/KeysPanel.tsx`، `ui/src/bridge/call.test.js`، `ui/src/android.css`، `ui/src/platform/android-live.js` و `android-shell.js`. **انجام شد (Claude 1 و کلاود ۳):** UI در `3070628` و `6ec114f` ادغام شد؛ مقایسه با `AOne-Android/main=8769ad6` نشان داد بقیهٔ فایل‌های مشترک متفاوت برابر نسخه‌های قدیمی‌تر PC هستند یا تغییرشان قبلاً منتقل شده است (`221c2de`، `c7e5550`). روی `6ec114f`: تست JS برابر ۲۰۰/۲۰۰، تست Python برابر ۶/۶ و Android APK run 33 موفق.
  - [x] **M3 — حفظ قابلیت‌های هر دو پلتفرم:** قابلیت دیکتهٔ PC در `device.rs` حذف نشود؛ سیاست جلوگیری از fallback ناخواستهٔ صوتی Android نیز حفظ شود. مسیر Screen Capture دسکتاپ و مسیر camera-frame اندروید در Vision با `cfg(target_os = "android")`/مرزبندی پلتفرمی روشن جدا شوند؛ کد دوربین روی Desktop اجرا یا لینک نشود. پیام‌های خطای provider برای Windows و secure store عمومی، مستقل و درست باقی بمانند. تأیید واقعی ذخیرهٔ کلیدها در Settings و تست‌های اضافهٔ Bridge اندروید حفظ شوند. **بررسی و انجام شد (کلاود ۳)، بدون تغییر کد:** دیکتهٔ PC باقی است و fallback آفلاین لایو در هر دو پلتفرم خاموش است؛ مسیر دوربین با `target_os = "android"` جداست (`cfg!` در منطق و `#[cfg]` روی IPC `vision.android_frame`)؛ پیام‌های provider جدا برای Windows و سایر پلتفرم‌ها هستند؛ `KeysPanel.tsx` و `call.test.js` با نسخهٔ Android برابرند. کد Rust: Windows Desktop run 2253 (`5010a90`) و Android run 33 (`6ec114f`) موفق. رفتار روی دستگاه در M9 می‌ماند.
  - [x] **M4 — انتقال اجزای Android-only:** کدهای فعال لازم از `android/` (از جمله `lib.rs`، `KiraNative.kt`، `prepare.py`، `native.py`، `android-speech.js`، `android-vision.js`، استایل/اسکریپت‌های UX، scroll-anchor و signing) به ساختار نهایی همین مخزن منتقل و مسیرهای build/import/asset/permission اصلاح شوند. `legacy-android/` جداگانه از نظر مصرف واقعی و وابستگی بررسی شود؛ فقط در صورت اثبات نیاز منتقل شود، نه به‌صورت کورکورانه. **انجام شد (کلاود ۳):** ماژول‌های UI در `ui/src/platform/` فعال‌اند و پنج کپی قدیمی و بی‌استفاده در `android/` پاک شدند؛ منابع Native و ساخت (`lib.rs`، `keystore.rs`، `KiraNative.kt`، `prepare.py`، `native.py`، `signing.py`) در `android/` می‌مانند و وصله‌هایشان موضوع M5 است. `legacy-android/` در این مخزن وجود ندارد. Android run 38 روی `fcea5e7` موفق.
  - [ ] **M5 — حذف وصله‌های شکننده و قرارداد IPC:** وصله‌های متنی `android/prepare.py` و overlayها با پیاده‌سازی پایدار و قابل‌تکرار جایگزین شوند؛ تمام فرمان‌های Native که UI اندروید صدا می‌زند با registry/قرارداد versioned bridge و handlerهای Rust تطبیق داده شوند؛ ورودی، خروجی، خطا، permission، lifecycle و رفتار در حالت نبود قابلیت بررسی شود. تست contract برای فرمان‌های Android اضافه شود.
  - [x] **M6 — خطای فعلی Build:** رفع شد. منطق حفظ موقعیت پیام اندروید به `VirtualMessageList` منتقل شد و import واقعی `useLayoutEffect` اضافه شد؛ وصلهٔ متنی `prepare.py` برای این فایل حذف شد. UI typecheck و production build روی CI موفق‌اند (commit `5dd57701cf757ca19d63d76b8d1b2308f3dcb708`).
  - [x] **M7 — Workflow واحد Android در AOne:** workflow ساخت APK را از `AOne-Android` با مسیرها و ساختار monorepo تطبیق بده و به `AOne` منتقل/بازطراحی کن؛ build و تست‌های لازم Android را اجرا کند؛ package ID برابر `com.AOne.app`، versionCode افزایشی، alias و fingerprint گواهی و Release signing را کنترل کند. نام Secret/Variableهای `AVAN_RELEASE_*` حفظ شوند؛ مقدارشان هرگز خوانده/چاپ/commit نشود. workflowهای Windows و release آن بدون تغییر رفتار باقی بمانند. **تکمیل و امضا (کلاود ۳، ۳۱ دسامبر):** `android.yml` همهٔ این موارد را دارد و versionCode در `android/native.py` افزایشی است؛ Android run 76 موفق.
  - [ ] **M8 — بازنشستگی Sync:** فقط پس از اثبات build و تست مستقل Android از سورس داخل `AOne`، workflowها و تنظیمات Sync را از مخزن Android بازنشسته کن؛ قبل از آن هیچ workflow فعالی را حذف نکن. `tauri-ipc.js` نیز از excludeهای Sync خارج شود و وابستگی نهایی به Sync صفر باشد.
  - [ ] **M9 — تست و پذیرش:** تست‌های Rust و format، تست‌های Python signing/prepare، تست‌های JS و typecheck، تست‌های bridge/IPC، Android Gradle/Tauri build و بررسی APK (package/version/signature SHA-256) را اجرا کن. Windows target/build و تست‌های مرتبط PC را نیز برای جلوگیری از regression بررسی کن. رفتار camera/voice/keys و نصب upgrade با دادهٔ موجود را جداگانه ارزیابی کن؛ تست دستگاه واقعی را بدون اجرا Pass نزن.
  - [ ] **M10 — پاک‌سازی و نهایی‌سازی:** مستندات و `PROJECT_TRACKER.md` را با معماری تک‌مخزنی به‌روز کن؛ اشاره‌های منسوخ به Kira-Android/upstream/exclude/sync را در محدودهٔ مرتبط اصلاح کن؛ فقط پس از شواهد واقعی، تسک را ببند. همهٔ commitهای کد و tracker مستقیماً روی `new-main` باشند؛ branch جدید نساز.
  - **معیار پایان:** سورس Android و PC در یک HEAD از `AOne/new-main`؛ بدون workflow یا وابستگی Sync؛ build/test قابل‌تکرار Android و Windows؛ قرارداد IPC کامل؛ قابلیت‌های هر دو پلتفرم حفظ‌شده؛ APK با `com.AOne.app` و گواهی Release مورد انتظار؛ هیچ Secret افشا نشده و هیچ regression شناخته‌شدهٔ حل‌نشده باقی نمانده باشد.
  - **Snapshot مقایسه:** `AOne/new-main=0cf866a36710c2aaeb01f78451b64ad5600d6234`؛ `AOne-Android/main=8769ad66a75a5b7027f20ebc815d3a1853af319d`. این hashها فقط مبنای مقایسه‌اند و قبل از اجرای هر مرحله باید HEAD تازه بررسی شود.

- [a] **ANDROID-UX — بستن منوی گفتگوها با سوایپ و حذف تب شورتکات در اندروید (کلاود ۳).** انجام شد؛ با لمس شبیه‌سازی‌شده در Chromium و تست JS برابر ۲۰۰/۲۰۰ بررسی شد. فقط پذیرش مالک روی گوشی باقی است.
- [~] **ANDROID-BUILD-INPUT — شمارهٔ بیلد در About و رفتار Enter کادر Chat.** درخواست مالک ۳۱ دسامبر؛ پیاده‌سازی در سورس `85af39537253` و مستندات ثبت شد. UI checks #509 موفق؛ Android APK #78 هنوز در حال کامپایل است. معیار پذیرش: عدد Run در Settings → Help & About → Updates دیده شود؛ Enter فقط خط جدید بسازد و ارسال با دکمه انجام شود؛ تست نهایی روی گوشی مالک باقی است.
- [a] **ANDROID-UI — روونی و هم‌ترازی صفحهٔ گفت‌وگوی اندروید (کلاود ۴).** لنز SVG لیکوئید روی گوشی خاموش شد، سوایپ دنبال انگشت می‌رود و صفحه و کشوی گفتگوها با انیمیشن عوض می‌شوند، ردیف حالت/آماده/جست‌وجو و دکمه‌های کادر پیام هم‌تراز شدند. در Chromium با حالت گوشی تست شد؛ روی گوشی واقعی تأیید نشده. قدم بعد: صفحه‌به‌صفحه (تنظیمات، کتابخانه، کشو). ۳۱ دسامبر: «Default» به فهرست Effort برگشت (و دیگر خودکار به Medium برنمی‌گردد) و ورک‌فلوی موقت tmp-android-ux.yml حذف شد. صبح ۳۱ دسامبر (درخواست مالک): در تم روشن اندروید طلایی فقط برای چیزهای انتخاب‌شده است؛ بقیهٔ طلایی‌ها هنگام بیلد با ui/android-palette.postcss.js خنثی می‌شوند و انتخاب‌ها در android-light.css طلایی‌اند. منوی تنظیمات ردیف هایلایت ندارد؛ هلیوم در مدل‌های اصلی و هیدروژن در More models است.
- [~] **LIVE-3 و ANDROID-PRIVACY — سه حالت Live (صفحه، دوربین، هر دو) در ویندوز و اندروید، رفع Live Vision دوربین اندروید، و بخش Privacy زیر Skills با کلیدهای دسترسی (درخواست مالک ۳۱ دسامبر). برداشته‌شده توسط: کلاود ۲ (به درخواست مالک، چون کلاود ۴ لیمیت خورد).** ایجنت دیگری روی این‌ها کار نکند.

## P1 — Desktop (باگ مرتبط: BUG-110)

- [~] **OPT-055/056/057/061/072 — اشاره‌گر و Fast Path.** محافظ takeover، Fast Path فارسی/انگلیسی و کلیک UIA (`click_target`) پیاده‌اند. باقی‌مانده: کلیک شماره‌دار داخل `desktop_task` (`computer_agent.rs::press`) هنوز موس را جابه‌جا می‌کند. بنچمارک: OPT-053. پذیرش: 7.8، 7.9.

## P1 — Provider، Memory و امنیت

- [~] **OPT-085 — حافظه‌ی عامل‌محور.** Fact/Summary/Moment با انقضا، جدول‌های Habit و Voice Sample، خلاصه‌سازی و backfill محدود، یادداشت هر بازی و جداسازی شخصیت موجود است. باقی‌مانده: Event/Moment ساختاریافته از Vision/Game (خلاصه‌ی معنایی، زمان، منبع، confidence؛ بدون ذخیره‌ی فریم؛ idempotent و قابل اصلاح/فراموشی). ذخیره و بازیابی: BUG-120؛ بازیابی معنایی: BUG-128. پذیرش: 8.2، 8.6.
- [~] **OPT-086 — سطح ریسک ابزارها و داده‌ی غیرقابل‌اعتماد.** Chat و Live دروازه‌ی مشترک دارند: سطح دسترسی، تأیید یک‌باره، taint خروجی خارجی و تأیید عملیات مخرب. باقی‌مانده: طبقه‌بندی صریح reversible/irreversible و اثبات اینکه محتوای وب و سایر ابزارهای خواندنی هم نوبت را tainted می‌کنند.

## P2 — سرعت

- [ ] **OPT-053 — بنچمارک Fast Path.** p50/p95/p99 فرمان محلی در برابر round-trip مدل، با ثبت شکست/لغو و شرایط یکسان. ابزار خودکار این مقایسه وجود ندارد. پذیرش دستی: 10.1–10.3.

## تصمیم‌های مالک (دوباره باز نشوند)

- Piper حذف شده. PC خواندن متن (TTS) نمی‌خواهد (2026-12-29): دکمه‌ها و تنظیمات TTS فقط روی PC پنهان‌اند (Android دست نخورده).
- تشخیص گفتار محلی (Shenava) فقط برای دیکته در فیلد چت است، نه گفتگوی صوتی و نه fallback لایو (2026-12-29).
- planner عمداً فقط مسیر Google دارد؛ نبود UI افزودن Provider باگ نیست.
- MCP غیرفعال است (کدش حذف نشده).
- نوار حال‌وهوا (Mood) می‌ماند.
- Ren/Mika، IDE/کدنویسی، Live2D/3D و شخصیت متحرک خارج از محصول‌اند.
- شناسه‌های داخلی و پوشه‌ی داده‌ی قدیمی برای سازگاری می‌مانند؛ گفتگوها و داده‌های قدیمی حذف نشوند.

## قواعد بستن

- وضعیت را فقط با تست واقعاً اجراشده و شواهد همان HEAD تغییر دهید.
- کاری که کدنویسی و بررسی‌اش تمام است و فقط تست ویندوز دارد، به `LOCAL_TESTER.md` منتقل و از اینجا پاک می‌شود (دستور مالک، 2026-12-29).
- CI سهمیه‌ی روزانه ندارد؛ برای تغییر مستنداتی Actions را دستی اجرا نکنید. نبود CI یعنی Pass نیست.

## بازبینی خط‌به‌خط (درخواست مالک 2026-12-25)

کامل شد (Claude، تا commit `6946466e8`)؛ فایل‌ها دوباره خوانده نشوند. موارد باز برای تصمیم مالک:

- `settings.import` برای کلیدهای تغییرکرده هیچ‌وقت موفق نمی‌شود (مسیر grant ندارد)؛ UI از آن استفاده نمی‌کند.
- `skills_service` صدازننده ندارد و مهارت‌های فعال به prompt اضافه نمی‌شوند.
- ماژول‌های متن TTS آفلاین در `aone_voice_text` استفاده نمی‌شوند.
- `pages/PreviewPage.jsx` و `chat/ConversationRail.jsx` import نمی‌شوند؛ باقی‌مانده‌ی غیرفعال Ren/Mika در `tooltips.js`، `packages/icons` و `packages/tokens` است.
- ۵ تست `emotional_engine` به درخواست مالک `#[ignore]` هستند (`emotional_engine/tests.rs` و `memory/recall.rs`).
