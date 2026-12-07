# آموزش ParsPDF

> English: [TUTORIAL.md](TUTORIAL.md)

از نصب تا خروجی Markdown تمیز، گام‌به‌گام.

## ۱. نصب

پایتون ۳٫۹ یا بالاتر لازم است. نصب اصلی، `pypdf` و `pdfplumber` را هم نصب می‌کند:

```bash
git clone https://github.com/<your-username>/parspdf.git
cd parspdf
pip install -e .
```

افزونه‌های اختیاری:

```bash
pip install -e ".[ocr]"     # پشتیبانی از OCR محلی Tesseract ‏(pypdfium2 ،pytesseract ،Pillow)
pip install -e ".[vision]"  # پشتیبانی از مدل‌های Vision ‏(pypdfium2 ،Pillow)
```

برای Tesseract خود موتور هم باید با داده فارسی روی سیستم نصب باشد؛ مثلاً در دبیان/اوبونتو:

```bash
sudo apt install tesseract-ocr tesseract-ocr-fas
```

## ۲. اولین استخراج

```bash
parspdf extract input.pdf -o output.md
```

بدون `-o`، خروجی Markdown روی خروجی استاندارد چاپ می‌شود. حالت پیش‌فرض `hybrid` است.

## ۳. حالت‌ها را بشناسید

| حالت | چه می‌کند |
|---|---|
| `hybrid` | اول هر صفحه را تشخیص می‌دهد: صفحه‌های سالم مستقیم استخراج می‌شوند، مشکلات گلیف و ترتیب به‌صورت الگوریتمی اصلاح می‌شوند و فقط صفحه‌های اسکن‌شده یا واقعاً خراب به OCR/Vision می‌روند. **پیشنهادی.** |
| `fast` | فقط استخراج از لایه متن + اصلاح الگوریتمی؛ هرگز OCR صدا نمی‌زند. سریع و کاملاً آفلاین. |
| `ocr` | صفحه‌ها را از موتور OCR انتخاب‌شده عبور می‌دهد. |

```bash
parspdf extract input.pdf -o output.md --mode fast
parspdf extract scan.pdf -o output.md --mode ocr --ocr-engine tesseract
```

## ۴. گزارش تشخیصی را بخوانید

با `--report` می‌بینید هر صفحه *چرا* آن‌طور پردازش شد:

```bash
parspdf extract input.pdf -o output.md --mode hybrid --report report.json
```

گزارش برای هر صفحه تعداد نویسه‌ها، نسبت حروف Presentation Forms، نسبت نویسه‌های خراب، یک امتیاز کیفیت و اقدام انتخاب‌شده را ثبت می‌کند: `clean` (استخراج همان‌طور که هست)، `repair` (اصلاح گلیف/ترتیب) یا `ocr` (صفحه به OCR/Vision نیاز دارد).

## ۵. PDF اسکن‌شده: Tesseract

```bash
parspdf extract scan.pdf -o output.md --ocr-engine tesseract
```

ParsPDF صفحه‌ها را با `pypdfium2` رندر می‌کند و با `pytesseract` و جفت‌زبان `fas+eng` می‌خواند؛ پس داده آموزشی `fas` باید نصب باشد (گام ۱).

## ۶. PDF اسکن‌شده: مدل Vision

```bash
export OPENAI_API_KEY=...
parspdf extract scan.pdf -o output.md --ocr-engine vision --vision-model gpt-4o-mini
```

بک‌اند Vision با قالب چت OpenAI کار می‌کند (آدرس پایه پیش‌فرض `https://api.openai.com/v1`)، پس سرویس‌های سازگار با OpenAI هم از طریق کد قابل استفاده‌اند. صفحه‌ها به PNG رندر و توسط مدل رونویسی می‌شوند. فقط صفحه‌هایی که تشخیصشان `ocr` است ارسال می‌شوند — یک کتاب عمدتاً دیجیتالی فقط چند فراخوانی Vision هزینه دارد.

## ۷. مشکلات رایج

- **خطای `tesseract: command not found` یا نبود داده `fas`** — پکیج سیستمی و داده زبانی فارسی‌اش را نصب کنید (گام ۱)؛ پکیج پایتون به‌تنهایی کافی نیست.
- **خروجی خالی برای یک کتاب اسکن‌شده در حالت `hybrid`** — احتمالاً موتور OCR انتخاب نکرده‌اید. با `--ocr-engine none` (پیش‌فرض)، صفحه‌هایی با تشخیص `ocr` موتوری برای رفتن ندارند؛ `--ocr-engine tesseract` یا `vision` را اضافه کنید.
- **متن فارسی در خروجی هنوز برعکس به نظر می‌رسد** — گزارش را ببینید: اگر اقدام صفحه `clean` بوده ولی متن ترتیب بصری دارد، هیوریستیک آن را از دست داده است؛ همان فایل را با `--mode ocr` و یک موتور مناسب دوباره اجرا کنید و لطفاً با پیوست گزارش، issue باز کنید.
- **کلمات لاتین یا اعداد خراب شده‌اند** — مرحله اصلاح طوری طراحی شده که دست‌نخورده بمانند؛ اگر فایل خاصی این را می‌شکند، `report.json` آن را در issue بیاورید.
- **فراخوانی‌های Vision روی کتاب بلند کند/گران‌اند** — دقیقاً برای همین `hybrid` ساخته شده: `--mode hybrid` را نگه دارید تا فقط صفحه‌های خراب پیش مدل بروند.
