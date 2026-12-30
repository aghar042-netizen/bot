# ربات قیمت بازار تلگرام

این ربات قیمت ارز، طلا، سکه، نقره، ارز دیجیتال و تصویر گزارش را در کانال تلگرام منتشر می‌کند. نصب با یک دستور انجام می‌شود.

## پیش‌نیاز
- سرور لینوکسی Ubuntu یا Debian با دسترسی `sudo`
- توکن ربات از @BotFather
- آیدی عددی تلگرام خودت از @userinfobot (قبلش یک بار به ربات `/start` بده)
- آیدی کانال، مثل `@mychannel` یا `-100...` (ربات باید در کانال ادمین باشد)

## نصب
روی سرور این دستور را اجرا کن:

```bash
curl -fsSL https://raw.githubusercontent.com/aghar042-netizen/bot/main/install.sh | REPO_SLUG=aghar042-netizen/bot bash
```

نصب‌کننده فقط این موارد را می‌پرسد:
- **BOT_TOKEN**: توکن ربات
- **OWNER_CHAT_ID**: آیدی عددی تو
- **CHANNEL_ID**: آیدی کانال
- **CHANNEL_USERNAME**: فقط اگر CHANNEL_ID عددی باشد

بعد از نصب، ربات به‌صورت سرویس اجرا می‌شود و با روشن شدن سرور خودش بالا می‌آید.

## آپدیت
همان دستور نصب را دوباره اجرا کن. با Enter مقادیر قبلی نگه داشته می‌شوند.

## دستورهای مفید
```bash
sudo systemctl status market-bot     # وضعیت ربات
sudo journalctl -u market-bot -f     # لاگ زنده
sudo systemctl restart market-bot    # ری‌استارت
nano ~/market-bot/.env               # تغییر تنظیمات، بعد ری‌استارت
```

## نکات امنیتی
- توکن و آیدی‌ها فقط در فایل `~/market-bot/.env` ذخیره می‌شوند و فقط کاربر خودت می‌تواند آن را بخواند.
- توکن ربات را هیچ‌جا داخل ریپو commit نکن.
- اگر توکن لو رفت، در @BotFather با `/revoke` عوضش کن و نصب را دوباره اجرا کن.

## عیب‌یابی
- **Could not download**: اتصال اینترنت یا نام ریپو (REPO_SLUG) را بررسی کن.
- **Service did not start**: با `sudo journalctl -u market-bot -n 50` خطا را ببین.
- **Bot token is invalid**: توکن را از @BotFather دوباره بگیر.
