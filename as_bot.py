# ============================================================
# PROFESSIONAL TELEGRAM MARKET PRICE BOT
# Currencies + Gold + Coin + Silver + Crypto + IMAGE CARD
# Pydroid 3 / Python 3.10+
#
# نصب کتابخانه‌های جدید (فقط یک بار، در Pydroid -> Pip):
#     Pillow
#     arabic-reshaper
#     python-bidi
#
# فونت فارسی: فایل Vazirmatn-Bold.ttf (یا هر فونت فارسی .ttf)
# را کنار همین فایل بگذار. اگر نبود، از فونت‌های سیستم استفاده می‌شود.
# ============================================================

import io
import os
import sys
import json
import threading
import ssl
import requests
from requests.adapters import HTTPAdapter
import logging
import time
import re
from decimal import Decimal, InvalidOperation
from datetime import datetime, time as datetime_time
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup

# برای سرورهایی که زبان/locale آن‌ها انگلیسی است، خروجی را UTF-8 می‌کنیم
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

# کتابخانه‌های ساخت عکس (اگر نصب نباشند ربات مثل قبل متن می‌فرستد)
try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    import arabic_reshaper
    from bidi.algorithm import get_display
    IMAGE_LIBS_OK = True
except Exception:
    IMAGE_LIBS_OK = False


# ============================================================
# CONFIGURATION
# ============================================================

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()

CHANNEL_ID = os.environ.get("CHANNEL_ID", "").strip()
CHANNEL_USERNAME = os.environ.get("CHANNEL_USERNAME", "").strip()

# آیدی عددی تلگرام خودت (از @userinfobot بگیر). خالی بماند اعلان مالک ارسال نمی‌شود.
# حتماً یک بار به ربات پیام /start بده تا بتواند برایت پیام بفرستد.
OWNER_CHAT_ID = os.environ.get("OWNER_CHAT_ID", "").strip()

TIMEZONE = ZoneInfo("Asia/Tehran")

START_HOUR = 8
START_MINUTE = 0

END_HOUR = 23
END_MINUTE = 59

SEND_MINUTES = [0, 20, 40]

CHECK_INTERVAL = 5
RETRY_INTERVAL = 60

STARTUP_REPORT_ENABLED = True
OWNER_NOTIFICATION_ENABLED = True

# اعداد و ساعت کپشن به فارسی (۱۴۰۵/۰۹/۲۹ - ساعت ۰۹:۳۰). برای اعداد انگلیسی False کن.
CAPTION_PERSIAN_DIGITS = True

# روشن/خاموش بودن ربات (ارسال خودکار گزارش‌ها). از داخل چت ربات هم قابل تغییر است.
BOT_ENABLED = True

# نمایه تصویر: "classic" (با نمودار) یا "minimal" (فقط اسم و قیمت)
IMAGE_STYLE = "classic"

# آیدی عددی ادمین‌ها (از داخل چت ربات توسط مالک مدیریت می‌شود)
ADMIN_IDS = []

# پاسخ به کسانی که مالک یا ادمین نیستند
SALES_REPLY_ENABLED = True

SALES_MESSAGE = (
    "سلام رفیق اشتراک این ربات پولی هست برای خرید به آیدی زیر پیام دهید\n"
    "@soheil_bahadory"
)

# پنل چت مالک و ادمین‌ها در چت خصوصی ربات
OWNER_PANEL_ENABLED = True

# فایل ذخیره تنظیماتی که از داخل چت ربات عوض می‌شود (کنار همین فایل ساخته می‌شود)
SETTINGS_FILE = "bot_settings.json"

# ارسال عکس + کپشن. اگر False شود فقط پیام متنی قبلی ارسال می‌شود.
IMAGE_REPORT_ENABLED = True

# اگر True باشد و ساخت/ارسال عکس خطا بدهد، پیام متنی قدیمی ارسال می‌شود.
# برای اینکه هیچ‌وقت پیام متنی نرود، False بماند (ربات یک دقیقه بعد دوباره عکس را امتحان می‌کند).
TEXT_FALLBACK_ENABLED = False

TGJU_BASE = "https://www.tgju.org/profile/"

# آدرس API تلگرام. اگر از رله شخصی (Cloudflare Worker) استفاده می‌کنی، اینجا عوض کن.
TELEGRAM_API_BASE = "https://api.telegram.org"

TELEGRAM_API = TELEGRAM_API_BASE + "/bot"

COINGECKO_API = "https://api.coingecko.com/api/v3/simple/price"

# اگر کلید آزمایشی CoinGecko داری، اینجا وارد کن.
# در غیر این صورت خالی بماند.
COINGECKO_DEMO_API_KEY = ""

# مسیر فونت فارسی (اختیاری). اگر خالی باشد خودکار پیدا می‌شود.
FONT_PATH = ""

# فونت لاتین برای نوشتن @Gold_signalr20 و علامت‌ها (اختیاری)
LATIN_FONT_PATH = ""

LATIN_FONT_CANDIDATES = [
    "/system/fonts/Roboto-Bold.ttf",
    "/system/fonts/Roboto-Regular.ttf",
    "/system/fonts/RobotoStatic-Regular.ttf",
    "/system/fonts/NotoSans-Bold.ttf",
    "/system/fonts/NotoSans-Regular.ttf",
    "/system/fonts/DroidSans-Bold.ttf",
    "/system/fonts/DroidSans.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "DejaVuSans-Bold.ttf",
]

FONT_CANDIDATES = [
    "Vazirmatn-Bold.ttf",
    "Vazirmatn-Regular.ttf",
    "Vazir-Bold.ttf",
    "Vazir.ttf",
    "/system/fonts/NotoNaskhArabic-Bold.ttf",
    "/system/fonts/NotoNaskhArabic-Regular.ttf",
    "/system/fonts/NotoSansArabic-Bold.ttf",
    "/system/fonts/NotoSansArabic-Regular.ttf",
    "/system/fonts/DroidNaskh-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


# ============================================================
# PRICE SYMBOLS
# ============================================================

CURRENCIES = {
    "دلار": "price_dollar_rl",
    "یورو": "price_eur",
    "پوند": "price_gbp",
}

METALS = {
    "طلای ۱۸ عیار": "geram18",
    "نقره ۹۹۹": "silver_999",
}

COINS = {
    "سکه امامی": "sekee",
}

GLOBAL_MARKETS = {
    "اونس جهانی طلا": "ons",
}

# قیمت‌های اضافه برای کپشن عکس (اگر دریافت نشوند، گزارش لغو نمی‌شود)
EXTRA_GLOBAL = {
    "اونس جهانی نقره": "silver",
}

EXTRA_LOCAL = {
    "مظنه طلا تهران": "mesghal",
}

CRYPTO_SYMBOLS = {
    "bitcoin": "crypto-bitcoin",
    "ethereum": "crypto-ethereum",
    "notcoin": "crypto-natcoin",
}

CRYPTO_NAMES = {
    "bitcoin": "بیت‌کوین",
    "ethereum": "اتریوم",
    "notcoin": "نات‌کوین",
}


# ============================================================
# LOGGING
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("TELEGRAM_MARKET_BOT")


# ============================================================
# HTTP SESSION
# ============================================================

def make_ssl_context():

    context = ssl.create_default_context()

    try:
        import certifi
        context.load_verify_locations(certifi.where())
    except Exception:
        pass

    try:
        context.set_ciphers("DEFAULT@SECLEVEL=1")
    except ssl.SSLError:
        pass

    if hasattr(ssl, "OP_LEGACY_SERVER_CONNECT"):
        context.options |= ssl.OP_LEGACY_SERVER_CONNECT

    return context


class TLSAdapter(HTTPAdapter):
    """
    رفع خطای SSLEOFError (UNEXPECTED_EOF_WHILE_READING) در پایتون ۳.۱۳
    با تنظیمات سازگارتر TLS (برای اتصال مستقیم و اتصال از طریق پروکسی).
    """

    def init_poolmanager(self, *args, **kwargs):

        kwargs["ssl_context"] = make_ssl_context()

        super().init_poolmanager(*args, **kwargs)

    def proxy_manager_for(self, proxy, **proxy_kwargs):

        proxy_kwargs["ssl_context"] = make_ssl_context()

        return super().proxy_manager_for(proxy, **proxy_kwargs)


SESSION = requests.Session()

SESSION.mount("https://", TLSAdapter())

# سشن ساده (بدون تنظیمات TLS ویژه) برای تلاش جایگزین هنگام خطای SSL
PLAIN_SESSION = requests.Session()

# پروکسی فقط برای تلگرام؛ سایت‌های ایرانی (tgju) همیشه مستقیم وصل می‌شوند.
#
# روش پیشنهادی: برنامه VPN را روی حالت «Proxy only» (بدون VPN) بگذار تا
# یک پروکسی محلی روی گوشی باز شود، بعد همان آدرس را اینجا بنویس.
#   v2rayNG  : پورت پیش‌فرض 10808
#   NekoBox  : پورت پیش‌فرض 2080
#   Hiddify  : پورت پیش‌فرض 12334
# مثال برای v2rayNG (نیاز به: pip install pysocks):
# TELEGRAM_PROXIES = {
#     "http": "socks5h://127.0.0.1:10808",
#     "https": "socks5h://127.0.0.1:10808",
# }
TELEGRAM_PROXIES = {}

# تعداد تلاش مجدد برای خطاهای شبکه/SSL
NETWORK_RETRIES = 4

SESSION.headers.update({
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 13) "
        "AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36"
    ),
    "Accept": "application/json,text/html,*/*",
})

PLAIN_SESSION.headers.update(SESSION.headers)


# ============================================================
# PERSIAN DIGITS
# ============================================================

PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"
ENGLISH_DIGITS = "0123456789"


def to_english_digits(value):
    value = str(value)

    for i in range(10):
        value = value.replace(PERSIAN_DIGITS[i], ENGLISH_DIGITS[i])
        value = value.replace(ARABIC_DIGITS[i], ENGLISH_DIGITS[i])

    value = value.replace("٬", ",")
    value = value.replace("٫", ".")

    return value


def to_persian_digits(value):
    value = str(value)

    for i in range(10):
        value = value.replace(ENGLISH_DIGITS[i], PERSIAN_DIGITS[i])

    return value


# ============================================================
# JALALI DATE CONVERSION
# ============================================================

