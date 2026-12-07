# ParsPDF

> English: [README.md](README.md)

ابزار استخراج تمیز متن فارسی از فایل‌های PDF با معماری ترکیبی (Hybrid) و خروجی Markdown.

## چطور کار می‌کند؟

1. **تشخیص کیفیت هر صفحه (Diagnostics):** بررسی می‌کند آیا لایه متن PDF سالم است، حروف برعکس/جداشده دارد یا صفحه اسکن‌شده است.
2. **اصلاح الگوریتمی سریع (Fast Repair):** در صفحاتی که فقط مشکل نگاشت فونت (Presentation Forms) یا جهت معکوس (Visual RTL) دارند، بدون نیاز به OCR متن را اصلاح می‌کند و کلمات انگلیسی و اعداد را سالم نگه می‌دارد.
3. **مسیر پشتیبان OCR / Vision LLM:** فقط صفحات واقعاً اسکن‌شده یا معیوب به `Tesseract` یا مدل‌های Vision ارسال می‌شوند.
4. **استخراج جدول‌ها:** جدول‌های داخل PDF به‌صورت مستقیم به جدول استاندارد Markdown تبدیل می‌شوند.

## قابلیت‌ها

- سه حالت استخراج: `hybrid` (پیشنهادی)، `fast` و `ocr`
- موتورهای OCR اختیاری: Tesseract محلی (زبان‌های `fas` و `eng`) یا مدل Vision سازگار با OpenAI
- گزارش تشخیصی JSON برای هر اجرا (`--report`)
- اصلاح حروف Presentation Forms و متن‌های با ترتیب بصری معکوس، بدون خراب کردن کلمات انگلیسی و ارقام داخل متن

## پیش‌نیازها

- پایتون ۳٫۹ یا بالاتر
- وابستگی‌های اصلی (به‌صورت خودکار نصب می‌شوند): `pypdf` و `pdfplumber`
- برای قابلیت‌های OCR: ‏`pip install -e ".[ocr]"` (برای Tesseract) یا `pip install -e ".[vision]"` (برای مدل‌های Vision)؛ خود Tesseract هم باید روی سیستم با داده زبانی `fas` نصب باشد

## نصب و اجرا

```bash
pip install -e .

# استخراج ترکیبی (پیشنهادی)
parspdf extract input.pdf -o output.md --mode hybrid --report report.json

# استخراج همراه با Vision LLM برای صفحات اسکن‌شده
OPENAI_API_KEY=... parspdf extract scan.pdf -o output.md --ocr-engine vision --vision-model gpt-4o-mini
```

## اجرای تست‌ها

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## مجوز

MIT — فایل [LICENSE](LICENSE) را ببینید. © Kalameh