def gregorian_to_jalali(gy, gm, gd):

    g_days_in_month = [
        0, 31, 59, 90, 120, 151,
        181, 212, 243, 273, 304, 334
    ]

    gy2 = gy + 1 if gm > 2 else gy

    days = (
        355666
        + 365 * gy
        + (gy2 + 3) // 4
        - (gy2 + 99) // 100
        + (gy2 + 399) // 400
        + gd
        + g_days_in_month[gm - 1]
    )

    jy = -1595 + 33 * (days // 12053)

    days %= 12053

    jy += 4 * (days // 1461)

    days %= 1461

    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365

    if days < 186:
        jm = 1 + days // 31
        jd = 1 + days % 31
    else:
        jm = 7 + (days - 186) // 30
        jd = 1 + (days - 186) % 30

    return jy, jm, jd


JALALI_MONTHS = [
    "فروردین",
    "اردیبهشت",
    "خرداد",
    "تیر",
    "مرداد",
    "شهریور",
    "مهر",
    "آبان",
    "آذر",
    "دی",
    "بهمن",
    "اسفند",
]

JALALI_WEEKDAYS = [
    "دوشنبه",
    "سه‌شنبه",
    "چهارشنبه",
    "پنجشنبه",
    "جمعه",
    "شنبه",
    "یکشنبه",
]


def get_jalali_date(now=None):

    if now is None:
        now = datetime.now(TIMEZONE)

    jy, jm, jd = gregorian_to_jalali(
        now.year,
        now.month,
        now.day
    )

    return (
        f"{to_persian_digits(jd)} "
        f"{JALALI_MONTHS[jm - 1]} "
        f"{to_persian_digits(jy)}"
    )


def get_jalali_numeric(now=None):
    """تاریخ شمسی به شکل 1405/09/29 (برای کپشن)"""

    if now is None:
        now = datetime.now(TIMEZONE)

    jy, jm, jd = gregorian_to_jalali(
        now.year,
        now.month,
        now.day
    )

    return f"{jy}/{jm:02d}/{jd:02d}"


def get_jalali_weekday(now=None):

    if now is None:
        now = datetime.now(TIMEZONE)

    return JALALI_WEEKDAYS[now.weekday()]


def get_persian_time(now=None):

    if now is None:
        now = datetime.now(TIMEZONE)

    return to_persian_digits(
        now.strftime("%H:%M")
    )


# ============================================================
# NUMBER FORMATTING
# ============================================================

def format_toman(value):

    number = Decimal(str(value))

    if number >= 100:
        result = f"{number:,.0f}"

    elif number >= 1:
        result = f"{number:,.2f}".rstrip("0").rstrip(".")

    else:
        result = f"{number:.6f}".rstrip("0").rstrip(".")

    return to_persian_digits(result)


def format_dollar(value):

    number = Decimal(str(value))

    result = f"{number:,.2f}"

    return to_persian_digits(result)


# نسخه انگلیسی اعداد برای کپشن
def en_toman(value):

    number = Decimal(str(value))

    if number >= 100:
        return f"{number:,.0f}"

    if number >= 1:
        return f"{number:,.2f}".rstrip("0").rstrip(".")

    return f"{number:.6f}".rstrip("0").rstrip(".")


def en_dollar(value):

    return f"{Decimal(str(value)):,.2f}"


# ============================================================
# GET WITH RETRY (TGJU / COINGECKO)
# ============================================================

def get_with_retry(url, **kwargs):
    """
    چند بار تلاش می‌کند و بین دو نوع اتصال جابه‌جا می‌شود
    (اتصال با تنظیمات TLS ویژه و اتصال ساده).
    """

    last_error = None

    sessions = [SESSION, PLAIN_SESSION]

    for attempt in range(1, NETWORK_RETRIES + 1):

        session = sessions[(attempt - 1) % 2]

        try:
            return session.get(url, **kwargs)

        except (
            requests.exceptions.SSLError,
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout,
        ) as error:

            last_error = error

            logger.warning(
                "GET error %s (attempt %s/%s): %s",
                url.split("/")[2],
                attempt,
                NETWORK_RETRIES,
                type(error).__name__
            )

            time.sleep(2 * attempt)

    raise last_error


# ============================================================
# POST WITH RETRY
# ============================================================

def post_with_retry(url, **kwargs):

    last_error = None

    for attempt in range(1, NETWORK_RETRIES + 1):

        try:
            if "proxies" not in kwargs and TELEGRAM_PROXIES and url.startswith(TELEGRAM_API):
                kwargs["proxies"] = TELEGRAM_PROXIES

            return SESSION.post(url, **kwargs)

        except (
            requests.exceptions.SSLError,
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout,
        ) as error:

            last_error = error

            logger.warning(
                "Network error (attempt %s/%s): %s",
                attempt,
                NETWORK_RETRIES,
                type(error).__name__
            )

            time.sleep(3 * attempt)

    raise last_error


# ============================================================
# TELEGRAM API
# ============================================================

def telegram_request(method, payload=None, files=None, quiet=False):

    if payload is None:
        payload = {}

    url = f"{TELEGRAM_API}{BOT_TOKEN}/{method}"

    try:

        if files:

            response = post_with_retry(
                url,
                data=payload,
                files=files,
                timeout=60
            )

        else:

            response = post_with_retry(
                url,
                json=payload,
                timeout=25
            )

        if not quiet:
            logger.info(
                "Telegram API | %s | HTTP %s",
                method,
                response.status_code
            )

        try:
            data = response.json()
        except ValueError:
            logger.error("Telegram returned invalid JSON.")
            return None

        # محدودیت تعداد درخواست تلگرام
        if response.status_code == 429:

            wait = (
                data.get("parameters", {}).get("retry_after", 5)
            )

            logger.warning(
                "Telegram rate limit. Waiting %s seconds.",
                wait
            )

            time.sleep(min(int(wait), 60))

            return data

        if not data.get("ok"):

            logger.error(
                "Telegram API returned error: %s",
                data
            )

            return data

        if not quiet:
            logger.info("Telegram response OK: %s", method)

        return data

    except requests.RequestException as error:

        if quiet:

            logger.warning(
                "Telegram connection error: %s",
                type(error).__name__
            )

        else:

            logger.exception(
                "Telegram connection error: %s",
                error
            )

        return None


# ============================================================
# BOT CONNECTION
# ============================================================

def test_connection():

    logger.info("Testing Telegram bot connection...")

    result = None

    for attempt in range(1, 6):

        result = telegram_request("getMe")

        if result and result.get("ok"):
            break

        logger.warning(
            "getMe attempt %s/5 failed.",
            attempt
        )

        time.sleep(10)

    if result and result.get("ok"):

        BOT_INFO.update(result.get("result") or {})

        logger.info("Bot connection successful.")

        return True

    logger.error("Bot connection failed.")

    return False


# ============================================================
# SEND MESSAGE
# ============================================================

def send_message(chat_id, text, reply_markup=None):

    payload = {
        "chat_id": chat_id,
        "text": text,
        "disable_web_page_preview": True,
    }

    if reply_markup:
        payload["reply_markup"] = reply_markup

    result = telegram_request("sendMessage", payload)

    if result and result.get("ok"):

        logger.info(
            "Message successfully sent to %s",
            chat_id
        )

        return True

    logger.error(
        "Message sending failed for destination: %s",
        chat_id
    )

    return False


# ============================================================
# SEND IMAGE WITH CAPTION (NEW)
# ============================================================

def send_image(chat_id, image_bytes, caption):
    """ارسال عکس با کپشن به کانال تلگرام (sendPhoto)"""

    try:

        result = telegram_request(
            "sendPhoto",
            {
                "chat_id": chat_id,
                "caption": caption,
            },
            files={
                "photo": (
                    "market.png",
                    image_bytes,
                    "image/png"
                )
            }
        )

        if result and result.get("ok"):

            logger.info(
                "Image successfully sent to %s",
                chat_id
            )

            return True

        logger.error("sendPhoto failed.")

        return False

    except Exception:

        logger.exception("Image sending error.")

        return False


# ============================================================
# OWNER NOTIFICATION
# ============================================================

def notify_owner(message):

    if not OWNER_NOTIFICATION_ENABLED:
        return

    if not str(OWNER_CHAT_ID).strip():
        logger.info("OWNER_CHAT_ID is empty; owner notification skipped.")
        return

    try:

        success = send_message(
            OWNER_CHAT_ID,
            message
        )

        if not success:
            logger.warning(
                "OWNER NOTIFICATION FAILED. "
                "Channel reporting will continue independently."
            )

    except Exception:

        logger.exception("Owner notification error.")


# ============================================================
# TGJU PRICE EXTRACTION
# ============================================================

def extract_current_rate(page_text):

    page_text = to_english_digits(page_text)

    patterns = [
        r"نرخ\s*فعلی\s*[:：\s]*"
        r"([0-9][0-9,]*(?:\.[0-9]+)?)",

        r"نرخ\s*فعلی\s*[:：\s]*"
        r"([0-9][0-9,]*)",
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            page_text
        )

        if match:

            raw_value = match.group(1)

            raw_value = raw_value.replace(",", "")

            try:
                return Decimal(raw_value)
            except InvalidOperation:
                continue

    return None


def get_tgju_price(symbol, name, is_ounce=False):

    url = TGJU_BASE + symbol

    try:

        response = get_with_retry(
            url,
            timeout=25
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        page_text = soup.get_text(
            " ",
            strip=True
        )

        value = extract_current_rate(page_text)

        if value is None:

            logger.error(
                "Could not extract TGJU price: %s",
                name
            )

            return None

        if is_ounce:

            logger.info(
                "%s price received: %s USD",
                name,
                value
            )

            return value

        # نرخ داخلی TGJU بر حسب ریال است.
        # برای نمایش تومان، تقسیم بر ۱۰ انجام می‌شود.
        toman = value / Decimal("10")

        logger.info(
            "%s price received: %s Toman",
            name,
            toman
        )

        return toman

    except Exception:

        logger.exception(
            "TGJU price error: %s",
            name
        )

        return None


# ============================================================
# CRYPTO PRICE - COINGECKO
# ============================================================

def get_coingecko_prices():

    headers = {}

    if COINGECKO_DEMO_API_KEY.strip():

        headers["x-cg-demo-api-key"] = (
            COINGECKO_DEMO_API_KEY.strip()
        )

    params = {
        "ids": "bitcoin,ethereum,notcoin",
        "vs_currencies": "usd",
        "precision": "full",
    }

    try:

        response = get_with_retry(
            COINGECKO_API,
            params=params,
            headers=headers,
            timeout=25
        )

        logger.info(
            "CoinGecko API | HTTP %s",
            response.status_code
        )

        response.raise_for_status()

        data = response.json()

        prices = {}

        for coin_id in CRYPTO_NAMES:

            coin_data = data.get(coin_id)

            if not coin_data:
                raise ValueError(
                    f"Missing crypto data: {coin_id}"
                )

            usd_price = coin_data.get("usd")

            if usd_price is None:
                raise ValueError(
                    f"Missing USD price: {coin_id}"
                )

            prices[coin_id] = Decimal(
                str(usd_price)
            )

        logger.info(
            "Cryptocurrency prices received from CoinGecko."
        )

        return prices

    except Exception:

        logger.exception(
            "CoinGecko request failed."
        )

        return None


# ============================================================
# CRYPTO FALLBACK - TGJU
# ============================================================

def get_tgju_crypto_prices():

    prices = {}

    for coin_id, symbol in CRYPTO_SYMBOLS.items():

        name = CRYPTO_NAMES[coin_id]

        value = get_tgju_price(
            symbol,
            name,
            is_ounce=True
        )

        if value is None:
            return None

        prices[coin_id] = value

    return prices


# ============================================================
# COLLECT CRYPTO PRICES
# ============================================================

def collect_crypto_prices(dollar_toman):

    # اول CoinGecko را امتحان می‌کنیم.
    crypto_usd = get_coingecko_prices()

    # در صورت خطا، TGJU جایگزین می‌شود.
    if crypto_usd is None:

        logger.warning(
            "Using TGJU as cryptocurrency fallback."
        )

        crypto_usd = get_tgju_crypto_prices()

    if crypto_usd is None:
        return None

    prices_toman = {}

    for coin_id, usd_price in crypto_usd.items():

        toman_price = (
            usd_price * dollar_toman
        )

        prices_toman[coin_id] = toman_price

    return prices_toman


# ============================================================
# COLLECT ALL MARKET DATA
# ============================================================

def collect_market_data():

    logger.info("Collecting market prices...")

    prices = {}

    # --------------------------------------------------------
    # CURRENCIES
    # --------------------------------------------------------

    for name, symbol in CURRENCIES.items():

        value = get_tgju_price(
            symbol,
            name
        )

        if value is None:
            logger.error("Currency collection failed.")
            return None

        prices[name] = value

    # نرخ دلار برای تبدیل قیمت رمزارزها به تومان
    dollar_toman = prices.get("دلار")

    if dollar_toman is None:
        return None

    # --------------------------------------------------------
    # GOLD AND SILVER
    # --------------------------------------------------------

    for name, symbol in METALS.items():

        value = get_tgju_price(
            symbol,
            name
        )

        if value is None:
            logger.error("Metal collection failed.")
            return None

        prices[name] = value

    # --------------------------------------------------------
    # COINS
    # --------------------------------------------------------

    for name, symbol in COINS.items():

        value = get_tgju_price(
            symbol,
            name
        )

        if value is None:
            logger.error("Coin collection failed.")
            return None

        prices[name] = value

    # --------------------------------------------------------
    # GLOBAL MARKETS
    # --------------------------------------------------------

    for name, symbol in GLOBAL_MARKETS.items():

        value = get_tgju_price(
            symbol,
            name,
            is_ounce=True
        )

        if value is None:
            logger.error("Global market collection failed.")
            return None

        prices[name] = value

    # --------------------------------------------------------
    # EXTRA PRICES FOR CAPTION (NOT REQUIRED)
    # --------------------------------------------------------

    for name, symbol in EXTRA_GLOBAL.items():

        prices[name] = get_tgju_price(
            symbol,
            name,
            is_ounce=True
        )

    for name, symbol in EXTRA_LOCAL.items():

        prices[name] = get_tgju_price(
            symbol,
            name
        )

    # --------------------------------------------------------
    # CRYPTOCURRENCIES
    # --------------------------------------------------------

    crypto_prices = collect_crypto_prices(
        dollar_toman
    )

    if crypto_prices is None:

        logger.error(
            "Cryptocurrency collection failed."
        )

        return None

    prices.update(crypto_prices)

    logger.info(
        "All market prices collected successfully."
    )

    return prices


# ============================================================
# BUILD TELEGRAM CHANNEL MESSAGE (TEXT - OLD FORMAT)
# ============================================================

def build_message(prices):

    now = datetime.now(TIMEZONE)

    jalali_date = get_jalali_date(now)

    persian_time = get_persian_time(now)

    message = f"""
📊 قیمت لحظه‌ای بازار

🕒 {jalali_date} - ساعت {persian_time}

💵 دلار = {format_toman(prices["دلار"])} تومان
💶 یورو = {format_toman(prices["یورو"])} تومان
💷 پوند = {format_toman(prices["پوند"])} تومان

🥇 طلای ۱۸ عیار = {format_toman(prices["طلای ۱۸ عیار"])} تومان
🏅 سکه امامی = {format_toman(prices["سکه امامی"])} تومان
🌍 اونس جهانی طلا = {format_dollar(prices["اونس جهانی طلا"])} دلار
🥈 نقره ۹۹۹ = {format_toman(prices["نقره ۹۹۹"])} تومان

💎 ارزهای دیجیتال

₿ بیت‌کوین = {format_toman(prices["bitcoin"])} تومان
⟠ اتریوم = {format_toman(prices["ethereum"])} تومان
🪙 نات‌کوین = {format_toman(prices["notcoin"])} تومان

🔔 قیمت لحظه‌ای دلار، طلا و رمزارز

📲 {CHANNEL_USERNAME}
""".strip()

    return message


# ============================================================
# BUILD IMAGE CAPTION (NEW)
# ============================================================

def _show(prices, key, kind="toman", suffix=" تومان"):

    value = prices.get(key)

    if value is None:
        return "نامشخص"

    if kind == "dollar":
        return f"{en_dollar(value)}{suffix}"

    return f"{en_toman(value)}{suffix}"


def build_caption(prices):

    now = datetime.now(TIMEZONE)

    date_text = get_jalali_numeric(now)

    time_text = now.strftime("%H:%M")

    line = "ـــــــــــــــــــــــــ"

    short_line = "ـــــــــ"

    caption = f"""
💹 نرخ لحظه‌ای بازار طلا دلار سکه
🕒 {date_text} - ساعت {time_text}
{line}
🥇 طلا ۱۸ عیار: {_show(prices, "طلای ۱۸ عیار")}
🥈 اُنس جهانی نقره: {_show(prices, "اونس جهانی نقره", "dollar", " دلار")}
{short_line}
🏅 سکه امامی: {_show(prices, "سکه امامی")}
🏦 مظنه طلا تهران: {_show(prices, "مظنه طلا تهران")}

🔔 قیمت لحظه‌ای دلار، طلا و رمزارز

📲 @@CHANNEL@@
""".strip()

    # اعداد فارسی (آیدی کانال دست‌نخورده می‌ماند)
    if CAPTION_PERSIAN_DIGITS:
        caption = to_persian_digits(caption)

    caption = caption.replace("@@CHANNEL@@", CHANNEL_USERNAME)

    return caption


# ============================================================
# IMAGE CARD (NEW)
# ============================================================

# قیمت‌های گزارش قبلی برای نمایش تغییرات (بالا/پایین)
LAST_PRICES = {}


def find_font():

    paths = []

    if FONT_PATH:
        paths.append(FONT_PATH)

    here = os.path.dirname(os.path.abspath(__file__))

    for item in FONT_CANDIDATES:
        paths.append(item)
        paths.append(os.path.join(here, item))

    for path in paths:
        if os.path.exists(path):
            return path

    return None


def fa(text):
    """آماده‌سازی متن فارسی برای رسم روی عکس"""

    reshaped = arabic_reshaper.reshape(str(text))

    return get_display(reshaped)


def make_change_text(key, current, is_dollar=False):

    previous = LAST_PRICES.get(key)

    if previous is None:
        return None, 0

    diff = Decimal(str(current)) - Decimal(str(previous))

    if diff == 0:
        return None, 0

    sign = 1 if diff > 0 else -1

    if is_dollar:
        text = format_dollar(abs(diff))
    else:
        text = format_toman(abs(diff))

    return text, sign


def find_latin_font():

    paths = []

    if LATIN_FONT_PATH:
        paths.append(LATIN_FONT_PATH)

    here = os.path.dirname(os.path.abspath(__file__))

    for item in LATIN_FONT_CANDIDATES:
        paths.append(item)
        paths.append(os.path.join(here, item))

    for path in paths:
        if os.path.exists(path):
            return path

    return None


def _vertical_gradient(width, height, stops):
    """گرادیانت عمودی؛ stops = [(موقعیت 0..1, (r,g,b)), ...]"""

    base = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(base)

    for y in range(height):

        t = y / max(1, height - 1)

        for i in range(len(stops) - 1):

            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]

            if t0 <= t <= t1:

                k = (t - t0) / max(1e-9, (t1 - t0))

                color = tuple(
                    int(c0[j] + (c1[j] - c0[j]) * k)
                    for j in range(3)
                )

                draw.line([(0, y), (width, y)], fill=color + (255,))

                break

    return base


def _make_bill(w, h, latin_path):
    """اسکناس فانتزی (دلاری) با نقش‌های ظریف"""

    bill = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(bill)

    d.rounded_rectangle(
        (0, 0, w - 1, h - 1),
        radius=18,
        fill=(48, 118, 92, 255),
        outline=(225, 245, 210, 255),
        width=6
    )

    d.rounded_rectangle(
        (20, 20, w - 21, h - 21),
        radius=10,
        outline=(190, 228, 185, 255),
        width=3
    )

    cx, cy = w // 2, h // 2

    for r in range(14, int(h * 0.46), 7):

        d.ellipse(
            (cx - r * 1.6, cy - r, cx + r * 1.6, cy + r),
            outline=(170, 218, 175, 255),
            width=2
        )

    rc = int(h * 0.27)

    d.ellipse(
        (cx - rc, cy - rc, cx + rc, cy + rc),
        fill=(38, 96, 74, 255),
        outline=(235, 250, 220, 255),
        width=4
    )

    for (px, py) in [
        (60, 60), (w - 60, 60),
        (60, h - 60), (w - 60, h - 60)
    ]:

        d.ellipse(
            (px - 28, py - 28, px + 28, py + 28),
            outline=(225, 245, 210, 255),
            width=3
        )

        d.ellipse(
            (px - 14, py - 14, px + 14, py + 14),
            outline=(190, 228, 185, 255),
            width=2
        )

    if latin_path:

        f = ImageFont.truetype(latin_path, int(h * 0.36))

        d.text(
            (cx, cy),
            "$",
            font=f,
            fill=(240, 250, 225, 255),
            anchor="mm"
        )

    return bill


def _make_coin(size, latin_path):
    """سکه طلایی فانتزی"""

    coin = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(coin)

    d.ellipse(
        (0, 0, size - 1, size - 1),
        fill=(235, 180, 60, 255),
        outline=(255, 228, 140, 255),
        width=max(3, size // 18)
    )

    m = size // 7

    d.ellipse(
        (m, m, size - m, size - m),
        fill=(250, 205, 90, 255),
        outline=(190, 135, 35, 255),
        width=max(2, size // 30)
    )

    if latin_path:

        f = ImageFont.truetype(latin_path, int(size * 0.5))

        d.text(
            (size // 2, size // 2),
            "$",
            font=f,
            fill=(160, 105, 20, 255),
            anchor="mm"
        )

    return coin


def _paste_soft(base, item, position, angle, opacity, blur=1.2):

    item = item.rotate(
        angle,
        expand=True,
        resample=Image.BICUBIC
    )

    alpha = item.getchannel("A").point(
        lambda v: int(v * opacity)
    )

    item.putalpha(alpha)

    if blur:
        item = item.filter(ImageFilter.GaussianBlur(blur))

    base.paste(item, position, item)


def make_background(width, height, latin_path):
    """پس‌زمینه فانتزی: گرادیانت، نورهای رنگی، اسکناس و سکه محو"""

    import random
    import math

    rnd = random.Random(2026)

    base = _vertical_gradient(
        width,
        height,
        [
            (0.00, (12, 14, 46)),
            (0.35, (34, 14, 62)),
            (0.70, (10, 30, 56)),
            (1.00, (6, 8, 20)),
        ]
    )

    # ---------- نورهای رنگی بزرگ ----------
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)

    orbs = [
        (150, 220, 260, (140, 70, 255, 150)),
        (1080, 420, 300, (0, 205, 205, 110)),
        (200, 800, 280, (255, 120, 190, 100)),
        (1000, 1150, 300, (255, 175, 50, 120)),
        (500, 1380, 260, (90, 120, 255, 120)),
    ]

    for (x, y, r, color) in orbs:
        gd.ellipse((x - r, y - r, x + r, y + r), fill=color)

    glow = glow.filter(ImageFilter.GaussianBlur(110))

    base = Image.alpha_composite(base, glow)

    # ---------- اسکناس‌های دلاری فانتزی ----------
    bill = _make_bill(560, 270, latin_path)

    _paste_soft(base, bill, (-140, 330), 22, 0.30)
    _paste_soft(base, bill, (690, 930), -17, 0.30)
    _paste_soft(base, bill, (560, 120), 8, 0.16, blur=2.5)

    # ---------- سکه‌های شناور ----------
    for (size, x, y, ang, op) in [
        (170, 980, 190, 15, 0.45),
        (120, 40, 1010, -10, 0.40),
        (210, 930, height - 330, 20, 0.35),
        (90, 360, 250, 0, 0.30),
    ]:

        coin = _make_coin(size, latin_path)

        _paste_soft(base, coin, (x, y), ang, op, blur=1.5)

    # ---------- حباب‌های نور (bokeh) ----------
    bokeh = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bokeh)

    palette = [
        (255, 215, 120), (150, 120, 255),
        (90, 230, 230), (255, 130, 200),
    ]

    for _ in range(55):

        r = rnd.randint(6, 34)
        x = rnd.randint(0, width)
        y = rnd.randint(0, height)
        c = rnd.choice(palette)

        bd.ellipse(
            (x - r, y - r, x + r, y + r),
            fill=c + (rnd.randint(25, 70),),
            outline=c + (rnd.randint(50, 110),),
            width=2
        )

    bokeh = bokeh.filter(ImageFilter.GaussianBlur(1.6))

    base = Image.alpha_composite(base, bokeh)

    # ---------- ستاره‌های ریز ----------
    stars = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stars)

    for _ in range(90):

        x = rnd.randint(0, width)
        y = rnd.randint(0, height)
        s = rnd.randint(3, 9)
        a = rnd.randint(110, 230)

        sd.line((x - s, y, x + s, y), fill=(255, 235, 170, a), width=1)
        sd.line((x, y - s, x, y + s), fill=(255, 235, 170, a), width=1)

    base = Image.alpha_composite(base, stars)

    # ---------- کمی تیره‌کردن برای خوانایی ----------
    shade = Image.new("RGBA", (width, height), (0, 0, 0, 60))

    return Image.alpha_composite(base, shade)


def _draw_sparkline(draw, points, x0, y0, x1, y1):

    GOLD_DARK = (150, 115, 40)

    if len(points) < 2:

        # خط نقطه‌چین تزئینی تا وقتی تاریخچه کافی نیست
        x = x0

        while x < x1:
            draw.line((x, (y0 + y1) // 2, x + 6, (y0 + y1) // 2),
                      fill=GOLD_DARK, width=3)
            x += 14

        draw.ellipse(
            (x1 - 6, (y0 + y1) // 2 - 6, x1 + 6, (y0 + y1) // 2 + 6),
            fill=(230, 184, 74)
        )

        return

    low = min(points)
    high = max(points)

    span = (high - low) or 1

    color = (
        (40, 220, 90) if points[-1] > points[0]
        else (240, 55, 55) if points[-1] < points[0]
        else (230, 184, 74)
    )

    coords = []

    for i, value in enumerate(points):

        x = x0 + (x1 - x0) * i / (len(points) - 1)

        y = y1 - (y1 - y0) * (value - low) / span

        coords.append((x, y))

    draw.line(coords, fill=color, width=4, joint="curve")

    ex, ey = coords[-1]

    draw.ellipse((ex - 6, ey - 6, ex + 6, ey + 6), fill=color)


BADGE_COLORS = {
    "طلای ۱۸ عیار": (240, 190, 70),
    "سکه امامی": (255, 205, 90),
    "نقره ۹۹۹": (205, 210, 225),
    "اونس جهانی طلا": (255, 220, 110),
    "دلار": (90, 200, 120),
    "یورو": (80, 140, 255),
    "پوند": (225, 95, 130),
    "bitcoin": (247, 147, 26),
    "ethereum": (130, 140, 235),
    "notcoin": (70, 175, 250),
}


def draw_footer_tag(draw, tag, center, font_path, latin_path, max_width=420):
    """نوشتن آیدی/لینک کانال پایین عکس؛ اندازه فونت خودکار کم می‌شود تا جا شود"""

    is_ascii = all(ord(c) < 128 for c in tag)

    if is_ascii and latin_path:
        path, text = latin_path, tag
    elif is_ascii:
        path, text = font_path, fa("کانال رسمی قیمت لحظه‌ای")
    else:
        path, text = font_path, fa(tag)

    size = 38

    font = ImageFont.truetype(path, size)

    while size > 14 and draw.textlength(text, font=font) > max_width:

        size -= 2

        font = ImageFont.truetype(path, size)

    draw.text(center, text, font=font, fill=(230, 184, 74), anchor="mm")


def make_background_aurora(width, height, latin_path):
    """نمایه فانتزی دوم: شفق قطبی، ماه، الماس‌های شناور و سکه‌های محو"""

    import random
    import math

    rnd = random.Random(77)

    base = _vertical_gradient(
        width,
        height,
        [
            (0.00, (5, 16, 34)),
            (0.40, (8, 42, 60)),
            (0.75, (30, 16, 66)),
            (1.00, (9, 7, 28)),
        ]
    )

    # ---------- روبان‌های شفق ----------
    ribbons = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ribbons)

    for (y0, amp, wl, color, wd, phase) in [
        (250, 90, 420, (0, 235, 190, 150), 110, 0.0),
        (560, 120, 520, (150, 90, 255, 140), 130, 1.7),
        (930, 110, 380, (255, 90, 190, 120), 120, 3.1),
        (1270, 100, 460, (0, 190, 255, 120), 110, 4.4),
    ]:

        points = [
            (
                x,
                y0
                + amp * math.sin(x / wl * 2 * math.pi + phase)
                + 35 * math.sin(x / 140 + phase * 2)
            )
            for x in range(-60, width + 80, 20)
        ]

        rd.line(points, fill=color, width=wd, joint="curve")

    ribbons = ribbons.filter(ImageFilter.GaussianBlur(60))

    base = Image.alpha_composite(base, ribbons)

    # ---------- ماه درخشان ----------
    moon = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)

    md.ellipse((920, 100, 1100, 280), fill=(255, 248, 225, 255))

    halo = moon.filter(ImageFilter.GaussianBlur(45))

    base = Image.alpha_composite(base, halo)

    moon = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)

    md.ellipse((945, 125, 1075, 255), fill=(255, 248, 225, 150))

    for (cx, cy, r) in [(990, 170, 14), (1035, 205, 10), (1010, 230, 8)]:

        md.ellipse(
            (cx - r, cy - r, cx + r, cy + r),
            fill=(225, 215, 190, 110)
        )

    base = Image.alpha_composite(base, moon)

    # ---------- الماس‌های شناور ----------
    gems = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gems)

    palette = [
        (120, 255, 226), (200, 150, 255),
        (255, 140, 210), (130, 210, 255),
    ]

    for _ in range(18):

        cx = rnd.randint(0, width)
        cy = rnd.randint(0, height)
        r = rnd.randint(18, 55)
        c = rnd.choice(palette)

        poly = [
            (cx, cy - r * 1.3), (cx + r, cy),
            (cx, cy + r * 1.3), (cx - r, cy),
        ]

        gd.polygon(
            poly,
            fill=c + (rnd.randint(25, 60),),
            outline=c + (150,)
        )

        gd.line((cx - r, cy, cx + r, cy), fill=c + (100,), width=1)
        gd.line((cx, cy - r * 1.3, cx, cy + r * 1.3),
                fill=c + (100,), width=1)

    gems = gems.filter(ImageFilter.GaussianBlur(1.1))

    base = Image.alpha_composite(base, gems)

    # ---------- سکه‌های محو ----------
    for (size, x, y, ang, op) in [
        (130, 60, 1130, 12, 0.35),
        (160, 1000, height - 470, -15, 0.30),
        (90, 480, 270, 5, 0.25),
    ]:

        _paste_soft(
            base,
            _make_coin(size, latin_path),
            (x, y), ang, op, blur=1.5
        )

    # ---------- ستاره‌ها ----------
    stars = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stars)

    for _ in range(110):

        x = rnd.randint(0, width)
        y = rnd.randint(0, height)
        s = rnd.randint(2, 8)
        a = rnd.randint(110, 230)

        sd.line((x - s, y, x + s, y), fill=(235, 255, 250, a), width=1)
        sd.line((x, y - s, x, y + s), fill=(235, 255, 250, a), width=1)

    base = Image.alpha_composite(base, stars)

    shade = Image.new("RGBA", (width, height), (0, 0, 0, 45))

    return Image.alpha_composite(base, shade)


def build_image_minimal(prices):
    """نمایه ۲: فقط اسم ارزها و قیمت‌ها (بدون نمودار)، کارت‌های دو ستونه"""

    if not IMAGE_LIBS_OK:
        logger.error(
            "Pillow / arabic-reshaper / python-bidi not installed."
        )
        return None

    font_path = find_font()

    if font_path is None:
        logger.error("No Persian font found.")
        return None

    latin_path = find_latin_font()

    now = datetime.now(TIMEZONE)

    W = 1200
    CARD_W = 545
    CARD_H = 150
    GAP = 30
    TOP = 330

    items = [
        ("طلای ۱۸ عیار", "طلای ۱۸ عیار", False),
        ("سکه امامی", "سکه امامی", False),
        ("نقره ۹۹۹", "نقره ۹۹۹", False),
        ("اونس جهانی طلا", "اونس جهانی طلا", True),
        ("دلار", "دلار آمریکا", False),
        ("یورو", "یورو", False),
        ("پوند", "پوند انگلیس", False),
        ("bitcoin", "بیت‌کوین", False),
        ("ethereum", "اتریوم", False),
        ("notcoin", "نات‌کوین", False),
    ]

    rows_count = (len(items) + 1) // 2

    H = TOP + rows_count * (CARD_H + GAP) + 150

    MINT = (130, 255, 226)
    GOLD = (240, 196, 90)
    WHITE = (248, 250, 252)

    PANEL = (6, 18, 38, 170)
    CARD = (8, 26, 50, 165)

    img = make_background_aurora(W, H, latin_path)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    od.rounded_rectangle(
        (40, 40, W - 40, 130), radius=30,
        fill=PANEL, outline=MINT, width=3
    )

    od.rounded_rectangle(
        (40, 160, W - 40, 280), radius=36,
        fill=PANEL, outline=GOLD, width=4
    )

    for index in range(len(items)):

        row = index // 2
        col = index % 2

        x1 = W - 40 - col * (CARD_W + GAP)
        x0 = x1 - CARD_W
        y = TOP + row * (CARD_H + GAP)

        od.rounded_rectangle(
            (x0, y, x1, y + CARD_H), radius=34,
            fill=CARD, outline=(110, 240, 220, 150), width=2
        )

        od.rounded_rectangle(
            (x0 + 7, y + 7, x1 - 7, y + CARD_H - 7), radius=28,
            outline=(255, 255, 255, 30), width=1
        )

    od.rounded_rectangle(
        (W - 540, H - 110, W - 40, H - 40), radius=30,
        fill=PANEL, outline=MINT, width=3
    )

    od.rounded_rectangle(
        (40, H - 110, 500, H - 40), radius=30,
        fill=PANEL, outline=MINT, width=3
    )

    img = Image.alpha_composite(img, overlay)

    draw = ImageDraw.Draw(img)

    f_big = ImageFont.truetype(font_path, 64)
    f_head = ImageFont.truetype(font_path, 34)
    f_name = ImageFont.truetype(font_path, 36)
    f_price = ImageFont.truetype(font_path, 50)
    f_price_small = ImageFont.truetype(font_path, 40)
    f_unit = ImageFont.truetype(font_path, 28)
    f_foot = ImageFont.truetype(font_path, 25)

    draw.text((W - 80, 85), fa("تهران"),
              font=f_head, fill=MINT, anchor="rm")

    draw.text((W // 2, 85),
              to_persian_digits(now.strftime("%H:%M:%S")),
              font=f_head, fill=MINT, anchor="mm")

    draw.text(
        (80, 85),
        fa(f"{get_jalali_weekday(now)} {get_jalali_date(now)}"),
        font=f_head, fill=MINT, anchor="lm"
    )

    draw.text((W // 2, 220),
              fa("نرخ لحظه‌ای طلا، دلار، سکه"),
              font=f_big, fill=GOLD, anchor="mm")

    for index, (key, title, is_dollar) in enumerate(items):

        row = index // 2
        col = index % 2

        x1 = W - 40 - col * (CARD_W + GAP)
        x0 = x1 - CARD_W
        y = TOP + row * (CARD_H + GAP)

        draw.text((x1 - 34, y + 46), fa(title),
                  font=f_name, fill=MINT, anchor="rm")

        value = prices.get(key)

        if value is None:

            draw.text((x1 - 34, y + 106), "—",
                      font=f_price, fill=WHITE, anchor="rm")

            continue

        price_text = (
            format_dollar(value) if is_dollar
            else format_toman(value)
        )

        price_font = f_price

        if draw.textlength(price_text, font=f_price) > CARD_W - 190:
            price_font = f_price_small

        draw.text((x1 - 34, y + 106), price_text,
                  font=price_font, fill=WHITE, anchor="rm")

        draw.text(
            (x0 + 34, y + 110),
            fa("دلار" if is_dollar else "تومان"),
            font=f_unit, fill=GOLD, anchor="lm"
        )

    draw.text(
        (W - 290, H - 75),
        fa("قیمت‌ها به تومان؛ اونس به دلار"),
        font=f_foot, fill=MINT, anchor="mm"
    )

    draw_footer_tag(
        draw, CHANNEL_USERNAME, (270, H - 75),
        font_path, latin_path
    )

    buffer = io.BytesIO()

    img.convert("RGB").save(buffer, format="PNG")

    return buffer.getvalue()


def build_image(prices):
    """ساخت عکس کارت قیمت‌ها. خروجی: bytes فایل PNG"""

    if IMAGE_STYLE == "minimal":
        return build_image_minimal(prices)

    if not IMAGE_LIBS_OK:
        logger.error(
            "Pillow / arabic-reshaper / python-bidi not installed."
        )
        return None

    font_path = find_font()

    if font_path is None:
        logger.error(
            "No Persian font found. Put Vazirmatn-Bold.ttf "
            "next to the script or set FONT_PATH."
        )
        return None

    latin_path = find_latin_font()

    now = datetime.now(TIMEZONE)

    W = 1200
    ROW_H = 84
    GAP = 12
    TOP = 330

    # (کلید قیمت، عنوان، دلاری است؟)
    rows = [
        ("طلای ۱۸ عیار", "طلای ۱۸ عیار", False),
        ("سکه امامی", "سکه امامی", False),
        ("نقره ۹۹۹", "نقره ۹۹۹", False),
        ("اونس جهانی طلا", "اونس جهانی طلا", True),
        ("دلار", "دلار آمریکا", False),
        ("یورو", "یورو", False),
        ("پوند", "پوند انگلیس", False),
        ("bitcoin", "بیت‌کوین", False),
        ("ethereum", "اتریوم", False),
        ("notcoin", "نات‌کوین", False),
    ]

    H = TOP + len(rows) * (ROW_H + GAP) + 150

    GOLD = (230, 184, 74)
    GOLD_DARK = (150, 115, 40)
    WHITE = (245, 245, 245)
    GREEN = (40, 220, 90)
    RED = (240, 55, 55)

    PANEL = (8, 8, 18, 185)

    img = make_background(W, H, latin_path)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # ---------- پنل‌های شفاف ----------
    od.rounded_rectangle(
        (40, 40, W - 40, 130), radius=30,
        fill=PANEL, outline=GOLD, width=3
    )

    od.rounded_rectangle(
        (40, 160, W - 40, 280), radius=36,
        fill=PANEL, outline=GOLD, width=4
    )

    y = TOP

    for _ in rows:

        od.rounded_rectangle(
            (40, y, W - 40, y + ROW_H), radius=24,
            fill=PANEL, outline=GOLD_DARK, width=2
        )

        y += ROW_H + GAP

    od.rounded_rectangle(
        (W - 540, H - 110, W - 40, H - 40), radius=30,
        fill=PANEL, outline=GOLD, width=3
    )

    od.rounded_rectangle(
        (40, H - 110, 500, H - 40), radius=30,
        fill=PANEL, outline=GOLD, width=3
    )

    img = Image.alpha_composite(img, overlay)

    draw = ImageDraw.Draw(img)

    f_big = ImageFont.truetype(font_path, 64)
    f_head = ImageFont.truetype(font_path, 34)
    f_name = ImageFont.truetype(font_path, 36)
    f_name_row = ImageFont.truetype(font_path, 34)
    f_price = ImageFont.truetype(font_path, 44)
    f_unit = ImageFont.truetype(font_path, 28)
    f_small = ImageFont.truetype(font_path, 28)
    f_foot = ImageFont.truetype(font_path, 25)
    f_price_small = ImageFont.truetype(font_path, 36)

    if latin_path:
        f_latin = ImageFont.truetype(latin_path, 28)
        f_latin_big = ImageFont.truetype(latin_path, 38)
    else:
        f_latin = ImageFont.truetype(font_path, 28)
        f_latin_big = None

    # ---------- نوار بالا ----------
    draw.text((W - 80, 85), fa("تهران"),
              font=f_head, fill=GOLD, anchor="rm")

    draw.text((W // 2, 85),
              to_persian_digits(now.strftime("%H:%M:%S")),
              font=f_head, fill=GOLD, anchor="mm")

    date_line = (
        f"{get_jalali_weekday(now)} "
        f"{get_jalali_date(now)}"
    )

    draw.text((80, 85), fa(date_line),
              font=f_head, fill=GOLD, anchor="lm")

    # ---------- عنوان ----------
    draw.text((W // 2, 220),
              fa("نرخ لحظه‌ای طلا، دلار، سکه"),
              font=f_big, fill=GOLD, anchor="mm")

    # ---------- ردیف‌ها ----------
    y = TOP

    for key, title, is_dollar in rows:

        value = prices.get(key)

        cy = y + ROW_H // 2

        # نشان رنگی سمت راست
        badge = BADGE_COLORS.get(key, GOLD)

        bx = W - 85

        draw.ellipse((bx - 24, cy - 24, bx + 24, cy + 24),
                     fill=badge)

        draw.ellipse((bx - 15, cy - 15, bx + 15, cy + 15),
                     outline=(255, 255, 255), width=2)

        # نام
        draw.text((W - 130, cy), fa(title),
                  font=f_name_row, fill=WHITE, anchor="rm")

        if value is None:

            draw.text((W // 2, cy), "—",
                      font=f_price, fill=WHITE, anchor="mm")

        else:

            price_text = (
                format_dollar(value) if is_dollar
                else format_toman(value)
            )

            price_right = 770

            price_font = f_price

            if draw.textlength(price_text, font=f_price) > 290:
                price_font = f_price_small

            draw.text((price_right, cy), price_text,
                      font=price_font, fill=WHITE, anchor="rm")

            price_width = draw.textlength(price_text, font=price_font)

            unit = "دلار" if is_dollar else "تومان"

            draw.text(
                (price_right - price_width - 16, cy),
                fa(unit),
                font=f_unit,
                fill=GOLD,
                anchor="rm"
            )

            # نمودار کوچک + درصد تغییر (سمت چپ ردیف)
            history = [
                float(v) for v in PRICE_HISTORY.get(key, [])
            ] + [float(value)]

            _draw_sparkline(
                draw, history,
                70, cy - 16, 175, cy + 16
            )

            previous = PRICE_HISTORY.get(key)

            if previous:

                old = float(previous[-1])

                if old:

                    pct = (float(value) - old) / old * 100

                    if abs(pct) >= 0.005:

                        color = GREEN if pct > 0 else RED

                        tx = 195

                        if pct > 0:
                            tri = [(tx, cy + 9), (tx + 24, cy + 9),
                                   (tx + 12, cy - 11)]
                        else:
                            tri = [(tx, cy - 9), (tx + 24, cy - 9),
                                   (tx + 12, cy + 11)]

                        draw.polygon(tri, fill=color)

                        draw.text(
                            (tx + 34, cy),
                            f"{abs(pct):.2f}%",
                            font=f_latin,
                            fill=color,
                            anchor="lm"
                        )

        y += ROW_H + GAP

    # ---------- پایین عکس ----------
    draw.text(
        (W - 290, H - 75),
        fa("قیمت‌ها به تومان؛ اونس به دلار"),
        font=f_foot, fill=GOLD, anchor="mm"
    )

    draw_footer_tag(
        draw, CHANNEL_USERNAME, (270, H - 75),
        font_path, latin_path
    )

    buffer = io.BytesIO()

    img.convert("RGB").save(buffer, format="PNG")

    return buffer.getvalue()


# تاریخچه قیمت‌ها برای نمودار کوچک (آخرین ۱۲ گزارش)
PRICE_HISTORY = {}


def remember_prices(prices):
    """ذخیره قیمت‌ها برای محاسبه تغییرات گزارش بعدی"""

    for key, value in prices.items():

        if value is not None:

            LAST_PRICES[key] = value

            history = PRICE_HISTORY.setdefault(key, [])

            history.append(value)

            del history[:-12]


# ============================================================
# PUBLISH MARKET REPORT
# ============================================================

def _publish_market_report_impl():

    logger.info("Preparing market report...")

    try:

        prices = collect_market_data()

        if prices is None:

            logger.error(
                "Market report cancelled: "
                "one or more prices are unavailable."
            )

            return False

        success = False

        # ---------- ارسال عکس + کپشن ----------
        if IMAGE_REPORT_ENABLED:

            try:

                image_bytes = build_image(prices)

                if image_bytes:

                    caption = build_caption(prices)

                    logger.info(
                        "Sending market image to channel..."
                    )

                    success = send_image(
                        CHANNEL_ID,
                        image_bytes,
                        caption
                    )

            except Exception:

                logger.exception(
                    "Image report error."
                )

                success = False

            if not success:

                logger.warning(
                    "Image report failed."
                )

        # ---------- ارسال متن (حالت قبلی) ----------
        if not success and (
            TEXT_FALLBACK_ENABLED
            or not IMAGE_REPORT_ENABLED
        ):

            message = build_message(prices)

            logger.info(
                "Sending market report to channel..."
            )

            success = send_message(
                CHANNEL_ID,
                message
            )

        if success:

            remember_prices(prices)

            logger.info(
                "MARKET REPORT PUBLISHED SUCCESSFULLY."
            )

            return True

        logger.error(
            "MARKET REPORT COULD NOT BE SENT."
        )

        return False

    except Exception:

        logger.exception(
            "Market report publishing error."
        )

        return False


# ============================================================
# WORKING HOURS
# ============================================================

def is_active(now=None):

    if now is None:
        now = datetime.now(TIMEZONE)

    current_time = now.time()

    start_time = datetime_time(
        START_HOUR,
        START_MINUTE
    )

    end_time = datetime_time(
        END_HOUR,
        END_MINUTE
    )

    return start_time <= current_time < end_time


# ============================================================
# SCHEDULE CHECK
# ============================================================

def is_scheduled_time(now=None):

    if now is None:
        now = datetime.now(TIMEZONE)

    return (
        is_active(now)
        and now.minute in SEND_MINUTES
    )


def get_current_slot(now=None):

    if now is None:
        now = datetime.now(TIMEZONE)

    return (
        now.year,
        now.month,
        now.day,
        now.hour,
        now.minute
    )


# ============================================================
# STARTUP LOG
# ============================================================

def print_startup_information():

    logger.info("=" * 50)
    logger.info("TELEGRAM MARKET BOT STARTED")
    logger.info("CHANNEL: %s", CHANNEL_USERNAME)
    logger.info("TIMEZONE: ASIA/TEHRAN")
    logger.info("SCHEDULE: EVERY 20 MINUTES")
    logger.info("START: 08:00")
    logger.info("END: 23:30")
    logger.info("LAST SCHEDULED REPORT: 23:20")
    logger.info("STARTUP REPORT: ENABLED")
    logger.info("JALALI DATE: ENABLED")
    logger.info(
        "CURRENCIES, GOLD, COIN, SILVER, OUNCE: ENABLED"
    )
    logger.info(
        "BITCOIN, ETHEREUM, NOTCOIN: ENABLED"
    )
    logger.info(
        "CRYPTO SOURCE: COINGECKO + TGJU FALLBACK"
    )
    logger.info(
        "IMAGE REPORT: %s | IMAGE LIBS: %s",
        "ENABLED" if IMAGE_REPORT_ENABLED else "DISABLED",
        "OK" if IMAGE_LIBS_OK else "MISSING"
    )
    logger.info("CHANNEL TAG: %s", CHANNEL_USERNAME)
    logger.info(
        "TELEGRAM ROUTE: %s",
        "PROXY" if TELEGRAM_PROXIES else (
            "DIRECT" if TELEGRAM_API_BASE == "https://api.telegram.org"
            else "CUSTOM RELAY"
        )
    )
    logger.info("=" * 50)


# ============================================================
# OWNER / ADMIN CHAT PANEL
# مالک و ادمین‌ها در چت خصوصی ربات تنظیمات را مدیریت می‌کنند؛
# به بقیه افراد پیام «اشتراک پولی» ارسال می‌شود.
# ============================================================

BOT_INFO = {}

# وضعیت گفتگوی هر کاربر پنل: user_id -> عمل در حال انجام
PANEL_STATE = {}

BTN_CHANNEL = "📢 تغییر کانال انتشار"
BTN_TAG = "🏷 تغییر آیدی/لینک روی عکس"
BTN_STYLE = "🎨 تغییر نمایه تصویر"
BTN_PREVIEW = "👁 پیش‌نمایش تصویر"
BTN_STATUS = "📋 تنظیمات فعلی"
BTN_SEND = "📤 ارسال فوری گزارش"
BTN_ADMINS = "👥 مدیریت ادمین‌ها"
BTN_ADMIN_ADD = "➕ افزودن ادمین"
BTN_ADMIN_REMOVE = "➖ حذف ادمین"
BTN_ADMIN_LIST = "📃 لیست ادمین‌ها"
BTN_BACK = "↩️ بازگشت"
BTN_CANCEL = "❌ انصراف"
BTN_IMAGE_PREFIX = "🖼 تصویر:"
BTN_POWER_PREFIX = "⏻ ربات:"
BTN_STYLE_CLASSIC = "🎨 نمایه ۱: کلاسیک با نمودار"
BTN_STYLE_MINIMAL = "🎨 نمایه ۲: فانتزی ساده"

STYLE_LABELS = {
    "classic": "نمایه ۱ (کلاسیک با نمودار)",
    "minimal": "نمایه ۲ (فانتزی ساده، بدون نمودار)",
}


def _settings_path():

    try:
        base = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        base = os.getcwd()

    return os.path.join(base, SETTINGS_FILE)


def load_settings():
    """خواندن تنظیماتی که از داخل چت ربات ذخیره شده است"""

    global CHANNEL_ID, CHANNEL_USERNAME, ADMIN_IDS
    global BOT_ENABLED, IMAGE_REPORT_ENABLED, IMAGE_STYLE

    path = _settings_path()

    if not os.path.exists(path):
        return

    try:

        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if data.get("channel_id"):
            CHANNEL_ID = str(data["channel_id"])

        if data.get("channel_tag"):
            CHANNEL_USERNAME = str(data["channel_tag"])

        if isinstance(data.get("admins"), list):
            ADMIN_IDS = [str(x) for x in data["admins"]]

        if isinstance(data.get("bot_enabled"), bool):
            BOT_ENABLED = data["bot_enabled"]

        if isinstance(data.get("image_enabled"), bool):
            IMAGE_REPORT_ENABLED = data["image_enabled"]

        if data.get("image_style") in STYLE_LABELS:
            IMAGE_STYLE = data["image_style"]

        logger.info("Settings loaded from %s", path)

    except Exception:

        logger.exception("Could not load settings file.")


def save_settings():

    try:

        with open(_settings_path(), "w", encoding="utf-8") as file:

            json.dump(
                {
                    "channel_id": CHANNEL_ID,
                    "channel_tag": CHANNEL_USERNAME,
                    "admins": [str(x) for x in ADMIN_IDS],
                    "bot_enabled": BOT_ENABLED,
                    "image_enabled": IMAGE_REPORT_ENABLED,
                    "image_style": IMAGE_STYLE,
                },
                file,
                ensure_ascii=False,
                indent=2
            )

        return True

    except Exception:

        logger.exception("Could not save settings file.")

        return False


def is_owner(user_id):

    return str(user_id) == str(OWNER_CHAT_ID).strip()


def is_admin(user_id):

    return is_owner(user_id) or str(user_id) in [
        str(x) for x in ADMIN_IDS
    ]


def panel_keyboard(user_id, mode="main"):

    if mode == "pending":
        rows = [[{"text": BTN_CANCEL}]]

    elif mode == "admins":
        rows = [
            [{"text": BTN_ADMIN_ADD}],
            [{"text": BTN_ADMIN_REMOVE}, {"text": BTN_ADMIN_LIST}],
            [{"text": BTN_BACK}],
        ]

    elif mode == "styles":
        rows = [
            [{"text": BTN_STYLE_CLASSIC}],
            [{"text": BTN_STYLE_MINIMAL}],
            [{"text": BTN_CANCEL}],
        ]

    else:

        image_label = (
            f"{BTN_IMAGE_PREFIX} "
            f"{'روشن ✅' if IMAGE_REPORT_ENABLED else 'خاموش ⛔'}"
        )

        power_label = (
            f"{BTN_POWER_PREFIX} "
            f"{'روشن ✅' if BOT_ENABLED else 'خاموش ⛔'}"
        )

        rows = [
            [{"text": power_label}, {"text": image_label}],
            [{"text": BTN_CHANNEL}, {"text": BTN_TAG}],
            [{"text": BTN_STYLE}, {"text": BTN_PREVIEW}],
            [{"text": BTN_STATUS}, {"text": BTN_SEND}],
        ]

        if is_owner(user_id):
            rows.append([{"text": BTN_ADMINS}])

    return {"keyboard": rows, "resize_keyboard": True}


def panel_reply(chat_id, user_id, text, mode="main"):

    send_message(
        chat_id,
        text,
        reply_markup=panel_keyboard(user_id, mode)
    )


def normalize_chat_input(text):
    """
    ورودی کانال را به @username یا آیدی عددی تبدیل می‌کند.
    لینک دعوت خصوصی (t.me/+...) پشتیبانی نمی‌شود.
    """

    text = (text or "").strip()

    if re.fullmatch(r"-?\d{5,20}", text):
        return text

    if "t.me/" in text:

        part = text.split("t.me/", 1)[1]

        part = part.split("?", 1)[0].strip("/")

        first = part.split("/", 1)[0]

        if first.startswith("+") or first.lower() == "joinchat":
            return None

        text = first

    text = text.lstrip("@")

    if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{3,31}", text):
        return "@" + text

    return None


def extract_forwarded_chat(message):

    origin = message.get("forward_origin")

    if origin and origin.get("type") == "channel":
        return origin.get("chat", {}).get("id")

    old = message.get("forward_from_chat")

    if old:
        return old.get("id")

    return None


def extract_user_id(message):
    """آیدی عددی کاربر از متن یا پیام فورواردشده؛ (آیدی، پیام خطا)"""

    origin = message.get("forward_origin")

    if origin:

        if origin.get("type") == "user":
            return origin["sender_user"]["id"], None

        if origin.get("type") == "hidden_user":
            return None, (
                "❌ این کاربر فوروارد را مخفی کرده است. "
                "آیدی عددی‌اش را بفرست (از @userinfobot می‌توانی بگیری)."
            )

    old = message.get("forward_from")

    if old:
        return old.get("id"), None

    match = re.fullmatch(
        r"\d{5,15}",
        (message.get("text") or "").strip()
    )

    if match:
        return int(match.group(0)), None

    return None, (
        "❌ آیدی عددی معتبر نیست. آیدی عددی کاربر را بفرست "
        "یا یک پیام از او فوروارد کن."
    )


def verify_channel(chat_ref):
    """بررسی وجود کانال و ادمین بودن ربات. خروجی: (موفق؟، اطلاعات یا پیام خطا)"""

    chat = telegram_request("getChat", {"chat_id": chat_ref})

    if not chat or not chat.get("ok"):

        return False, (
            "❌ این کانال پیدا نشد. آیدی را درست بفرست "
            "و مطمئن شو ربات داخل آن عضو و ادمین است."
        )

    info = chat["result"]

    if not BOT_INFO.get("id"):

        me = telegram_request("getMe")

        if me and me.get("ok"):
            BOT_INFO.update(me.get("result") or {})

    member = telegram_request(
        "getChatMember",
        {"chat_id": info["id"], "user_id": BOT_INFO.get("id")}
    )

    if not member or not member.get("ok"):

        return False, "❌ نتوانستم وضعیت ربات را در این کانال بررسی کنم."

    result = member["result"]

    status = result.get("status")

    if status not in ("administrator", "creator"):

        return False, (
            "❌ ربات در این کانال ادمین نیست. اول ربات را ادمین "
            "کانال کن (با اجازه ارسال پیام) و دوباره امتحان کن."
        )

    if (
        status == "administrator"
        and info.get("type") == "channel"
        and not result.get("can_post_messages", False)
    ):

        return False, (
            "❌ ربات اجازه «ارسال پیام» در این کانال را ندارد. "
            "دسترسی‌اش را فعال کن و دوباره امتحان کن."
        )

    return True, info


def apply_channel(info):
    """اتصال ربات به کانال جدید و ذخیره تنظیمات"""

    global CHANNEL_ID, CHANNEL_USERNAME

    CHANNEL_ID = str(info["id"])

    username = info.get("username")

    lines = [
        "✅ کانال انتشار عوض شد.",
        f"📢 {info.get('title', '')}",
    ]

    if username:

        CHANNEL_USERNAME = "@" + username

        lines.append(
            f"🏷 آیدی روی عکس و کپشن هم شد: {CHANNEL_USERNAME}"
        )

    else:

        lines.append(
            "ℹ️ این کانال آیدی عمومی ندارد؛ آیدی روی عکس تغییر نکرد. "
            "اگر خواستی با دکمه «تغییر آیدی/لینک روی عکس» عوضش کن."
        )

    save_settings()

    lines.append("برای تست، «پیش‌نمایش» یا «ارسال فوری گزارش» را بزن.")

    return "\n".join(lines)


def show_status(user_id):

    lines = [
        "📋 تنظیمات فعلی",
        "",
        f"⏻ ربات: {'روشن' if BOT_ENABLED else 'خاموش'}",
        f"🖼 ارسال تصویر: {'روشن' if IMAGE_REPORT_ENABLED else 'خاموش'}",
        f"🎨 نمایه تصویر: {STYLE_LABELS.get(IMAGE_STYLE, IMAGE_STYLE)}",
        f"📢 کانال انتشار: {CHANNEL_ID}",
        f"🏷 آیدی/لینک روی عکس و کپشن: {CHANNEL_USERNAME}",
    ]

    if is_owner(user_id):
        lines.append(f"👥 تعداد ادمین‌ها: {len(ADMIN_IDS)}")

    return "\n".join(lines)


def handle_panel_message(message):
    """پیام مالک یا ادمین"""

    user_id = message["from"]["id"]

    chat_id = message["chat"]["id"]

    owner = is_owner(user_id)

    text = (message.get("text") or "").strip()

    action = PANEL_STATE.get(user_id)

    def reply(body, mode="main"):
        panel_reply(chat_id, user_id, body, mode)

    global CHANNEL_USERNAME, ADMIN_IDS
    global BOT_ENABLED, IMAGE_REPORT_ENABLED, IMAGE_STYLE

    # ---------- دستورهای عمومی ----------
    if text in ("/start", "/menu"):

        PANEL_STATE.pop(user_id, None)

        reply(
            "سلام 👋 این پنل مدیریت ربات قیمت است و فقط برای "
            "مالک و ادمین‌ها فعال است.\n"
            "یکی از گزینه‌های زیر را انتخاب کنید."
        )

        return

    if text in (BTN_CANCEL, "/cancel"):

        PANEL_STATE.pop(user_id, None)

        reply("انصراف داده شد.")

        return

    if text == BTN_BACK:

        PANEL_STATE.pop(user_id, None)

        reply("منوی اصلی.")

        return

    if text == BTN_STATUS:

        PANEL_STATE.pop(user_id, None)

        reply(show_status(user_id))

        return

    # ---------- روشن/خاموش ----------
    if text.startswith(BTN_POWER_PREFIX):

        PANEL_STATE.pop(user_id, None)

        BOT_ENABLED = not BOT_ENABLED

        save_settings()

        reply(
            "✅ ربات روشن شد؛ گزارش‌ها طبق زمان‌بندی ارسال می‌شوند."
            if BOT_ENABLED else
            "⛔ ربات خاموش شد؛ ارسال خودکار گزارش‌ها متوقف است. "
            "پنل همچنان کار می‌کند."
        )

        return

    if text.startswith(BTN_IMAGE_PREFIX):

        PANEL_STATE.pop(user_id, None)

        IMAGE_REPORT_ENABLED = not IMAGE_REPORT_ENABLED

        save_settings()

        reply(
            "✅ ارسال تصویر روشن شد."
            if IMAGE_REPORT_ENABLED else
            "⛔ ارسال تصویر خاموش شد؛ گزارش‌ها به‌صورت پیام متنی ارسال می‌شوند."
        )

        return

    # ---------- ارسال فوری / پیش‌نمایش ----------
    if text == BTN_SEND:

        PANEL_STATE.pop(user_id, None)

        reply("⏳ در حال ساخت و ارسال گزارش...")

        ok = publish_market_report()

        reply(
            "✅ گزارش در کانال ارسال شد." if ok
            else "❌ ارسال گزارش ناموفق بود. لاگ سرور را ببین."
        )

        return

    if text == BTN_PREVIEW:

        PANEL_STATE.pop(user_id, None)

        reply("⏳ در حال ساخت پیش‌نمایش (فقط برای شما)...")

        prices = collect_market_data()

        image_bytes = build_image(prices) if prices else None

        if not image_bytes:

            reply(
                "❌ ساخت تصویر ناموفق بود (قیمت‌ها، فونت یا کتابخانه‌ها). "
                "لاگ سرور را ببین."
            )

            return

        send_image(chat_id, image_bytes, build_caption(prices))

        return

    # ---------- نمایه تصویر ----------
    if text == BTN_STYLE:

        PANEL_STATE[user_id] = "pick_style"

        reply(
            f"نمایه فعلی: {STYLE_LABELS.get(IMAGE_STYLE, IMAGE_STYLE)}\n"
            "یکی را انتخاب کن:",
            "styles"
        )

        return

    if action == "pick_style":

        if text == BTN_STYLE_CLASSIC:
            IMAGE_STYLE = "classic"
        elif text == BTN_STYLE_MINIMAL:
            IMAGE_STYLE = "minimal"
        else:
            reply("یکی از دو نمایه را انتخاب کن.", "styles")
            return

        save_settings()

        PANEL_STATE.pop(user_id, None)

        reply(
            f"✅ نمایه عوض شد: {STYLE_LABELS[IMAGE_STYLE]}\n"
            "با «پیش‌نمایش تصویر» می‌توانی ببینی."
        )

        return

    # ---------- کانال و آیدی روی عکس ----------
    if text == BTN_CHANNEL:

        PANEL_STATE[user_id] = "set_channel"

        reply(
            "آیدی کانال جدید را بفرست:\n"
            "• مثل @MyChannel یا https://t.me/MyChannel\n"
            "• یا آیدی عددی مثل -1001234567890\n"
            "• یا برای کانال خصوصی، یک پیام از آن کانال را "
            "همین‌جا فوروارد کن.\n\n"
            "ربات باید در آن کانال ادمین باشد.",
            "pending"
        )

        return

    if text == BTN_TAG:

        PANEL_STATE[user_id] = "set_tag"

        reply(
            "آیدی یا لینکی که باید روی عکس و زیر کپشن بنویسم را بفرست.\n"
            "مثال: @MyChannel یا https://t.me/MyChannel",
            "pending"
        )

        return

    if action == "set_channel":

        forwarded = extract_forwarded_chat(message)

        ref = forwarded if forwarded else normalize_chat_input(text)

        if ref is None:

            reply(
                "❌ ورودی معتبر نیست. آیدی مثل @MyChannel، آیدی عددی، "
                "یا یک پیام فورواردشده از کانال بفرست.",
                "pending"
            )

            return

        ok, result = verify_channel(ref)

        if not ok:

            reply(result, "pending")

            return

        PANEL_STATE.pop(user_id, None)

        reply(apply_channel(result))

        return

    if action == "set_tag":

        tag = " ".join(text.split())

        if not tag or len(tag) > 64 or text.startswith("/"):

            reply(
                "❌ متن معتبر نیست (حداکثر ۶۴ حرف). دوباره بفرست.",
                "pending"
            )

            return

        CHANNEL_USERNAME = tag

        save_settings()

        PANEL_STATE.pop(user_id, None)

        reply(
            f"✅ آیدی/لینک روی عکس و کپشن عوض شد: {tag}\n"
            "از گزارش بعدی اعمال می‌شود."
        )

        return

    # ---------- مدیریت ادمین‌ها (فقط مالک) ----------
    admin_buttons = (
        BTN_ADMINS, BTN_ADMIN_ADD, BTN_ADMIN_REMOVE, BTN_ADMIN_LIST
    )

    if text in admin_buttons or action in ("admin_add", "admin_remove"):

        if not owner:

            PANEL_STATE.pop(user_id, None)

            reply("⛔ مدیریت ادمین‌ها فقط برای مالک است.")

            return

    if text == BTN_ADMINS:

        PANEL_STATE.pop(user_id, None)

        reply("👥 مدیریت ادمین‌ها", "admins")

        return

    if text == BTN_ADMIN_LIST:

        PANEL_STATE.pop(user_id, None)

        if ADMIN_IDS:

            body = "📃 ادمین‌ها:\n" + "\n".join(
                f"• {x}" for x in ADMIN_IDS
            )

        else:

            body = "ادمینی ثبت نشده است."

        reply(body, "admins")

        return

    if text == BTN_ADMIN_ADD:

        PANEL_STATE[user_id] = "admin_add"

        reply(
            "آیدی عددی ادمین جدید را بفرست، یا یک پیام از او "
            "فوروارد کن.\n"
            "(آیدی عددی را از @userinfobot می‌توانی بگیری)",
            "pending"
        )

        return

    if text == BTN_ADMIN_REMOVE:

        if not ADMIN_IDS:

            reply("ادمینی برای حذف وجود ندارد.", "admins")

            return

        PANEL_STATE[user_id] = "admin_remove"

        reply(
            "آیدی عددی ادمینی که باید حذف شود را بفرست:\n"
            + "\n".join(f"• {x}" for x in ADMIN_IDS),
            "pending"
        )

        return

    if action == "admin_add":

        new_id, error = extract_user_id(message)

        if error:

            reply(error, "pending")

            return

        if is_owner(new_id):

            reply("ℹ️ این کاربر مالک ربات است.", "pending")

            return

        if str(new_id) in [str(x) for x in ADMIN_IDS]:

            reply("ℹ️ این کاربر از قبل ادمین است.", "pending")

            return

        ADMIN_IDS.append(str(new_id))

        save_settings()

        PANEL_STATE.pop(user_id, None)

        reply(
            f"✅ ادمین اضافه شد: {new_id}\n"
            "از او بخواه به ربات /start بزند تا پنل برایش باز شود.",
            "admins"
        )

        return

    if action == "admin_remove":

        target, error = extract_user_id(message)

        if error:

            reply(error, "pending")

            return

        if str(target) not in [str(x) for x in ADMIN_IDS]:

            reply("❌ این آیدی در لیست ادمین‌ها نیست.", "pending")

            return

        ADMIN_IDS = [x for x in ADMIN_IDS if str(x) != str(target)]

        save_settings()

        PANEL_STATE.pop(user_id, None)

        reply(f"✅ ادمین حذف شد: {target}", "admins")

        return

    reply("از دکمه‌های زیر استفاده کنید.")


def owner_panel_loop():

    offset = None

    started = time.time()

    logger.info("Chat panel started.")

    while True:

        try:

            payload = {
                "timeout": 20,
                "allowed_updates": ["message"],
            }

            if offset:
                payload["offset"] = offset

            data = telegram_request(
                "getUpdates",
                payload,
                quiet=True
            )

            if not data or not data.get("ok"):

                time.sleep(5)

                continue

            for update in data["result"]:

                offset = update["update_id"] + 1

                message = update.get("message")

                if not message:
                    continue

                if message.get("date", 0) < started - 60:
                    continue

                if message.get("chat", {}).get("type") != "private":
                    continue

                sender = message.get("from", {}).get("id")

                if sender is None:
                    continue

                if is_admin(sender):

                    handle_panel_message(message)

                elif SALES_REPLY_ENABLED:

                    # هر کس دیگری: پیام اشتراک پولی
                    logger.info(
                        "Sales reply sent to user: %s",
                        sender
                    )

                    send_message(
                        message["chat"]["id"],
                        SALES_MESSAGE
                    )

        except Exception:

            logger.exception("Chat panel error.")

            time.sleep(5)


def start_owner_panel():

    if not OWNER_PANEL_ENABLED:
        return

    if not str(OWNER_CHAT_ID).strip():

        logger.warning(
            "OWNER_CHAT_ID is empty; chat panel disabled."
        )

        return

    threading.Thread(
        target=owner_panel_loop,
        daemon=True
    ).start()


# قفل برای اینکه ارسال دستی و زمان‌بندی‌شده همزمان اجرا نشوند
REPORT_LOCK = threading.Lock()


def publish_market_report():

    with REPORT_LOCK:
        return _publish_market_report_impl()


# ============================================================
# MAIN WORKER
# ============================================================

def main():

    if (
        not BOT_TOKEN
        or BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN"
    ):

        logger.error(
            "Please enter your Telegram bot token."
        )

        return

    load_settings()

    print_startup_information()

    if not test_connection():

        logger.error(
            "Bot connection failed. Check token and internet."
        )

        return

    _now = datetime.now(TIMEZONE)

    notify_owner(
        "✅ ربات قیمت بازار فعال شد.\n"
        f"🕒 {get_jalali_date(_now)} - ساعت {get_persian_time(_now)}\n"
        f"📢 کانال: {CHANNEL_USERNAME}\n"
        "گزارش‌ها طبق زمان‌بندی در کانال منتشر می‌شوند.\n"
        "🔖 نسخه فارسی ۳"
    )

    start_owner_panel()

    logger.info(
        "Market bot is ready."
    )

    startup_report_done = False

    last_scheduled_slot = None

    pending_retry = False

    next_retry_time = 0

    pending_job_name = ""

    while True:

        try:

            now = datetime.now(TIMEZONE)

            # ------------------------------------------------
            # BOT SWITCHED OFF FROM CHAT PANEL
            # ------------------------------------------------

            if not BOT_ENABLED:

                pending_retry = False

                time.sleep(CHECK_INTERVAL)

                continue

            # ------------------------------------------------
            # OUTSIDE WORKING HOURS
            # ------------------------------------------------

            if not is_active(now):

                if pending_retry:

                    logger.info(
                        "Retry stopped outside working hours."
                    )

                    pending_retry = False

                if now.hour < START_HOUR:

                    logger.info(
                        "Outside working hours. "
                        "Waiting for 08:00 Tehran time."
                    )

                else:

                    logger.info(
                        "Working hours finished. "
                        "Waiting for next day."
                    )

                time.sleep(CHECK_INTERVAL)

                continue

            # ------------------------------------------------
            # STARTUP REPORT
            # ------------------------------------------------

            if (
                STARTUP_REPORT_ENABLED
                and not startup_report_done
            ):

                logger.info(
                    "Sending startup market report..."
                )

                startup_report_done = True

                success = publish_market_report()

                if success:

                    pending_retry = False

                    logger.info(
                        "Startup report completed."
                    )

                else:

                    pending_retry = True

                    pending_job_name = "startup"

                    next_retry_time = (
                        time.time() + RETRY_INTERVAL
                    )

                    logger.warning(
                        "Startup report failed. "
                        "Retry scheduled."
                    )

            # ------------------------------------------------
            # SCHEDULED REPORT
            # ------------------------------------------------

            if is_scheduled_time(now):

                current_slot = get_current_slot(now)

                if current_slot != last_scheduled_slot:

                    last_scheduled_slot = current_slot

                    logger.info(
                        "Scheduled report time: %s",
                        now.strftime("%H:%M")
                    )

                    success = publish_market_report()

                    if success:

                        pending_retry = False

                        logger.info(
                            "Scheduled report successful."
                        )

                    else:

                        pending_retry = True

                        pending_job_name = "scheduled"

                        next_retry_time = (
                            time.time() + RETRY_INTERVAL
                        )

                        logger.warning(
                            "Scheduled report failed. "
                            "Retry scheduled."
                        )

            # ------------------------------------------------
            # RETRY FAILED REPORT
            # ------------------------------------------------

            if (
                pending_retry
                and time.time() >= next_retry_time
            ):

                if is_active():

                    logger.warning(
                        "Retrying failed %s report...",
                        pending_job_name
                    )

                    success = publish_market_report()

                    if success:

                        pending_retry = False

                        logger.info(
                            "Retry successful."
                        )

                    else:

                        next_retry_time = (
                            time.time() + RETRY_INTERVAL
                        )

                        logger.warning(
                            "Retry failed. "
                            "Next attempt in %s seconds.",
                            RETRY_INTERVAL
                        )

                else:

                    pending_retry = False

            time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:

            logger.info(
                "Bot stopped manually."
            )

            break

        except Exception:

            logger.exception(
                "Unexpected main loop error."
            )

            time.sleep(RETRY_INTERVAL)


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:

        logger.info(
            "Bot stopped by user."
        )

    except Exception:

        logger.exception(
            "Fatal bot error."
        )
