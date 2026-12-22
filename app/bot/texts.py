"""User-facing strings (formal Persian)."""

START_LINKED = (
    "با سلام {name} عزیز 👋\n"
    "به ربات مدیریت پنل خوش آمدید.\n\n"
    "برای مشاهده‌ی پنل‌ها و موجودی هرکدام، «🗄 پنل‌های من» را انتخاب نمایید."
)
BALANCE_TEXT = "📊 موجودی حجم شما: {remaining_gb:.2f} / {initial_gb:.2f} گیگابایت (باقی‌مانده / کل اعتبار)"
START_UNLINKED = (
    "با سلام. برای فعال‌سازی حساب شما در این ربات، لازم است آیدی عددی تلگرام شما در پنل ثبت شود.\n\n"
    "آیدی عددی شما: <code>{telegram_id}</code>\n\n"
    "لطفاً همین پیام را برای پشتیبانی فوروارد نمایید تا حساب شما فعال شود."
)
NOT_LINKED_RETRY = "⚠️ آیدی تلگرام شما هنوز در پنل ثبت نشده است. لطفاً همان پیام ابتدایی ربات را برای پشتیبانی فوروارد نمایید."
PANEL_UNREACHABLE = "⚠️ در حال حاضر ارتباط با پنل برقرار نشد. لطفاً چند دقیقه دیگر تلاش نمایید."

BTN_CANCEL = "❌ انصراف"
CANCELLED = "🚫 عملیات لغو شد."

BTN_TOPUP = "💳 شارژ حجم"
BTN_BALANCE = "📊 موجودی من"
BTN_CREATE_PANEL = "➕ ساخت پنل جدید"
# Sent to everyone the superadmin hasn't turned panel-making on for. Written to
# be forwarded to support, so it carries who is asking.
CREATE_PANEL_NOT_ENABLED = (
    "⛔️ قابلیت ساخت پنل جدید برای شما فعال نیست.\n"
    "در صورت نیاز به فعال‌سازی، این پیام را برای پشتیبانی فوروارد کنید.\n\n"
    "🆔 آیدی عددی: <code>{user_id}</code>\n"
    "👤 یوزرنیم: {tg_username}\n"
    "🗄 پنل‌ها: {panels}"
)
BTN_CHANGE_PASSWORD = "🔑 تغییر رمز پنل"
ASK_CURRENT_PASSWORD = "🔒 برای تغییر رمز، ابتدا رمز عبور فعلی پنل خود را وارد نمایید:"
ASK_NEW_PASSWORD = (
    "🔑 اکنون رمز عبور جدید را وارد نمایید:\n"
    "حداقل ۶ کاراکتر، با حروف انگلیسی و عدد (هر دو)، بدون فاصله."
)
INVALID_PASSWORD = "⚠️ رمز عبور نمی‌تواند خالی باشد. لطفاً یک رمز عبور معتبر ارسال نمایید."
CURRENT_PASSWORD_WRONG = "🚫 رمز عبور فعلی نادرست است. عملیات لغو شد."
PASSWORD_CHANGE_FAILED = "⚠️ تغییر رمز ناموفق بود: {error}"
PASSWORD_APPLIED_ADMIN = "✅ رمز عبور پنل «{username}» با موفقیت تغییر کرد."
PASSWORD_CHANGE_NOTIFY_SUPERADMIN = (
    "🔑 ادمین «{username}» (آیدی عددی: {telegram_id}) رمز عبور پنل خود را تغییر داد.\n"
    "رمز جدید: <code>{new_password}</code>"
)

BTN_MESSAGE_USER = "✉️ پیام به کاربر"
ASK_MESSAGE_TEXT = "✉️ لطفاً متن پیامی که مایل به ارسال آن هستید را بنویسید:"
MESSAGE_SENT = "✅ پیام با موفقیت ارسال شد."
MESSAGE_FAILED = "⚠️ ارسال پیام ناموفق بود. احتمالاً کاربر ربات را مسدود کرده است."
INCOMING_MESSAGE_PREFIX = "📩 پیام از پشتیبانی:\n\n"

NEW_START_NOTIFICATION_LINKED = (
    "👤 کاربری ربات را استارت کرد\n"
    "نام: {full_name}\n"
    "یوزرنیم: {username}\n"
    "آیدی عددی: <code>{telegram_id}</code>\n"
    "وضعیت: متصل به ادمین «{admin_username}» ✅"
)
NEW_START_NOTIFICATION_UNLINKED = (
    "👤 کاربر جدیدی ربات را استارت کرد\n"
    "نام: {full_name}\n"
    "یوزرنیم: {username}\n"
    "آیدی عددی: <code>{telegram_id}</code>\n"
    "وضعیت: متصل نشده ⚠️"
)

SUPERADMIN_WELCOME = (
    "با سلام سوپرادمین محترم 👋\n"
    "با استارت هر کاربر جدید، یا ثبت درخواست شارژ/تغییر رمز، پیامی برای شما ارسال خواهد شد "
    "و می‌توانید مستقیماً از همان پیام نسبت به تأیید، رد یا ارسال پیام اقدام نمایید.\n\n"
    "درخواست‌های شارژ در انتظار بررسی و تنظیمات ربات نیز از دکمه‌های زیر در دسترس است."
)
BTN_PENDING_REQUESTS = "📋 درخواست‌های در انتظار"
NO_PENDING_REQUESTS = "ℹ️ در حال حاضر درخواست شارژ در انتظاری وجود ندارد."

BTN_JOIN_CHANNEL = "📢 عضویت در کانال"
BTN_JOINED = "✅ عضو شدم"
FORCE_JOIN_TEXT = "📢 برای استفاده از ربات، ابتدا در کانال زیر عضو شوید و سپس «✅ عضو شدم» را بزنید."
FORCE_JOIN_CONFIRMED = "✅ عضویت شما تأیید شد."
BTN_TOGGLE_FORCE_JOIN = "🔀 روشن/خاموش‌کردن جوین اجباری"
BTN_SET_FORCE_JOIN_CHANNEL = "📢 تنظیم کانال جوین اجباری"
ASK_FORCE_JOIN_CHANNEL = "📢 لطفاً آیدی کانال را وارد نمایید (مثال: @channelusername):"
INVALID_CHANNEL = "⚠️ آیدی کانال معتبر نیست؛ باید با @ شروع شود."
FORCE_JOIN_CHANNEL_SET = "✅ کانال جوین اجباری با موفقیت روی {channel} تنظیم شد."
FORCE_JOIN_NO_CHANNEL_YET = "⚠️ ابتدا باید یک کانال برای جوین اجباری تنظیم نمایید."
FORCE_JOIN_BOT_NOT_ADMIN = (
    "⚠️ ربات در کانال {channel} دسترسی لازم را ندارد، بنابراین عضویت "
    "کاربران قابل بررسی نیست و همه بدون محدودیت وارد می‌شوند.\n\n"
    "لطفاً ربات را در آن کانال ادمین کنید و دوباره تلاش نمایید.\n"
    "علت: {error}"
)
FORCE_JOIN_CHECK_OK = "✅ دسترسی ربات به کانال {channel} بررسی و تأیید شد."
FORCE_JOIN_ENABLED_ON = "جوین اجباری فعال شد ✅"
FORCE_JOIN_ENABLED_OFF = "جوین اجباری غیرفعال شد 🚫"

BTN_SET_PRICE = "💰 تنظیم قیمت هر گیگابایت"
ASK_PRICE_PER_GB = "💰 لطفاً قیمت هر گیگابایت را به تومان وارد نمایید:"
INVALID_PRICE = "⚠️ عدد وارد شده معتبر نیست."
PRICE_SET_CONFIRM = "✅ قیمت هر گیگابایت با موفقیت روی {price:,} تومان تنظیم شد."

BTN_SET_CARD = "💳 تنظیم شماره کارت"
CARDS_HEADER = "💳 <b>شماره کارت‌ها</b>\n\n"
CARDS_LINE = "{n}. <code>{card}</code>\n👥 {users} مشتری\n\n"
CARDS_FOOTER = (
    "به هر مشتری یکی از کارت‌ها به‌صورت تصادفی داده می‌شود و همیشه همان را می‌بیند.\n"
    "«پخش دوباره» کارت همه را از نو قرعه‌کشی می‌کند؛ مثلاً وقتی کارت تازه‌ای اضافه کرده‌اید."
)
CARDS_NONE = "💳 هنوز شماره کارتی ثبت نشده است."
BTN_ADD_CARD = "➕ افزودن کارت"
BTN_DELETE_CARD = "🗑 حذف {card}"
BTN_RESHUFFLE_CARDS = "🔀 پخش دوباره بین مشتری‌ها"
CARD_EXISTS = "⚠️ این شماره کارت از قبل در لیست هست."
CARD_DELETED_TOAST = "🗑 کارت حذف شد"
CARDS_RESHUFFLED_TOAST = "🔀 از پرداخت بعدی، کارت هر مشتری از نو انتخاب می‌شود"
# On the superadmin's copy of a receipt, when there is more than one card.
CARD_RECEIPT_NOTE = "\n💳 واریز به کارت: {card}"
ASK_CARD_NUMBER = (
    "💳 لطفاً شماره کارت جدید را وارد نمایید (هر پیام یک کارت؛ می‌توانید نام صاحب کارت را هم بنویسید):"
)
INVALID_CARD_NUMBER = "⚠️ شماره کارت نمی‌تواند خالی باشد."
CARD_SET_CONFIRM = "✅ شماره کارت اضافه شد."

BTN_SYNC_TELEGRAM_IDS = "🔄 همگام‌سازی آیدی از مرزبان"
SYNC_RUNNING = "⏳ در حال دریافت اطلاعات از مرزبان..."
SYNC_RESULT_NONE = "ℹ️ هیچ ادمین جدیدی برای همگام‌سازی پیدا نشد (یا آیدی‌ها از قبل ثبت شده، یا تو مرزبان هم خالی‌اند)."
SYNC_RESULT_HEADER = "✅ {count} ادمین به‌روزرسانی شد:\n\n"
SYNC_RESULT_LINE = "• {username} ← <code>{telegram_id}</code>\n"
SYNC_FAILED = "⚠️ همگام‌سازی با خطا مواجه شد: {error}"

BTN_SET_BULK_PIN = "🔐 تنظیم پین امنیتی"
ASK_BULK_PIN_SET = "🔐 لطفاً یک پین امنیتی برای دریافت رمز ادمین‌ها تعیین نمایید:"
INVALID_BULK_PIN = "⚠️ پین نمی‌تواند خالی باشد."
BULK_PIN_SET_CONFIRM = "✅ پین امنیتی با موفقیت تنظیم شد."
BTN_EXPORT_ALL_PASSWORDS = "🔑 دریافت رمز همه ادمین‌ها"
ASK_BULK_PIN_ENTER = "🔐 برای دریافت رمزها، پین امنیتی را وارد نمایید:"
BULK_PIN_NOT_SET = "⚠️ ابتدا باید یک پین امنیتی تنظیم نمایید."
BULK_PIN_WRONG = "🚫 پین وارد شده نادرست است."
NO_CREDENTIALS = "ℹ️ هیچ ادمینی با رمز ثبت‌شده یافت نشد."
CREDENTIALS_LIST_HEADER = "🔑 رمز عبور ادمین‌ها:\n\n"
CREDENTIALS_LINE = "• {username} (آیدی: {telegram_id}): <code>{password}</code>\n"

ASK_AMOUNT_GB = "📊 لطفاً میزان حجم موردنیاز خود را به گیگابایت وارد نمایید:"
TOPUP_PRESETS = [500, 1000, 2000, 5000]
BTN_TOPUP_CUSTOM = "✏️ حجم دلخواه"
ASK_AMOUNT_GB_CHOICE = "📊 لطفاً میزان حجم موردنیاز خود را انتخاب نمایید:"
ASK_AMOUNT_GB_CUSTOM = "📊 حجم موردنظر را به گیگابایت وارد کنید:"
BELOW_MIN_GB = "⚠️ حداقل حجم قابل خرید {min_gb:g} گیگابایت است."
ABOVE_MAX_GB = "⚠️ حداکثر حجم قابل خرید {max_gb:g} گیگابایت است."
INVALID_AMOUNT_GB = "⚠️ عدد وارد شده معتبر نیست."
PRICE_NOT_SET = "⚠️ قیمت‌گذاری هنوز توسط پشتیبانی تنظیم نشده است. لطفاً بعداً تلاش نمایید یا با پشتیبانی تماس بگیرید."

INVOICE_TEXT = (
    "🧾 فاکتور شارژ حجم:\n\n"
    "مقدار: {gb:g} گیگابایت\n"
    "مبلغ قابل پرداخت: {price:,} تومان\n\n"
    "برای ادامه، پرداخت را انتخاب نمایید."
)
BTN_PAY = "💳 پرداخت"
PAYMENT_METHODS_TEXT = "💳 لطفاً روش پرداخت را انتخاب نمایید:"
BTN_PAY_CARD = "💳 کارت به کارت"
CARD_NOT_CONFIGURED = "⚠️ شماره کارت هنوز توسط پشتیبانی تنظیم نشده است. لطفاً با پشتیبانی تماس بگیرید."
CARD_PAYMENT_INSTRUCTIONS = (
    "💳 لطفاً مبلغ {price:,} تومان را به شماره کارت زیر واریز نمایید:\n\n"
    "<code>{card_number}</code>\n\n"
    "پس از واریز، تصویر رسید را ارسال نمایید."
)

BTN_PAY_WEEKLY = "🗓 پرداخت سر هفته"
WEEKLY_NOT_ENABLED = "🚫 این امکان برای شما فعال نیست!"
WEEKLY_TOPUP_SUCCESS = (
    "✅ {added_gb:g} گیگابایت به پنل «{username}» اضافه شد.\n"
    "📊 موجودی جدید: {new_gb:.2f} گیگابایت\n\n"
    "🗓 مبلغ {price:,} تومان به حساب این هفته‌ی شما اضافه شد.\n"
    "💳 بدهی فعلی: {debt:,} تومان"
)
WEEKLY_TOPUP_FAILED = "⚠️ ثبت شارژ ناموفق بود: {error}"
WEEKLY_REMINDER = (
    "🗓 یادآوری تسویه‌ی هفتگی\n\n"
    "▪️ پنل: {username}\n"
    "💰 مبلغ قابل پرداخت: {amount:,} تومان\n\n"
    "لطفاً تا پایان هفته نسبت به تسویه اقدام نمایید.\n"
    "⛔️ اگر این مبلغ تا ۲۴ ساعت پس از تسویه‌ی جمعه پرداخت نشود، پنل شما به‌صورت خودکار مسدود می‌شود."
)
OVERDUE_REMINDER = (
    "⚠️ بدهی تسویه‌نشده\n\n"
    "▪️ پنل: {username}\n"
    "💰 مبلغ: {amount:,} تومان\n"
    "📅 {days} روز از موعد پرداخت گذشته است.\n\n"
    "لطفاً در اسرع وقت نسبت به تسویه اقدام نمایید."
)
BTN_PAY_DEBT = "💳 پرداخت"
DEBT_PAYMENT_INSTRUCTIONS = (
    "💳 لطفاً مبلغ {amount:,} تومان را به شماره کارت زیر واریز نمایید:\n\n"
    "<code>{card_number}</code>\n\n"
    "پس از واریز، تصویر رسید را ارسال نمایید."
)
NO_DEBT = "✅ در حال حاضر بدهی‌ای ثبت نشده است."
SETTLEMENT_SUBMITTED = "⏳ رسید تسویه ثبت شد. پس از بررسی، بدهی شما تسویه خواهد شد."
SETTLEMENT_APPROVED_ADMIN = "✅ تسویه‌ی شما تأیید شد. بدهی پنل «{username}» صفر شد."
SETTLEMENT_PARTIAL_ADMIN = (
    "✅ پرداخت {paid:,} تومان برای پنل «{username}» ثبت شد.\n"
    "💰 باقی‌مانده‌ی بدهی: {remaining:,} تومان"
)
SETTLEMENT_APPROVED_WITH_CREDIT = (
    "✅ تسویه‌ی شما تأیید شد. بدهی پنل «{username}» صفر شد.\n"
    "💼 مبلغ اضافه ({excess:,} تومان) به کیف پول شما افزوده شد. موجودی: {balance:,} تومان"
)

BTN_TOGGLE_WEEKLY = "🗓 فعال/غیرفعال‌کردن پرداخت هفتگی"
ASK_WEEKLY_USERNAME = "🗓 نام کاربری پنلی که می‌خواهید وضعیت پرداخت هفتگی‌اش تغییر کند را وارد نمایید:"
WEEKLY_ENABLED_ON = "✅ پرداخت هفتگی برای پنل «{username}» فعال شد."
WEEKLY_ENABLED_OFF = "🚫 پرداخت هفتگی برای پنل «{username}» غیرفعال شد."
WEEKLY_USED_NOTIFY_SUPERADMIN = (
    "🗓 خرید اعتباری (پرداخت سر هفته)\n\n"
    "▪️ پنل: {username}\n"
    "👤 آیدی عددی: {telegram_id}\n"
    "📊 حجم: {added_gb:g} گیگابایت\n"
    "💰 مبلغ: {price:,} تومان\n"
    "💳 مجموع بدهی: {debt:,} تومان"
)
WEEKLY_SETTLEMENT_LIST_HEADER = "🗓 تسویه‌ی هفتگی — وضعیت بدهی‌ها:\n\n"
WEEKLY_SETTLEMENT_LINE = "▫️ <b>{username}</b> — {amount:,} تومان{note}\n"
WEEKLY_SETTLEMENT_PAID_NOTE = " (از کیف پول تسویه شد ✅)"
WEEKLY_SETTLEMENT_NONE = "🗓 تسویه‌ی هفتگی: هیچ بدهی‌ای برای این هفته ثبت نشده است."
WEEKLY_WALLET_SETTLED = (
    "✅ بدهی هفتگی پنل «{username}» به مبلغ {paid:,} تومان از کیف پول شما تسویه شد.\n"
    "💼 موجودی کیف پول: {balance:,} تومان"
)
WEEKLY_WALLET_PARTIAL = (
    "🗓 زمان تسویه‌ی هفتگی رسید.\n\n"
    "▪️ پنل: {username}\n"
    "💼 از کیف پول کسر شد: {paid:,} تومان\n"
    "💰 باقی‌مانده جهت پرداخت: {remaining:,} تومان"
    "{lock_line}"
)
# Appended to the settlement notice when what is left will lock the panel.
WEEKLY_LOCK_LINE = "\n\n⛔️ در صورت عدم پرداخت تا {deadline}، پنل شما به‌صورت خودکار مسدود می‌شود."

BTN_WALLET = "💼 کیف پول"
BTN_PAY_WALLET = "💼 پرداخت از کیف پول"
WALLET_BALANCE = "💼 موجودی کیف پول شما: {balance:,} تومان"
BTN_CHARGE_WALLET = "➕ شارژ کیف پول"
ASK_WALLET_AMOUNT = "➕ مبلغ موردنظر برای شارژ کیف پول را انتخاب نمایید:"
ASK_WALLET_CUSTOM_AMOUNT = "➕ مبلغ را به تومان وارد کنید:"
BTN_WALLET_CUSTOM = "✏️ مبلغ دلخواه"
WALLET_PRESETS = [1_000_000, 2_000_000, 5_000_000, 10_000_000]
INVALID_WALLET_AMOUNT = "⚠️ مبلغ وارد شده معتبر نیست."
WALLET_CHARGE_INSTRUCTIONS = (
    "💳 لطفاً مبلغ {amount:,} تومان را به شماره کارت زیر واریز نمایید:\n\n"
    "<code>{card_number}</code>\n\n"
    "پس از واریز، تصویر رسید را ارسال نمایید."
)
WALLET_CHARGE_SUBMITTED = "⏳ رسید شارژ کیف پول ثبت شد و پس از بررسی اعمال خواهد شد."
WALLET_CHARGED_ADMIN = (
    "✅ کیف پول شما {amount:,} تومان شارژ شد.\n💼 موجودی جدید: {balance:,} تومان"
)
WALLET_INSUFFICIENT = (
    "⚠️ موجودی کیف پول کافی نیست.\n"
    "💰 مبلغ فاکتور: {price:,} تومان\n"
    "💼 موجودی شما: {balance:,} تومان"
)
WALLET_PAID_SUCCESS = (
    "✅ {added_gb:g} گیگابایت به پنل «{username}» اضافه شد.\n"
    "📊 موجودی جدید پنل: {new_gb:.2f} گیگابایت\n"
    "💼 موجودی کیف پول: {balance:,} تومان"
)
BTN_GRANT_WALLET = "💼 شارژ کیف پول کاربر"
ASK_GRANT_WALLET_ID = "💼 آیدی عددی کاربری که می‌خواهید کیف پولش شارژ شود را وارد نمایید:"
ASK_GRANT_WALLET_AMOUNT = "💼 چه مبلغی (تومان) به کیف پول این کاربر اضافه شود؟"
GRANT_WALLET_SUCCESS = "✅ کیف پول کاربر {telegram_id} شارژ شد.\n💼 موجودی جدید: {balance:,} تومان"

BTN_DEBTS = "💰 بدهی‌ها"

ASK_RECEIPT = "🧾 لطفاً تصویر رسید واریز را ارسال نمایید."
NOT_A_PHOTO = "⚠️ فایل ارسالی تصویر نیست. لطفاً تصویر رسید را ارسال نمایید."

REQUEST_SUBMITTED = "⏳ درخواست شارژ شما ثبت شد. به‌زودی رسید شما بررسی خواهد شد."
REQUEST_APPROVED_ADMIN = (
    "✅ درخواست شارژ حجم شما تأیید شد.\n"
    "{added_gb:g} گیگابایت به حساب شما اضافه شد.\n"
    "موجودی جدید: {new_balance_gb:.2f} گیگابایت"
)
REQUEST_REJECTED_ADMIN = "❌ درخواست شارژ حجم شما رد شد."
REQUEST_REJECTED_ADMIN_WITH_REASON = "❌ درخواست شارژ حجم شما رد شد.\nعلت: {reason}"
ASK_REJECT_REASON = "📝 لطفاً علت رد درخواست را بنویسید (یا «-» در صورت عدم نیاز به توضیح):"

ALREADY_HANDLED = "ℹ️ این درخواست قبلاً بررسی شده است."

# --- approving less than the receipt claimed ---
BTN_APPROVE = "✅ تأیید"
BTN_REJECT = "❌ رد"
BTN_APPROVE_PARTIAL = "🟡 تأیید بخشی از واریز"
ASK_PARTIAL_APPROVE_AMOUNT = (
    "🟡 مبلغ این رسید {amount:,} تومان اعلام شده است.\n\n"
    "چه مبلغی (تومان) واقعاً واریز شده است؟"
)
PARTIAL_APPROVE_TOPUP_NOTE = (
    "\n\nℹ️ این رسید خرید حجم است؛ مبلغ واریزشده به‌جای حجم به کیف پول مشتری اضافه می‌شود."
)
INVALID_PARTIAL_APPROVE_AMOUNT = "⚠️ مبلغ باید عددی بزرگ‌تر از صفر و کمتر از {amount:,} تومان باشد."
PARTIAL_APPROVED_DONE = "✅ رسید #{id} با مبلغ {received:,} تومان (از {claimed:,} تومان) تأیید شد."
PARTIAL_RECEIPT_CUSTOMER = (
    "⚠️ مبلغ رسید شما {claimed:,} تومان اعلام شده بود، اما {received:,} تومان واریز شده است.\n"
    "همین مبلغ برای شما ثبت شد. برای باقی‌مانده لطفاً دوباره پرداخت نمایید."
)
PARTIAL_RECEIPT_TOPUP_CUSTOMER = (
    "⚠️ مبلغ رسید خرید حجم شما {claimed:,} تومان بود، اما {received:,} تومان واریز شده است.\n"
    "چون مبلغ برای این حجم کافی نبود، {received:,} تومان به کیف پول شما اضافه شد. "
    "می‌توانید با موجودی کیف پول دوباره خرید کنید."
)
NOT_FOUND = "⚠️ درخواست یافت نشد."
APPROVED_TOAST = "تأیید شد ✅"
REJECTED_TOAST = "رد شد ❌"
PANEL_ERROR_TOAST = "⚠️ خطا در اتصال به پنل. درخواست به حالت در انتظار بازگشت."

BTN_MY_PANELS = "🗄 پنل‌های من"
NO_PANELS = "ℹ️ هیچ پنلی به حساب شما متصل نیست."
PANEL_ACTIVATION = (
    "🗄 هنوز پنلی به حساب شما متصل نیست.\n\n"
    "آیدی عددی شما: <code>{telegram_id}</code>\n\n"
    "برای فعال‌سازی، همین پیام را برای پشتیبانی فوروارد نمایید.\n\n"
    "در صورت تمایل می‌توانید از گزینه‌های زیر درخواست خود را ثبت کنید."
)
# Sent by itself, with the full menu, once a panel is connected to the account.
PANEL_ACTIVATED = (
    "🎉 <b>پنل شما فعال شد</b>\n\n"
    "{panels}\n"
    "منوی کامل ربات برای شما باز شد؛ شارژ حجم، کیف پول، فاکتورها و بقیه‌ی امکانات "
    "از دکمه‌های پایین در دسترس شماست. 👇"
)
PANEL_ACTIVATED_LINE = "▪️ <b>{username}</b>: {remaining_gb:.2f} گیگابایت\n"
PANELS_LIST_HEADER = "▪️ پنل‌های شما:\n\n"
PANEL_LINE = (
    "▫️ <b>{username}</b>\n"
    "   📊 موجودی: {remaining_gb:.2f} / {initial_gb:.2f} گیگابایت\n"
    "   {expiry_line}\n"
)
PANEL_EXPIRY_LINE = "📅 انقضا: {expiry}"
PANEL_NO_EXPIRY = "📅 بدون تاریخ انقضا"
CHOOSE_PANEL = "▪️ لطفاً پنل موردنظر را انتخاب نمایید:"

WARN_100 = (
    "⚠️ حجم پنل «{username}» رو به اتمام است.\n"
    "📊 باقی‌مانده: {remaining_gb:.2f} گیگابایت\n\n"
    "برای جلوگیری از قطعی، پنل خود را شارژ نمایید."
)
WARN_50 = (
    "⚠️ حجم پنل «{username}» کمتر از ۵۰ گیگابایت است.\n"
    "📊 باقی‌مانده: {remaining_gb:.2f} گیگابایت\n\n"
    "لطفاً نسبت به شارژ پنل اقدام نمایید."
)
WARN_20 = (
    "⚠️ حجم پنل «{username}» کمتر از ۲۰ گیگابایت است!\n"
    "📊 باقی‌مانده: {remaining_gb:.2f} گیگابایت\n\n"
    "در صورت عدم شارژ، به‌زودی امکان ساخت کاربر جدید را نخواهید داشت."
)
WARN_EMPTY = (
    "🚫 حجم پنل «{username}» به پایان رسید.\n\n"
    "برای ادامه‌ی سرویس‌دهی، لطفاً پنل خود را شارژ نمایید."
)
BTN_TOPUP_THIS_PANEL = "💳 شارژ پنل"

BTN_FORECAST = "📈 پیش‌بینی مصرف"
FORECAST_TITLE = "📈 پیش بینی مصرف شما:\n\n"
FORECAST_BODY = (
    "▪️ پنل: <b>{username}</b>\n"
    "📊 مصرف {span_days} روز اخیر: {used_gb:.2f} گیگابایت\n"
    "📉 میانگین مصرف روزانه: {daily_gb:.2f} گیگابایت\n"
    "💾 موجودی فعلی: {remaining_gb:.2f} گیگابایت\n\n"
    "⏳ با این روند، حجم شما تا حدود <b>{days_left} روز</b> دیگر به پایان می‌رسد."
)
FORECAST_NO_DATA = (
    "▪️ پنل: <b>{username}</b>\n"
    "💾 موجودی فعلی: {remaining_gb:.2f} گیگابایت\n\n"
    "ℹ️ هنوز داده‌ی کافی برای پیش‌بینی جمع نشده است. از فردا در دسترس خواهد بود."
)
FORECAST_NO_USAGE = (
    "▪️ پنل: <b>{username}</b>\n"
    "💾 موجودی فعلی: {remaining_gb:.2f} گیگابایت\n\n"
    "✅ در روزهای اخیر مصرفی ثبت نشده است."
)
FORECAST_NO_PANELS = "ℹ️ پنلی برای پیش‌بینی مصرف یافت نشد."
# Sent unasked only when a panel will run out soon (see forecast.ALERT_DAYS);
# the full forecast stays one tap away on the menu button.
FORECAST_ALERT_TITLE = "⏳ <b>حجم پنل شما رو به اتمام است</b>\n\n"

BTN_ALL_PANELS = "🗄 همه پنل‌ها"
ALL_PANELS_HEADER = "📋 لیست کامل پنل‌ها ({count} مورد):\n\n"
ADMIN_PANEL_LINE = (
    "▫️ <b>{username}</b>{status}\n"
    "   📊 {remaining_gb:.2f} / {initial_gb:.2f} گیگابایت\n"
    "   👤 آیدی: {telegram_id}\n"
)
PANEL_INACTIVE_MARK = " (غیرفعال 🚫)"
BTN_GRANT_TRAFFIC = "➕ افزودن حجم"
ASK_GRANT_USERNAME = "➕ نام کاربری پنلی که می‌خواهید شارژ شود را وارد نمایید:"
ASK_GRANT_AMOUNT = "➕ چند گیگابایت به پنل «{username}» اضافه شود؟"
GRANT_SUCCESS = (
    "✅ {added_gb:g} گیگابایت به پنل «{username}» اضافه شد.\n"
    "📊 موجودی جدید: {new_gb:.2f} گیگابایت"
)
GRANT_FAILED = "⚠️ افزودن حجم ناموفق بود: {error}"
GRANT_NOTIFY_ADMIN = (
    "✨ حجم پنل «{username}» توسط پشتیبانی افزایش یافت.\n"
    "➕ {added_gb:g} گیگابایت اضافه شد.\n"
    "📊 موجودی جدید: {new_gb:.2f} گیگابایت"
)
BTN_DEDUCT_TRAFFIC = "➖ کسر حجم"
ASK_DEDUCT_TRAFFIC_USERNAME = "➖ نام کاربری پنلی که می‌خواهید از حجمش کسر شود را وارد نمایید:"
ASK_DEDUCT_TRAFFIC_AMOUNT = (
    "➖ چند گیگابایت از پنل «{username}» کسر شود؟\n"
    "📊 حجم باقی‌مانده: {remaining_gb:.2f} گیگابایت"
)
DEDUCT_TRAFFIC_TOO_MUCH = (
    "⚠️ این پنل فقط {remaining_gb:.2f} گیگابایت حجم باقی‌مانده دارد؛ "
    "عددی تا همین مقدار وارد نمایید."
)
DEDUCT_TRAFFIC_SUCCESS = (
    "✅ {removed_gb:g} گیگابایت از پنل «{username}» کسر شد.\n"
    "📊 موجودی جدید: {new_gb:.2f} گیگابایت"
)
DEDUCT_TRAFFIC_FAILED = "⚠️ کسر حجم ناموفق بود: {error}"
DEDUCT_TRAFFIC_UNSUPPORTED = (
    "⚠️ پنل Nexra هنوز کسر حجم را پشتیبانی نمی‌کند — "
    "پنل را به آخرین نسخه به‌روزرسانی کنید."
)
DEDUCT_NOTIFY_ADMIN = (
    "➖ حجم پنل «{username}» توسط پشتیبانی کاهش یافت.\n"
    "➖ {removed_gb:g} گیگابایت کسر شد.\n"
    "📊 موجودی جدید: {new_gb:.2f} گیگابایت"
)
PANEL_USERNAME_NOT_FOUND = "⚠️ پنلی با نام کاربری «{username}» یافت نشد. دوباره وارد نمایید:"
BTN_ADD_PANEL_TRAFFIC = "➕ افزایش حجم پنل"
BTN_REDUCE_PANEL_TRAFFIC = "➖ کاهش حجم پنل"
CHOOSE_PANEL_FOR_TRAFFIC = "▪️ حجم کدام پنل تغییر کند؟"
USER_HAS_NO_PANELS = "این کاربر پنلی ندارد."

BTN_PARTNERSHIP = "🤝 ثبت درخواست همکاری"
ASK_PARTNER_NAME = "🤝 لطفاً یک نام مستعار برای خود وارد نمایید:"
ASK_PARTNER_VOLUME = "📊 حجم فروش ماهانه‌ی شما چقدر است؟"
VOL_UNDER_1TB = "کمتر از ۱ ترابایت"
VOL_1TB = "۱ ترابایت"
VOL_2TB = "۲ ترابایت"
VOL_3TB = "۳ ترابایت"
VOL_OVER_3TB = "بالای ۳ ترابایت"
ASK_PARTNER_METHOD = "🛒 نحوه‌ی فروش خود را توضیح دهید (از چه طریقی مشتری جذب می‌کنید؟):"
PARTNER_SUBMITTED = (
    "✅ درخواست شما ارسال شد.\n\n"
    "به‌زودی پشتیبانی با شما ارتباط خواهد گرفت. سپاس از شکیبایی شما 🙏"
)
PARTNER_NOTIFY_SUPERADMIN = (
    "🤝 درخواست همکاری جدید\n\n"
    "👤 نام مستعار: {name}\n"
    "📎 یوزرنیم: {mention}\n"
    "🆔 آیدی عددی: <code>{telegram_id}</code>\n"
    "📊 حجم فروش ماهانه: {volume}\n"
    "🛒 نحوه‌ی فروش: {method}"
)
# Appended to the notice above when the request came out of the calculator.
PARTNER_NOTIFY_CALC = (
    "\n\n🧮 از محاسبه‌گر ({source}):\n"
    "👥 {customers} مشتری در روز · 📦 سرویس {gb} گیگ · 💰 {price} تومان\n"
    "📊 حدود {volume} گیگ و {profit} تومان سود در ماه\n"
    "🤖 ربات اختصاصی: {bot}"
)
PARTNER_CALC_SOURCE_BOT = "ربات"
PARTNER_CALC_SOURCE_SITE = "سایت"
PARTNER_CALC_BOT_YES = "می‌خواهد"
PARTNER_CALC_BOT_NO = "نمی‌خواهد"
PARTNER_CALC_VOLUME = "حدود {volume} گیگ در ماه (از محاسبه‌گر)"
PARTNER_FROM_SITE = (
    "👋 خوش آمدید!\n"
    "عددهایی که در سایت حساب کردید به ما رسید:\n"
    "👥 {customers} مشتری در روز · 📦 سرویس {gb} گیگ · 💰 {price} تومان\n\n"
    "فقط دو سؤال کوتاه مانده تا درخواست همکاری شما ثبت شود."
)

# ---------------------------------------------------------------- profit calculator
# Shown to someone with no panel yet: what being a Nexra reseller would earn
# them, worked out from their own numbers. One message, edited in place.
BTN_CALC = "🧮 محاسبه‌ی سود همکاری"
BTN_CALC_START = "🧮 بیا با هم حساب کنیم"
BTN_CALC_NEXT = "ادامه ⬅️"
BTN_CALC_BACK = "➡️ قبلی"
BTN_CALC_BOT_YES = "✅ آره، ربات می‌خوام"
BTN_CALC_BOT_NO = "فعلاً نه"
BTN_CALC_APPLY = "🤝 درخواست همکاری"
BTN_CALC_EDIT = "✏️ تغییر عددها"
CALC_OFFER = (
    "💡 <b>اگه همکار نکسرا بشی، ماهی چقدر درمیاری؟</b>\n\n"
    "با چند سؤال ساده با هم حساب می‌کنیم؛ کمتر از یک دقیقه طول می‌کشه."
)
CALC_UNAVAILABLE = "⏳ محاسبه‌گر فعلاً در دسترس نیست. لطفاً کمی بعد دوباره امتحان کنید."
CALC_STEP_HEADER = "🧮 <b>بیا با هم حساب کنیم</b>  ·  مرحله‌ی {step} از ۴"
CALC_ASK_CUSTOMERS = (
    "👥 روزی حدوداً چند تا مشتری داری؟\n"
    "<i>(یا فکر می‌کنی بتونی داشته باشی)</i>\n\n"
    "👈 <b>{customers} مشتری در روز</b>\n\n"
    "یکی از عددها رو بزن، یا با ➖ ➕ دقیقش کن؛ بعد «ادامه»."
)
CALC_ASK_GB = (
    "📦 هر سرویسی که می‌فروشی معمولاً چند گیگه؟\n\n"
    "👈 <b>سرویس {gb} گیگی</b>\n\n"
    "قیمت خریدش از نکسرا: {cost} تومان"
)
CALC_ASK_PRICE = (
    "💰 این سرویس {gb} گیگی رو چند می‌فروشی؟\n\n"
    "👈 <b>{price} تومان</b>\n\n"
    "خرید از نکسرا: {cost} تومان\n"
    "سود تو از هر سرویس: <b>{per} تومان</b>"
)
CALC_PRICE_LOSS = "⚠️ با این قیمت ضرر می‌کنی؛ قیمت فروش رو بالاتر ببر."
CALC_ASK_BOT = (
    "🤖 <b>ربات فروش اختصاصی هم می‌خوای؟</b>\n\n"
    "یه ربات تلگرام با اسم خودت که ۲۴ ساعته می‌فروشه، رسید کارت‌به‌کارت رو خودکار "
    "تأیید می‌کنه و سرویس رو همون لحظه تحویل می‌ده.\n\n"
    "🎁 اگه شارژ اولیه‌ات بالای {free_gb} گیگ باشه:\n"
    "• راه‌اندازی ربات کاملاً رایگانه\n"
    "• ماه اولش هم رایگانه\n"
    "• بعدش هم اگه استفاده‌ات از ربات خوب باشه، رایگان می‌مونه"
)
CALC_RUNNING = "📈 با همین عددها: حدود <b>{profit} تومان</b> سود در ماه"
CALC_RENDERING = "⏳ دارم حساب می‌کنم…"
CALC_RESULT = (
    "🧮 <b>نتیجه‌ی محاسبه</b>\n\n"
    "👥 {customers} مشتری در روز · 📦 سرویس {gb} گیگ · 💰 {price} تومان\n\n"
    "🛒 فروش ماهانه: {revenue} تومان\n"
    "📊 حجم موردنیاز: {volume} گیگ در ماه\n"
    "💸 خرید حجم از نکسرا: {cost} تومان\n\n"
    "✅ <b>سود خالص ماهانه: {profit} تومان</b>\n\n"
    "{bot}\n\n"
    "اگه آماده‌ای، همین الان درخواست همکاری بده 👇"
)
CALC_RESULT_LOSS = (
    "🧮 <b>نتیجه‌ی محاسبه</b>\n\n"
    "با قیمت {price} تومان برای سرویس {gb} گیگی، هزینه‌ی خرید از قیمت فروش بیشتر می‌شه.\n"
    "«تغییر عددها» رو بزن و قیمت فروش رو بالاتر ببر."
)
CALC_BOT_FREE = (
    "🤖 ربات فروش اختصاصی: 🎁 <b>رایگان</b>\n"
    "با شارژ اولیه‌ی {free_gb} گیگ (حدود {days} روز فروش خودت) راه‌اندازی و ماه اولش رایگانه."
)
CALC_BOT_CONDITION = (
    "🤖 ربات فروش اختصاصی: با شارژ اولیه‌ی بالای {free_gb} گیگ، "
    "راه‌اندازی و ماه اولش کاملاً رایگانه."
)
CALC_BOT_NONE = "🤖 ربات اختصاصی نخواستی؛ هر وقت خواستی می‌تونی اضافه‌ش کنی."
# On the result image. Plain text: no HTML or emoji, the image can't show them.
CARD_LINE_CUSTOMERS = "با {customers} مشتری در روز"
CARD_LINE_PROFIT = "سود خالص ماهانه‌ی تو"
CARD_UNIT = "تومان"
CARD_STAT_SERVICES = "سرویس در ماه"
CARD_STAT_REVENUE = "فروش ماهانه"
CARD_STAT_VOLUME = "گیگ در ماه"
CARD_SHARE_PROFIT = "{percent} درصد فروش، سود خودته"
CARD_SHARE_COST = "{percent} درصد خرید حجم"
CARD_BOT_FREE = "ربات فروش اختصاصی رایگان"
CARD_BOT_CONDITION = "ربات اختصاصی با شارژ {free_gb} گیگی رایگان"
CARD_NOTE = "بر اساس عددهای خودت و تعرفه‌ی امروز نکسرا"

BTN_SEARCH_USER = "🔍 جستجوی کاربر"
ASK_SEARCH_QUERY = "🔍 آیدی عددی تلگرام، یوزرنیم تلگرام یا نام کاربری پنل را وارد نمایید:"
USER_NOT_FOUND = "⚠️ کاربری با این مشخصات یافت نشد."
USER_PROFILE = (
    "👤 <b>{name}</b>\n"
    "🆔 آیدی عددی: <code>{telegram_id}</code>\n"
    "📎 یوزرنیم: {mention}\n"
    "💼 موجودی کیف پول: {wallet:,} تومان\n"
    "💳 جمع بدهی: {debt:,} تومان\n"
)
USER_PROFILE_PANELS = "\n▪️ پنل‌ها:\n{panels}"
USER_PROFILE_PANEL_LINE = "   • <b>{username}</b> — {remaining_gb:.2f} / {initial_gb:.2f} گیگابایت\n"
USER_PROFILE_NO_PANELS = "\n▪️ پنلی متصل نیست.\n"
USER_PROFILE_SUBPANELS_ON = "🆕 ساخت پنل برای همکار: ✅ فعال\n"
USER_PROFILE_SUBPANELS_OFF = "🆕 ساخت پنل برای همکار: ⛔️ غیرفعال\n"
BTN_ENABLE_SUBPANELS = "🆕 فعال‌کردن ساخت پنل"
BTN_DISABLE_SUBPANELS = "🚫 غیرفعال‌کردن ساخت پنل"
SUBPANELS_ENABLED_ADMIN = "✅ ساخت پنل جدید برای این کاربر فعال شد (پنل‌ها: {panels})."
SUBPANELS_DISABLED_ADMIN = "🚫 ساخت پنل جدید برای این کاربر غیرفعال شد (پنل‌ها: {panels})."
SUBPANELS_TOGGLE_FAILED = "⚠️ تغییر انجام نشد: {error}"
SUBPANELS_ENABLED_USER = (
    "✅ قابلیت ساخت پنل جدید برای شما فعال شد.\n"
    "از دکمه‌ی «➕ ساخت پنل جدید» می‌توانید برای همکارتان پنل بسازید."
)
SUBPANELS_NOTICE_NOT_DELIVERED = "ℹ️ پیام فعال‌سازی به کاربر نرسید (احتمالاً ربات را بسته است)."
USER_PROFILE_DEBTS = "\n💰 بدهی‌ها:\n{debts}"
USER_PROFILE_DEBT_LINE = "   • {username}: {amount:,} تومان\n"
USER_PROFILE_NO_DEBTS = "\n✅ بدهی ندارد.\n"
USER_PROFILE_INVOICES = "\n🧾 فاکتورهای باز:\n{invoices}"
USER_PROFILE_INVOICE_LINE = "   • #{id} — {amount:,} تومان ({description})\n"
USER_PROFILE_NO_INVOICES = "\n✅ فاکتور بازی ندارد.\n"
USER_PROFILE_HISTORY = "\n📜 آخرین تراکنش‌ها:\n{history}"
USER_PROFILE_HISTORY_LINE = "   • {kind} — {amount:,} تومان — {status} ({date})\n"
USER_PROFILE_NO_HISTORY = "\n📜 تراکنشی ثبت نشده.\n"

# --- a message the superadmin forwarded to the bot ---
UPDATE_FAILED = (
    "⚠️ انجام این کار با خطا روبه‌رو شد و کامل نشد.\n\n"
    "<code>{reason}</code>\n\n"
    "این پیام را برای پشتیبانی فنی بفرستید."
)
UPDATE_FAILED_TOAST = "⚠️ خطا — جزئیات در پیام بعد"
FORWARD_NOT_A_USER = "👤 این شخص کاربر ربات نیست.\n🆔 آیدی عددی: <code>{telegram_id}</code>"
FORWARD_HIDDEN_USER = (
    "🔒 فرستنده‌ی این پیام ({name}) در تنظیمات حریم خصوصی تلگرام، "
    "اتصال پیام‌های فورواردی به حسابش را بسته است؛ آیدی عددی‌اش قابل دیدن نیست."
)
FORWARD_FROM_CHAT = "📢 این پیام از «{title}» فوروارد شده است.\n🆔 آیدی عددی: <code>{chat_id}</code>"

BTN_DEDUCT_WALLET = "➖ کسر از کیف پول"
BTN_INVOICE_FOR_USER = "🧾 صدور فاکتور"
BTN_DELETE_INVOICE = "🗑 حذف فاکتور"
ASK_DEDUCT_AMOUNT = "➖ چه مبلغی (تومان) از کیف پول این کاربر کسر شود؟"
DEDUCT_SUCCESS = "✅ {amount:,} تومان کسر شد.\n💼 موجودی جدید: {balance:,} تومان"
CHOOSE_INVOICE_TO_DELETE = "🗑 کدام فاکتور حذف شود؟"

KIND_LABELS = {
    "topup": "شارژ حجم",
    "wallet": "شارژ کیف پول",
    "settlement": "تسویه هفتگی",
    "invoice": "پرداخت فاکتور",
    "festival": "خرید جشنواره",
}
STATUS_LABELS = {
    "pending": "در انتظار ⏳",
    "approved": "تأیید ✅",
    "rejected": "رد ❌",
}

BTN_NEW_INVOICE = "🧾 صدور فاکتور"
ASK_INVOICE_TARGET = "🧾 آیدی عددی تلگرام شخصی که فاکتور برایش صادر می‌شود را وارد نمایید:"
ASK_INVOICE_AMOUNT = "💰 مبلغ فاکتور را به تومان وارد نمایید:"
ASK_INVOICE_DESCRIPTION = "📝 توضیحات فاکتور را بنویسید (بابت چه خدماتی است؟):"
ASK_INVOICE_DUE = (
    "⏳ مهلت پرداخت را به روز وارد نمایید (مثلاً <b>5</b> یعنی ۵ روز دیگر)، "
    "یا یکی از گزینه‌ها را انتخاب کنید.\n\n"
    "⛔️ اگر فاکتور تا پایان مهلت پرداخت نشود، پنل‌های کاربر همان لحظه به علت بدهی مسدود می‌شوند."
)
# The monthly server fee for a customer's sales bot (bot/server_fees.py).
BOT_FEE_DESCRIPTION = (
    "هزینه‌ی سرور ربات فروش {bot} — ۳۰ روز از {start} تا {end} "
    "({eur:g} یورو، هر یورو {rate:,} تومان)"
)
BOT_FEE_ADMIN_NOTICE = (
    "🧾 <b>فاکتور هزینه‌ی سرور ربات صادر شد</b> #{id}\n\n"
    "🤖 ربات: {bot}\n"
    "▪️ پنل: {panel}\n"
    "👤 آیدی عددی: <code>{telegram_id}</code>\n"
    "💰 مبلغ: {amount:,} تومان ({eur:g} یورو × {rate:,} تومان، {source})\n"
    "⏳ مهلت پرداخت: {due}"
)
EUR_SOURCE_API = "قیمت لحظه‌ای"
EUR_SOURCE_LAST = "آخرین قیمت دریافت‌شده"
EUR_SOURCE_MANUAL = "قیمت دستی"
BOT_FEE_WHEN_DAYS = "{date} ({days} روز دیگر)"
BOT_FEE_WHEN_TODAY = "{date} (امروز)"
BOT_FEE_UPCOMING_HEADER = "🤖 <b>هزینه‌ی سرور ربات فروش</b>\n━━━━━━━━━━━━━━━\n"
BOT_FEE_UPCOMING_LINE = "▪️ {bot}\n   فاکتور بعدی: <b>{when}</b> — {eur:g} یورو برای ۳۰ روز\n"
BOT_FEE_UPCOMING_OFF = "▪️ {bot}\n   غیرفعال — فاکتوری صادر نمی‌شود\n"
BTN_BOT_FEES = "🤖 فاکتور ربات‌ها"
BOT_FEES_ADMIN_HEADER = "🤖 <b>فاکتور هزینه‌ی سرور ربات‌ها</b> ({eur:g} یورو هر ۳۰ روز)\n━━━━━━━━━━━━━━━\n"
BOT_FEES_ADMIN_LINE = "▪️ {bot} · پنل {panel}\n   فاکتور بعدی: <b>{when}</b>{note}\n"
BOT_FEES_ADMIN_OFF = "▪️ {bot} · پنل {panel}\n   غیرفعال — فاکتوری صادر نمی‌شود\n"
BOT_FEES_NO_TELEGRAM = " ⚠️ آیدی تلگرام ندارد"
BOT_FEES_NONE = "🤖 هیچ ربات فروشی به ادمینی اختصاص داده نشده است."
BOT_FEE_NOT_DELIVERED = "ℹ️ پیام فاکتور به کاربر نرسید (احتمالاً ربات را بسته است)."
BOT_FEE_NO_TELEGRAM = (
    "⚠️ فاکتور هزینه‌ی سرور ربات «{bot}» صادر نشد: پنل «{panel}» آیدی تلگرام ندارد. "
    "آیدی را در نکسرا پنل برایش ثبت کنید تا فاکتور صادر شود."
)
BOT_FEE_NO_RATE = (
    "⚠️ فاکتورهای هزینه‌ی سرور ربات صادر نشدند: قیمت یورو دریافت نشد و قیمت دستی هم تنظیم نشده است.\n"
    "از «⚙️ تنظیمات ← 💶 قیمت یورو» یک قیمت دستی بگذارید؛ فاکتورها در اجرای بعدی صادر می‌شوند."
)
BTN_SET_EUR_RATE = "💶 قیمت یورو"
EUR_RATE_STATUS = (
    "💶 <b>قیمت یورو</b>\n\n"
    "قیمت لحظه‌ای: {live}\n"
    "فاکتور هزینه‌ی سرور ربات ({eur:g} یورو) با این قیمت: {fee}\n\n"
    "قیمت دستی (فقط وقتی قیمت لحظه‌ای در دسترس نیست): {manual}"
)
BTN_SET_EUR_MANUAL = "✏️ تنظیم قیمت دستی"
ASK_EUR_RATE = "💶 قیمت هر یورو را به تومان بفرستید؛ «-» قیمت دستی را پاک می‌کند:"
EUR_RATE_UNAVAILABLE = "در دسترس نیست"
EUR_RATE_NOT_SET = "تنظیم نشده"
EUR_RATE_SAVED = "✅ قیمت دستی یورو روی {rate:,} تومان تنظیم شد."
EUR_RATE_CLEARED = "✅ قیمت دستی یورو پاک شد."
INVOICE_LOCK_NOTE = (
    "\n\n⛔️ در صورت عدم پرداخت تا پایان مهلت، پنل شما به‌صورت خودکار به علت بدهی مسدود می‌شود."
)
INVALID_INVOICE_DUE = "⚠️ مهلت باید یک عدد بین ۱ تا ۳۶۵ (روز) باشد. لطفاً دوباره وارد نمایید:"
DUE_1_DAY = "📅 ۱ روز"
DUE_5_DAYS = "📅 ۵ روز"
DUE_3_DAYS = "📅 ۳ روز"
DUE_1_WEEK = "📅 یک هفته"
DUE_NONE = "♾ بدون مهلت"
INVOICE_CREATED = (
    "✅ فاکتور #{id} صادر شد.\n\n"
    "👤 آیدی عددی: {telegram_id}\n"
    "💰 مبلغ: {amount:,} تومان\n"
    "⏳ مهلت: {due}\n\n"
    "فاکتور برای ایشان ارسال شد."
)
INVOICE_CREATE_NOT_DELIVERED = "⚠️ فاکتور ثبت شد اما ارسال آن به کاربر ناموفق بود (احتمالاً ربات را استارت نکرده)."
INVOICE_FOR_CUSTOMER = (
    "🧾 فاکتور جدید #{id}\n\n"
    "💰 مبلغ قابل پرداخت: {amount:,} تومان\n"
    "📝 بابت: {description}\n"
    "⏳ مهلت پرداخت: {due}\n\n"
    "برای پرداخت، دکمه‌ی زیر را بزنید."
)
INVOICE_REMINDER = (
    "⚠️ یادآوری فاکتور پرداخت‌نشده #{id}\n\n"
    "💰 مبلغ: {amount:,} تومان\n"
    "📝 بابت: {description}\n"
    "⏳ مهلت: {due}\n\n"
    "لطفاً در اسرع وقت نسبت به پرداخت اقدام نمایید."
)

# --- one message per customer, however many bills they have ---
OWED_LINE_WEEKLY = "▪️ پنل «{username}»: {amount:,} تومان\n"
OWED_LINE_WEEKLY_OVERDUE = "▪️ پنل «{username}»: {amount:,} تومان — {days} روز از موعد گذشته\n"
OWED_LINE_INVOICE = "▪️ فاکتور #{id} ({description}): {amount:,} تومان — مهلت {due}\n"
WEEKLY_REMINDER_MULTI = (
    "🗓 یادآوری تسویه‌ی هفتگی\n\n"
    "{lines}\n"
    "💰 جمع: <b>{total:,}</b> تومان\n\n"
    "لطفاً تا پایان هفته نسبت به تسویه اقدام نمایید.\n"
    "⛔️ اگر این مبلغ تا ۲۴ ساعت پس از تسویه‌ی جمعه پرداخت نشود، پنل شما به‌صورت خودکار مسدود می‌شود."
)
OVERDUE_REMINDER_MULTI = (
    "⚠️ بدهی‌های پرداخت‌نشده\n\n"
    "{lines}\n"
    "💰 جمع: <b>{total:,}</b> تومان\n\n"
    "لطفاً در اسرع وقت نسبت به تسویه اقدام نمایید."
)
SETTLEMENT_LINE_PAID = "▪️ پنل «{username}»: {paid:,} تومان از کیف پول تسویه شد ✅\n"
SETTLEMENT_LINE_LEFT = "▪️ پنل «{username}»: {remaining:,} تومان باقی‌مانده (از کیف پول: {paid:,})\n"
WEEKLY_SETTLEMENT_MULTI = (
    "🗓 زمان تسویه‌ی هفتگی رسید.\n\n"
    "{lines}\n"
    "💰 باقی‌مانده جهت پرداخت: <b>{remaining:,}</b> تومان"
    "{lock_line}"
)
WEEKLY_WALLET_SETTLED_MULTI = (
    "✅ بدهی هفتگی همه‌ی پنل‌های شما از کیف پول تسویه شد.\n\n"
    "{lines}\n"
    "💼 موجودی کیف پول: {balance:,} تومان"
)
BTN_PAY_INVOICE = "💳 پرداخت فاکتور"
INVOICE_PAYMENT_INSTRUCTIONS = (
    "💳 لطفاً مبلغ {amount:,} تومان را به شماره کارت زیر واریز نمایید:\n\n"
    "<code>{card_number}</code>\n\n"
    "پس از واریز، تصویر رسید را ارسال نمایید."
)
INVOICE_RECEIPT_SUBMITTED = "⏳ رسید فاکتور ثبت شد. پس از بررسی، فاکتور تسویه خواهد شد."
INVOICE_PAID_CUSTOMER = "✅ فاکتور #{id} تسویه شد. سپاس از پرداخت شما."
INVOICE_PART_PAID_CUSTOMER = (
    "✅ مبلغ {paid:,} تومان از فاکتور #{id} پرداخت شد.\n"
    "💰 باقی‌مانده‌ی فاکتور: {remaining:,} تومان"
)
INVOICE_PAID_WITH_CREDIT = (
    "✅ فاکتور #{id} تسویه شد. سپاس از پرداخت شما.\n"
    "💼 مبلغ اضافه ({excess:,} تومان) به کیف پول شما افزوده شد. موجودی: {balance:,} تومان"
)

# --- paying part of a bill ---
BTN_PAY_PART = "💵 پرداخت بخشی از مبلغ"
ASK_PART_AMOUNT = (
    "💵 مبلغ قابل پرداخت: {remaining:,} تومان\n\n"
    "چه مبلغی (تومان) را اکنون پرداخت می‌کنید؟"
)
INVALID_PART_AMOUNT = "⚠️ مبلغ باید عددی بین ۱ و {remaining:,} تومان باشد."
PART_RECEIPT_SUBMITTED = "⏳ رسید پرداخت ثبت شد. پس از بررسی، این مبلغ از بدهی شما کسر خواهد شد."
PART_PAYMENT_NOTE = "پس از تأیید، این مبلغ از بدهی شما کسر می‌شود و باقی‌مانده باز می‌ماند."
INVOICE_ALREADY_PAID = "ℹ️ این فاکتور قبلاً تسویه شده است."
INVOICE_NOT_FOUND = "⚠️ فاکتور یافت نشد."

BTN_INVOICES = "🧾 فاکتورهای باز"
NO_INVOICES = "✅ هیچ فاکتور پرداخت‌نشده‌ای وجود ندارد."
BTN_MY_INVOICES = "🧾 فاکتورهای من"

# --- getting into the panel ---
# Same panel behind both: panel.* sits on an Iranian network and answers from
# inside the country, weare.* answers from outside it.
PANEL_URL_WITH_VPN = "https://weare.nexradns.site/dashboard/login"
PANEL_URL_WITHOUT_VPN = "https://panel.nexradns.site/dashboard/login"
BTN_PANEL_LOGIN = "🔐 ورود به پنل"
BTN_LOGIN_WITH_VPN = "🌐 ورود به پنل با VPN"
BTN_LOGIN_WITHOUT_VPN = "📶 ورود به پنل بدون VPN"
PANEL_LOGIN_TEXT = (
    "🔐 <b>ورود به پنل</b>\n"
    "\n"
    "اگر VPN شما روشن است گزینه‌ی «با VPN» و اگر خاموش است گزینه‌ی «بدون VPN» را انتخاب نمایید.\n\n"
    "نام کاربری و رمز عبور در هر دو یکسان است."
)
NO_MY_INVOICES = "✅ فاکتور پرداخت‌نشده‌ای ندارید."

BTN_CREATE_ADMIN = "🆕 ساخت پنل جدید (ادمین)"
ASK_NEW_ADMIN_USERNAME = "🆕 نام کاربری پنل جدید را وارد نمایید:"
ASK_NEW_ADMIN_PASSWORD = "🔑 رمز عبور پنل جدید را وارد نمایید:"
ASK_NEW_ADMIN_PANEL = "▪️ پنل مرزبان مقصد را انتخاب نمایید:"
ASK_NEW_ADMIN_TRAFFIC = "📊 حجم اولیه را به گیگابایت وارد نمایید (۰ برای بدون حجم):"
ASK_NEW_ADMIN_EXPIRY = "📅 مدت اعتبار را به روز وارد نمایید (یا «-» برای بدون انقضا):"
ASK_NEW_ADMIN_TELEGRAM = "👤 آیدی عددی تلگرام کاربر را وارد نمایید (یا «-» برای خالی):"
CREATING_ADMIN = "⏳ در حال ساخت پنل..."
NO_MARZBAN_PANELS = "⚠️ هیچ پنل مرزبانی در نکسرا ثبت نشده است."
# Deliberately plain and in English: this is the message that gets handed
# straight to the new reseller, so it is written to be forwarded as it stands.
# What the owner of a new panel receives. No expiry date on purpose.
CREATE_ADMIN_SUCCESS = (
    "✅ <b>پنل شما ایجاد شد.</b>\n\n"
    "👤 نام کاربری: <code>{username}</code>\n"
    "🔑 رمز عبور: <code>{password}</code>\n"
    "📊 حجم: {traffic_gb:g} گیگابایت\n\n"
    "🌐 ورود به پنل:\n"
    "{url_without_vpn} (بدون وی‌پی‌ان)\n"
    "{url_with_vpn} (با وی‌پی‌ان)\n\n"
    "🔔 ربات هشدارها: {alarm_bot}\n"
    "🤖 ربات مدیریت و شارژ پنل: {manager_bot}"
)
CREATE_ADMIN_NOT_DELIVERED = (
    "ℹ️ پنل ساخته شد، اما ارسال مشخصات به کاربر ممکن نبود "
    "(احتمالاً هنوز ربات را استارت نکرده است). پیام بالا را برایش فوروارد کنید."
)
PANEL_CHOICE_EXPIRED = "⚠️ این فهرست منقضی شده است؛ لطفاً مجدداً از ابتدا اقدام نمایید."
CREATE_ADMIN_FAILED = "⚠️ ساخت پنل ناموفق بود: {error}"

# A reseller making a panel for a colleague of theirs, out of their own traffic.
ASK_SUBPANEL_KIND = (
    "➕ <b>ساخت پنل برای همکار</b>\n"
    "━━━━━━━━━━━━━━━\n"
    "پنل جدید جدا از پنل خودتان است: چیزی از حجم پنل شما کم نمی‌شود و حجم آن را "
    "جداگانه پرداخت می‌کنید؛ پنل بعد از پرداخت ساخته می‌شود. پنل جدید در «پنل‌های من» شما هم دیده می‌شود "
    "و شارژ، هشدارها و فاکتورهای آن با خود شماست.\n\n"
    "🔷 <b>پنل نکسرا:</b> همان پنل همیشگی، با نام نکسرا و دکمه‌های پشتیبانی و شارژ.\n\n"
    "⚪️ <b>پنل بدون نشانی از نکسرا:</b> بدون نام و لوگوی نکسرا و بدون دکمه‌های پشتیبانی و پرداخت؛ "
    "می‌توانید با خیال راحت آن را به همکارتان بدهید.\n\n"
    "نوع پنل را انتخاب نمایید:"
)
BTN_SUBPANEL_NEXRA = "🔷 ساخت پنل نکسرا"
BTN_SUBPANEL_PLAIN = "⚪️ ساخت پنل بدون نشانی از نکسرا"
ASK_SUBPANEL_SOURCE = "▪️ پنل جدید روی سرورِ کدام پنل شما ساخته شود؟"
ASK_SUBPANEL_USERNAME = (
    "👤 نام کاربری پنل جدید را وارد نمایید:\n"
    "(فقط حروف انگلیسی، عدد و _ . - ؛ بین ۵ تا ۳۲ کاراکتر)"
)
INVALID_SUBPANEL_USERNAME = (
    "⚠️ این نام کاربری قابل قبول نیست. فقط حروف انگلیسی، عدد و _ . - مجاز است "
    "و طول آن باید بین ۵ تا ۳۲ کاراکتر باشد. لطفاً دوباره وارد نمایید:"
)
SUBPANEL_USERNAME_TAKEN = "⚠️ این نام کاربری قبلاً گرفته شده است. لطفاً نام دیگری وارد نمایید:"
ASK_SUBPANEL_PASSWORD = (
    "🔑 رمز عبور پنل جدید را وارد نمایید:\n"
    "حداقل ۶ کاراکتر، با حروف انگلیسی و عدد (هر دو)، بدون فاصله."
)
INVALID_SUBPANEL_PASSWORD = (
    "⚠️ رمز عبور قابل قبول نیست.\n"
    "باید حداقل ۶ کاراکتر باشد و هم حرف انگلیسی و هم عدد داشته باشد (مثلاً nexra2026)، بدون فاصله.\n"
    "لطفاً دوباره وارد نمایید:"
)
EASY_PASSWORD = (
    "⚠️ این رمز خیلی ساده است و راحت حدس زده می‌شود.\n"
    "لطفاً رمزی انتخاب نمایید که مثل abc123 یا pass1234 نباشد:"
)
SUBPANEL_SOURCE_LOCKED = (
    "⛔️ پنل «{source}» مسدود، غیرفعال یا منقضی است و نمی‌توان از حجم آن پنل جدید ساخت."
)
SUBPANEL_FAILED = "⚠️ ساخت پنل ناموفق بود: {error}"
# Written to be forwarded to the colleague as it stands, like
# CREATE_ADMIN_SUCCESS, and with nothing in it that leads back to Nexra.
SUBPANEL_SUCCESS_PLAIN = (
    "✅ <b>پنل شما ایجاد شد.</b>\n\n"
    "👤 نام کاربری: <code>{username}</code>\n"
    "🔑 رمز عبور: <code>{password}</code>\n"
    "📊 حجم: {traffic_gb:g} گیگابایت\n\n"
    "🌐 ورود به پنل:\n"
    "{url_without_vpn} (بدون وی‌پی‌ان)\n"
    "{url_with_vpn} (با وی‌پی‌ان)"
)
SUBPANEL_PAY_FIRST = (
    "📝 مشخصات پنل «{username}» ثبت شد.\n\n"
    "💳 پنل بعد از پرداخت حجم آن ساخته می‌شود و مشخصات ورودش همین‌جا برایتان ارسال می‌شود. "
    "حداقل حجم پنل جدید {min_gb:g} گیگابایت است."
)
SUBPANEL_CREATED_NOTE = (
    "✅ پنل «{username}» با {traffic_gb:g} گیگابایت ساخته شد. "
    "پیام بالا را برای همکارتان فوروارد کنید.\n\n"
    "این پنل در «پنل‌های من» شما هم دیده می‌شود و شارژهای بعدی آن هم با خود شماست."
)
# To the superadmins, the moment a reseller's new panel is made.
SUBPANEL_CREATED_SUPERADMIN = (
    "🆕 <b>پنل جدید ساخته شد</b>\n\n"
    "▪️ پنل: <code>{username}</code>\n"
    "🏷 نوع: {kind}\n"
    "🖥 روی سرورِ پنل: {source}\n"
    "📊 حجم: {traffic_gb:g} گیگابایت\n\n"
    "👤 سازنده: {full_name} ({mention})\n"
    "🆔 آیدی عددی: <code>{telegram_id}</code>"
)
# On the superadmin's copy of a receipt that pays for a new panel.
SUBPANEL_RECEIPT_NOTE = "\n🆕 ساخت پنل جدید ({kind}) روی سرورِ پنل «{source}»"
SUBPANEL_KIND_NEXRA = "نکسرا"
SUBPANEL_KIND_PLAIN = "بدون نشانی از نکسرا"
# The login link handed out with a white-label panel. "?wl=1" makes the panel
# show its plain login page; keep it on whatever address goes here. Change it
# to a domain without "nexra" in it for the panel to carry no trace of us.
PANEL_URL_WHITE_LABEL = "https://panel.nexradns.site/dashboard/login?wl=1"
PANEL_URL_WHITE_LABEL_WITH_VPN = "https://weare.nexradns.site/dashboard/login?wl=1"

BTN_BACKUP = "📦 دریافت بکاپ"
BACKUP_CAPTION = (
    "📦 بکاپ ربات\n\n"
    "🗓 تاریخ: {date}\n"
    "📁 حجم: {size:.2f} مگابایت\n"
    "{media}"
)
BACKUP_WITH_MEDIA = "🧾 شامل دیتابیس و رسیدها"
BACKUP_WITHOUT_MEDIA = "⚠️ فقط دیتابیس (حجم رسیدها از حد مجاز تلگرام بیشتر بود)"
BACKUP_RUNNING = "⏳ در حال تهیه‌ی بکاپ..."
BACKUP_FAILED = "⚠️ تهیه‌ی بکاپ ناموفق بود."

BTN_BROADCAST = "📣 پیام همگانی"
ASK_BROADCAST_TEXT = (
    "📣 پیامی که برای همه‌ی کاربران ارسال شود را بفرستید.\n"
    "متن، عکس یا ویدیو با کپشن؛ ایموجی پریمیوم، متن پررنگ و لینک همان‌طور که نوشته‌اید ارسال می‌شوند."
)
BROADCAST_EMPTY = "⚠️ پیام خالی بود؛ ارسال نشد."
BROADCAST_RESULT = "📣 پیام همگانی ارسال شد.\n✅ موفق: {sent}\n❌ ناموفق: {failed}"
BROADCAST_PREFIX = "📣 اطلاعیه:\n\n"

BTN_TUTORIALS = "📚 آموزش‌ها"
NO_TUTORIALS = "ℹ️ هنوز آموزشی ثبت نشده است."
TUTORIALS_LIST_TEXT = "📚 لطفاً آموزش موردنظر را انتخاب نمایید:"
BTN_ADD_TUTORIAL = "➕ افزودن آموزش"
BTN_DELETE_TUTORIAL = "🗑 حذف آموزش"
BTN_VIEW_TUTORIALS = "👁 مشاهده آموزش‌ها"

# --- superadmin sections ---
BTN_SEC_PANELS = "🗄 مدیریت پنل‌ها"
BTN_SEC_FINANCE = "💳 امور مالی"
BTN_SEC_USERS = "👥 کاربران"
BTN_SEC_SETTINGS = "⚙️ تنظیمات"
BTN_BACK = "🔙 بازگشت"
BTN_SEC_SALES_BOTS = "🤖 ربات‌های فروش"
BTN_SEC_TUNNELS = "🛰 تانل‌ها"

# --- sales bots (installed over SSH) ---
BTN_NEW_SALES_BOT = "➕ ساخت ربات فروش"
BTN_SALES_BOTS = "📋 لیست ربات‌ها"
BTN_BOTS_HEALTH = "🩺 بررسی سلامت"
BTN_BOTS_REPAIR = "🔧 تعمیر دیتابیس"
BTN_BOTS_UPDATE = "♻️ بروزرسانی ربات‌ها"
BTN_BOTS_BACKUP = "💾 بکاپ فوری"
BTN_BOTS_NEXRA_URL = "🔁 تغییر آدرس پنل Nexra"
BTN_BOTS_PRODUCTS = "🛒 محصولات ربات‌ها"
BTN_SERVERS = "🖥 سرورها"
BTN_ADD_SERVER = "➕ افزودن سرور"
BTN_BOTS_MIGRATE = "⬆️ انتقال ربات‌های PHP به Go"

# --- tunnels (TunnelManager + Backhaul monitor) ---
BTN_TM_STATUS = "📊 وضعیت کلی"
BTN_TM_DOMAINS = "🌐 دامنه‌ها"
BTN_TM_LINKS = "🔗 وضعیت تانل‌ها"
BTN_TM_CHECK = "🔄 بررسی فوری"
BTN_TM_SCAN = "🔍 جستجوی تانل‌ها"
BTN_TM_BACKUP = "🗄 بکاپ تانل‌ها"
BTN_TM_OBSERVE = "👁 حالت نظارت"
BTN_TM_CONNECT = "🔌 اتصال TunnelManager"
BTN_BACKHAUL = "📡 مانیتور Backhaul"
BTN_TOGGLE_TUNNELS = "🛰 بخش تانل‌ها (روشن/خاموش)"
TUNNELS_ON = "🛰 بخش تانل‌ها روشن شد و در منوی اصلی آمد."
TUNNELS_OFF = "🛰 بخش تانل‌ها خاموش شد و از منوی اصلی رفت. هر وقت خواستید از همین‌جا روشنش کنید."
TUNNELS_DISABLED = "🛰 بخش تانل‌ها خاموش است. از ⚙️ تنظیمات ← «🛰 بخش تانل‌ها» روشنش کنید."
SECTION_PANELS = "🗄 مدیریت پنل‌ها — یک گزینه را انتخاب نمایید:"
SECTION_FINANCE = "💳 امور مالی — یک گزینه را انتخاب نمایید:"
SECTION_USERS = "👥 کاربران — یک گزینه را انتخاب نمایید:"
SECTION_SETTINGS = "⚙️ تنظیمات — یک گزینه را انتخاب نمایید:"
SECTION_TUTORIALS = "📚 آموزش‌ها — یک گزینه را انتخاب نمایید:"
SECTION_SALES_BOTS = (
    "🤖 ربات‌های فروش — ساخت و نگهداری ربات‌های فروش روی سرورهای خودتان.\n"
    "ربات جدید روی IP سرور ساخته می‌شود؛ دامنه و SSL لازم نیست."
)
SECTION_TUNNELS = "🛰 تانل‌ها — وضعیت و مدیریت TunnelManager و Backhaul:"
BACK_TO_MENU = "🔙 منوی اصلی"
TUTORIALS_DELETE_TEXT = "🗑 کدام آموزش حذف شود؟"
CONFIRM_DELETE_TUTORIAL = (
    "🗑 حذف آموزش «{title}»\n\n"
    "این عمل قابل بازگشت نیست؛ آیا مطمئن هستید؟"
)
BTN_CONFIRM_DELETE = "🗑 بله، حذف شود"
BTN_KEEP = "↩️ انصراف"
TUTORIAL_DELETED = "✅ آموزش «{title}» حذف شد."
TUTORIAL_NOT_FOUND = "⚠️ این آموزش پیش‌تر حذف شده است."
DELETE_CANCELLED = "↩️ حذف لغو شد."
ASK_TUTORIAL_TITLE = "📚 لطفاً عنوان آموزش را وارد نمایید:"
ASK_TUTORIAL_CONTENT = (
    "📎 محتوای آموزش را ارسال نمایید.\n\n"
    "▫️ می‌توانید پست موردنظر را از کانال آموزش‌ها فوروارد کنید (پیشنهادی — "
    "با ویرایش پست در کانال، آموزش هم به‌روز می‌شود)\n"
    "▫️ یا مستقیماً متن، عکس، ویدیو یا فایل بفرستید"
)
INVALID_TUTORIAL_CONTENT = "⚠️ نوع محتوای ارسالی پشتیبانی نمی‌شود. لطفاً متن، عکس، ویدیو یا فایل ارسال نمایید."
TUTORIAL_ADDED_CONFIRM = "✅ آموزش «{title}» با موفقیت اضافه شد."
TUTORIAL_UNAVAILABLE = (
    "⚠️ در حال حاضر این آموزش در دسترس نیست. لطفاً به پشتیبانی اطلاع دهید."
)

# --- one list of bills: invoices and weekly credit are the same thing to a customer ---
TIMING_OPEN = "♾ بدون مهلت"
TIMING_DUE_IN = "⏳ {days} روز تا موعد"
TIMING_DUE_TODAY = "⏳ موعد: امروز"
TIMING_OVERDUE = "⏰ {days} روز از موعد گذشته"
TIMING_OVERDUE_TODAY = "⏰ موعد امروز گذشت"
WHEN_TODAY = "امروز"
WHEN_DAYS_AGO = "{days} روز پیش"

BILLS_SUMMARY = (
    "🧾 <b>فاکتورهای باز</b>\n"
    "\n"
    "💰 جمع کل: <b>{total:,}</b> تومان\n"
    "👥 {customers} مشتری · {count} مورد\n"
    "⏰ سررسید گذشته: {overdue_count} مورد ({overdue_total:,} تومان)"
)
BILLS_CUSTOMER_HEADER = (
    "👤 <b>{name}</b> · {mention}\n"
    "🆔 <code>{telegram_id}</code>\n"
    "💰 جمع بدهی: <b>{total:,}</b> تومان\n"
    "─────────────\n"
)
BILL_INVOICE_ITEM = (
    "▫️ <b>فاکتور #{id}</b> · {amount:,} تومان\n"
    "     {description}\n"
    "     {timing}\n"
)
BILL_PART_PAID = "     💵 {paid:,} تومان پرداخت شده\n"
BILL_WEEKLY_ITEM = (
    "▫️ <b>پرداخت هفتگی</b> · {amount:,} تومان\n"
    "     پنل {username}\n"
    "     {timing}\n"
)
BILL_LAST_WARNED = "     🔔 آخرین هشدار: {when}\n"
BTN_WARN_INVOICE = "⚠️ هشدار · #{id}"
BTN_WARN_WEEKLY = "⚠️ هشدار · {username}"

MY_BILLS_SUMMARY = (
    "🧾 <b>بدهی‌های پرداخت‌نشده‌ی شما</b>\n"
    "💰 جمع بدهی: <b>{total:,}</b> تومان · {count} مورد"
)

# --- a panel locked for non-payment ---
SUSPENDED_NOTICE = (
    "⛔️ <b>پنل شما مسدود شد</b>\n"
    "\n"
    "متأسفانه پنل شما به علت عدم پرداخت فاکتور پرداخت هفتگی مسدود شد "
    "و تا پرداخت، ورود به پنل ممکن نیست.\n\n"
    "💰 جمع بدهی: <b>{total:,}</b> تومان · {count} مورد\n\n"
    "برای جلوگیری از قطع شدن کانفیگ یوزرها، نسبت به پرداخت فاکتورها اقدام کنید. "
    "پس از پرداخت، دسترسی پنل با همان رمز قبلی به‌صورت خودکار برمی‌گردد."
)
SUSPENDED_NOTICE_INVOICE = (
    "⛔️ <b>پنل شما مسدود شد</b>\n"
    "━━━━━━━━━━━━━━━\n"
    "متأسفانه پنل شما به علت پرداخت‌نشدن فاکتور تا پایان مهلت آن مسدود شد "
    "و تا پرداخت، ورود به پنل ممکن نیست.\n\n"
    "💰 جمع بدهی: <b>{total:,}</b> تومان · {count} مورد\n\n"
    "پس از پرداخت فاکتور، دسترسی پنل با همان رمز قبلی به‌صورت خودکار برمی‌گردد."
)
BTN_SHOW_ALL_BILLS = "🧾 نمایش همه فاکتورها"
# Shown when a locked customer opens the bot or tries to reach the panel, so
# the lock is explained wherever they look, not only in a notice they missed.
SUSPENDED_REMINDER = (
    "⛔️ <b>پنل شما مسدود است</b>\n"
    "\n"
    "پنل «{panels}» به علت عدم پرداخت فاکتور پرداخت هفتگی مسدود شده است، "
    "به همین دلیل ورود با رمز قبلی ممکن نیست.\n\n"
    "پس از پرداخت، دسترسی پنل با همان رمز قبلی به‌صورت خودکار برمی‌گردد."
)
SUSPENDED_CANNOT_CHANGE_PASSWORD = (
    "⛔️ پنل «{username}» به علت عدم پرداخت مسدود است و تا پرداخت فاکتورها، رمز آن قابل تغییر نیست."
)
# Sent ahead of a lock, at each of the hours in enforcement.WARNING_HOURS.
LOCK_WARNING = (
    "⚠️ <b>هشدار مسدود شدن پنل</b>\n"
    "\n"
    "فاکتور پرداخت هفتگی شما هنوز پرداخت نشده است.\n\n"
    "▪️ پنل: {panels}\n"
    "💰 مبلغ بدهی: <b>{amount:,}</b> تومان\n\n"
    "⛔️ در صورت عدم پرداخت تا {deadline}، پنل شما به‌صورت خودکار مسدود می‌شود "
    "و ورود به پنل ممکن نخواهد بود."
)
LOCK_WARNING_INVOICE = (
    "⚠️ <b>هشدار مسدود شدن پنل</b>\n"
    "━━━━━━━━━━━━━━━\n"
    "فاکتور {invoices} شما هنوز پرداخت نشده است.\n\n"
    "💰 مبلغ: <b>{amount:,}</b> تومان\n\n"
    "⛔️ در صورت عدم پرداخت تا {deadline}، پنل شما به‌صورت خودکار مسدود می‌شود "
    "و ورود به پنل ممکن نخواهد بود."
)
LOCK_DEADLINE = "<b>{when}</b> (حدود {hours} ساعت دیگر)"
LOCK_DEADLINE_DAYS = "<b>{when}</b> (حدود {days} روز دیگر)"
BTN_PAY_ALL_BILLS = "💳 پرداخت همه فاکتورها"
UNSUSPENDED_NOTICE = (
    "✅ <b>پنل شما باز شد</b>\n"
    "\n"
    "پرداخت شما ثبت شد و دسترسی پنل‌تان برقرار است.\n"
    "از همراهی شما سپاسگزاریم."
)
PAY_ALL_INSTRUCTIONS = (
    "💳 <b>پرداخت همه فاکتورها</b>\n"
    "\n"
    "💰 مبلغ کل: <b>{amount:,}</b> تومان · {count} مورد\n\n"
    "لطفاً مبلغ بالا را به شماره کارت زیر واریز کنید و سپس عکس رسید را ارسال نمایید:\n\n"
    "💳 <code>{card_number}</code>\n\n"
    "پس از تأیید، همه‌ی بدهی‌های شما تسویه می‌شود."
)
PAY_ALL_SUBMITTED = "✅ رسید شما ثبت شد و پس از بررسی، همه‌ی بدهی‌هایتان تسویه می‌شود."
PAY_ALL_NOTHING = "✅ در حال حاضر بدهی پرداخت‌نشده‌ای ندارید."
SETTLE_ALL_APPROVED_ADMIN = (
    "✅ پرداخت شما تأیید شد و همه‌ی بدهی‌هایتان تسویه شد.\n"
    "💰 مبلغ: {amount:,} تومان"
)
SETTLE_ALL_APPROVED_WITH_CREDIT = (
    "✅ پرداخت شما تأیید شد و همه‌ی بدهی‌هایتان تسویه شد.\n"
    "💰 مازاد پرداخت: {excess:,} تومان به کیف پول شما اضافه شد.\n"
    "👛 موجودی کیف پول: {balance:,} تومان"
)

# --- locking a panel by hand, independent of what anyone owes ---
BTN_LOCK_PANELS = "⛔️ مسدود کردن پنل‌ها"
BTN_UNLOCK_PANELS = "✅ آزاد کردن پنل‌ها"
BTN_CONFIRM_LOCK = "⛔️ بله، مسدود شود"
BTN_CONFIRM_UNLOCK = "✅ بله، آزاد شود"
CONFIRM_LOCK = (
    "⛔️ <b>مسدود کردن پنل‌های این کاربر</b>\n\n"
    "رمز همه‌ی پنل‌های او عوض می‌شود و دسترسی‌اش به مرزبان و نکسرا قطع می‌شود.\n"
    "یوزرهای خودش قطع نمی‌شوند.\n\n"
    "مطمئن هستید؟"
)
CONFIRM_UNLOCK = (
    "✅ <b>آزاد کردن پنل‌های این کاربر</b>\n\n"
    "رمز قبلی هر پنل بازگردانده می‌شود.\n\n"
    "تا کی قفل خودکار برای او خاموش بماند؟ بعد از آن، اگر هنوز بدهی داشته باشد، "
    "با همان هشدارهای ۱۲ و ۲ ساعته دوباره مسدود می‌شود."
)
BTN_RESPITE_1 = "⏳ ۱ روز مهلت"
BTN_RESPITE_3 = "⏳ ۳ روز مهلت"
BTN_RESPITE_7 = "⏳ ۷ روز مهلت"
BTN_RESPITE_PAID = "♾ تا وقتی پرداخت کند"
UNLOCKED_RESPITE_TOAST = "✅ آزاد شد. قفل خودکار تا {until} خاموش است."
UNLOCKED_UNTIL_PAID_TOAST = "✅ آزاد شد. تا پرداخت بدهی، دوباره خودکار مسدود نمی‌شود."
# Added to the customer's unlock notice when there is still something to pay.
UNSUSPENDED_RESPITE_NOTE = "\n\n⏳ تا {until} فرصت پرداخت برای باقی مبلغ اعمال شد 🙏🏻"
LOCK_CANCELLED = "↩️ لغو شد."

# --- every panel currently locked, in one place ---
BTN_LOCKED_PANELS = "⛔️ پنل‌های مسدود"
LOCKED_LIST_HEADER = "⛔️ <b>پنل‌های مسدود</b> — {panels} پنل از {people} نفر\n\n"
LOCKED_LIST_NONE = "✅ در حال حاضر هیچ پنلی مسدود نیست."
LOCKED_LINE = (
    "▫️ <b>{panels}</b>\n"
    "   👤 {who} · <code>{telegram_id}</code>\n"
    "   🔒 {reason} · از {since}\n"
    "   💰 بدهی: {owed:,} تومان\n\n"
)
LOCK_REASON_UNPAID = "عدم پرداخت"
LOCK_REASON_MANUAL = "دستی"
BTN_UNLOCK_CUSTOMER = "✅ آزاد کردن · {who}"
LOCK_NO_PANELS = "⚠️ پنلی برای این کاربر پیدا نشد یا رمزش در دسترس نبود."
LOCK_NOT_LOCKED = "ℹ️ پنل‌های این کاربر مسدود نیستند."
UNLOCK_FAILED = "⚠️ این پنل‌ها آزاد نشدند:\n{lines}"
UNLOCK_FAILED_LINE = "▪️ <b>{username}</b>: {reason}\n"
UNLOCK_NO_ORIGINAL = (
    "رمز قبلی این پنل ثبت نشده و رمز فعلی‌اش همان رمز مسدودی است؛ "
    "از پنل Nexra یک رمز جدید برایش بگذارید."
)
UNLOCK_FLAG_NOT_CLEARED = "رمز برگشت، ولی پنل Nexra هنوز آن را مسدود نشان می‌دهد؛ دوباره «آزاد کردن» را بزنید."
PANEL_LOCKED_MARK = " 🔒"
UNLOCK_PASSWORD_UNKNOWN = "رمز فعلی این پنل از پنل Nexra خوانده نشد؛ چند دقیقه دیگر دوباره امتحان کنید."
LOCKED_TOAST = "⛔️ مسدود شد."
UNLOCKED_TOAST = "✅ آزاد شد."

# Told to the superadmin, so a lock is never something only the customer knows.
SUSPENDED_ADMIN_NOTICE = (
    "⛔️ <b>پنل مسدود شد</b>\n"
    "▪️ پنل: {panels}\n"
    "👤 آیدی عددی: {telegram_id}\n"
    "💰 جمع بدهی: {total:,} تومان"
)
UNSUSPENDED_ADMIN_NOTICE = (
    "✅ <b>پنل آزاد شد</b>\n"
    "▪️ پنل: {panels}\n"
    "👤 آیدی عددی: {telegram_id}\n"
    "رمز قبلی بازگردانده شد."
)
MY_BILL_INVOICE = (
    "🧾 فاکتور #{id}\n\n"
    "💰 مبلغ قابل پرداخت: {amount:,} تومان\n"
    "{paid}"
    "📝 بابت: {description}\n"
    "{timing}\n\n"
    "برای پرداخت، دکمه‌ی زیر را بزنید."
)
MY_BILL_PART_PAID = "💵 پرداخت‌شده تا کنون: {paid:,} تومان\n"
MY_BILL_WEEKLY = (
    "🗓 پرداخت هفتگی\n\n"
    "▪️ پنل: {username}\n"
    "💰 مبلغ قابل پرداخت: {amount:,} تومان\n"
    "{timing}\n\n"
    "برای پرداخت، دکمه‌ی زیر را بزنید."
)

# Sent when the superadmin presses a warning button, but worded as a notice from
# the billing system itself, the same voice as the automatic reminders.
NONPAYMENT_WARNING = (
    "🔔 <b>اطلاعیه‌ی سیستم — عدم پرداخت</b>\n"
    "\n"
    "{subject}\n"
    "💰 مبلغ بدهی: <b>{amount:,}</b> تومان\n"
    "{days_line}\n\n"
    "⛔️ در صورت عدم پرداخت، {service} شما به‌صورت خودکار معلق خواهد شد.\n"
    "برای جلوگیری از تعلیق، از دکمه‌ی زیر اقدام به پرداخت نمایید."
)
WARN_SUBJECT_INVOICE = "🧾 فاکتور #{id} — {description}"
WARN_SUBJECT_WEEKLY = "🗓 پرداخت هفتگی پنل «{username}»"
WARN_DAYS_OVERDUE = "⏰ {days} روز از موعد پرداخت بدهی شما گذشته است."
WARN_DAYS_SINCE_ISSUED = "⏰ {days} روز از ثبت بدهی شما گذشته است."
WARN_UNPAID = "⏰ بدهی شما هنوز تسویه نشده است."
WARN_SERVICE_PANEL = "پنل"
WARN_SERVICE_GENERIC = "سرویس"
WARNING_SENT_TOAST = "⚠️ هشدار ارسال شد."
WARNING_NOT_DELIVERED = "⚠️ ارسال هشدار ناموفق بود (احتمالاً کاربر ربات را مسدود کرده است)."
WARNING_BILL_GONE = "ℹ️ این بدهی دیگر باز نیست (احتمالاً تسویه شده است)."

# --- who may see the wallet, and so the card number ---
WALLET_NOT_AVAILABLE = "ℹ️ کیف پول پس از فعال‌شدن حساب شما در دسترس خواهد بود."
ACCOUNT_ACTIVATED = "💼 کیف پول و بخش فاکتورها برای حساب شما فعال شد."

# --- automatic approval ---
BTN_TOGGLE_AUTO_APPROVE = "🤖 تأیید خودکار رسیدها"
AUTO_APPROVE_ON = (
    "🤖 تأیید خودکار روشن شد.\n\n"
    "از این لحظه هر رسیدی که برسد، یک دقیقه بعد بدون بررسی تأیید می‌شود. "
    "رسید همچنان برای شما ارسال می‌شود و اگر در همان یک دقیقه «رد» را بزنید، تأیید نمی‌شود.\n\n"
    "رسیدهایی که از قبل در انتظار بوده‌اند دست نمی‌خورند."
)
AUTO_APPROVE_OFF = "✋ تأیید خودکار خاموش شد. رسیدها دوباره منتظر بررسی شما می‌مانند."
AUTO_APPROVE_CAPTION_NOTE = "\n\n🤖 تأیید خودکار روشن است — این رسید یک دقیقه پس از دریافت تأیید می‌شود."
AUTO_APPROVED_NOTICE = (
    "🤖 تأیید خودکار\n\n"
    "🧾 رسید #{id} — {kind}\n"
    "👤 آیدی عددی: <code>{telegram_id}</code>\n"
    "💰 مبلغ: {amount:,} تومان"
)
AUTO_APPROVE_FAILED_NOTICE = (
    "⚠️ تأیید خودکار رسید #{id} انجام نشد و برای بررسی دستی باقی ماند.\n"
    "علت: {reason}"
)

# --- removing a bill by hand ---
BTN_DELETE_BILL_INVOICE = "🗑 حذف · #{id}"
BTN_DELETE_BILL_WEEKLY = "🗑 حذف · {username}"
BTN_CONFIRM_DELETE_BILL = "🗑 بله، حذف شود"
CONFIRM_DELETE_BILL_INVOICE = (
    "🗑 حذف فاکتور #{id} به مبلغ {amount:,} تومان\n\n"
    "این فاکتور از بدهی‌های مشتری حذف می‌شود و قابل بازگشت نیست. مطمئن هستید؟"
)
CONFIRM_DELETE_BILL_WEEKLY = (
    "🗑 حذف بدهی هفتگی پنل «{username}» به مبلغ {amount:,} تومان\n\n"
    "این بدهی صفر می‌شود و قابل بازگشت نیست. مطمئن هستید؟"
)
BILL_DELETED_INVOICE = "✅ فاکتور #{id} حذف شد."
BILL_DELETED_WEEKLY = "✅ بدهی هفتگی پنل «{username}» صفر شد."
BILL_DELETE_FAILED = "⚠️ حذف ممکن نبود (شاید همین حالا تسویه شده باشد)."
# Told to the customer, so the last word they have isn't a reminder saying they owe.
BILL_WRITTEN_OFF_INVOICE_CUSTOMER = "✅ فاکتور #{id} از سوی مدیریت لغو شد و پرداختی بابت آن لازم نیست."
BILL_WRITTEN_OFF_WEEKLY_CUSTOMER = (
    "✅ بدهی هفتگی پنل «{username}» از سوی مدیریت صفر شد و بدهی‌ای بابت آن ندارید."
)

# --- recording a payment by hand ---
# For money that reached the superadmin outside the bot (cash, a transfer
# without a receipt, or paid by the superadmin themselves). Unlike a write-off
# it counts as money in, and the customer is told their bill is settled.
BTN_MARK_PAID = "✅ ثبت پرداخت"
CHOOSE_BILL_TO_MARK_PAID = "✅ پرداخت کدام بدهی ثبت شود؟"
BTN_MARK_PAID_INVOICE = "✅ پرداخت · #{id}"
BTN_MARK_PAID_WEEKLY = "✅ پرداخت · {username}"
BTN_CONFIRM_MARK_PAID = "✅ بله، پرداخت شده"
CONFIRM_MARK_PAID_INVOICE = (
    "✅ ثبت پرداخت فاکتور #{id} به مبلغ {amount:,} تومان\n\n"
    "فاکتور پرداخت‌شده ثبت می‌شود و به مشتری اطلاع داده می‌شود. مطمئن هستید؟"
)
CONFIRM_MARK_PAID_WEEKLY = (
    "✅ ثبت پرداخت بدهی هفتگی پنل «{username}» به مبلغ {amount:,} تومان\n\n"
    "بدهی تسویه‌شده ثبت می‌شود و به مشتری اطلاع داده می‌شود. مطمئن هستید؟"
)
BILL_MARKED_PAID_INVOICE = "✅ پرداخت فاکتور #{id} ثبت شد."
BILL_MARKED_PAID_WEEKLY = "✅ پرداخت بدهی هفتگی پنل «{username}» ({amount:,} تومان) ثبت شد."
BILL_MARKED_PAID_WEEKLY_CUSTOMER = (
    "✅ بدهی هفتگی پنل «{username}» به مبلغ {amount:,} تومان تسویه شد. سپاس از پرداخت شما."
)
MARK_PAID_CANCELLED = "↩️ ثبت پرداخت لغو شد."
BTN_MARK_PART_PAID = "💵 ثبت پرداخت بخشی"
CHOOSE_BILL_TO_MARK_PART_PAID = "💵 پرداخت بخشی برای کدام بدهی ثبت شود؟"
ASK_RECORD_PART_INVOICE = (
    "💵 فاکتور #{id} — باقی‌مانده: {remaining:,} تومان\n\n"
    "چه مبلغی (تومان) پرداخت شده است؟"
)
ASK_RECORD_PART_WEEKLY = (
    "💵 بدهی هفتگی پنل «{username}» — باقی‌مانده: {remaining:,} تومان\n\n"
    "چه مبلغی (تومان) پرداخت شده است؟"
)
PART_RECORDED_INVOICE = (
    "✅ پرداخت {paid:,} تومان برای فاکتور #{id} ثبت شد.\n"
    "💰 باقی‌مانده: {remaining:,} تومان"
)
PART_RECORDED_WEEKLY = (
    "✅ پرداخت {paid:,} تومان برای بدهی هفتگی پنل «{username}» ثبت شد.\n"
    "💰 باقی‌مانده: {remaining:,} تومان"
)
BILL_NOTICE_NOT_DELIVERED = "⚠️ پیام به مشتری تحویل نشد (احتمالاً ربات را مسدود کرده است)."

# --- the week's sales ---
BTN_SALES_REPORT = "📈 فروش ۷ روز اخیر"
SALES_HEADER = "📈 <b>فروش ۷ روز گذشته</b>\n\n"
SALES_DAY_LINE = (
    "▫️ <b>{day}</b>\n"
    "     💰 {amount:,} تومان · 📊 {gb:g} گیگ · {count} فروش\n"
)
SALES_DAY_EMPTY = "▫️ {day}\n     — بدون فروش\n"
SALES_FOOTER = (
    "\n"
    "💰 جمع هفته: <b>{total:,}</b> تومان\n"
    "📊 مجموع حجم: {gb:g} گیگابایت · {count} فروش\n"
    "🧮 میانگین روزانه: {average:,} تومان\n"
    "🧾 {methods}"
)
SALES_METHOD_LABELS = {
    "card": "کارت",
    "wallet": "کیف پول",
    "weekly": "هفتگی",
    "invoice": "فاکتور",
    "grant": "افزودن دستی",
    "deduct": "کسر دستی",
    "settlement": "تسویه‌ی هفتگی",
    "wallet_charge": "شارژ کیف پول",
    "gift": "هدیه جشنواره",
}
SALES_EMPTY = "📈 در ۷ روز گذشته فروشی ثبت نشده است."
SALES_NONE_THIS_WEEK = "▫️ در این ۷ روز فروشی ثبت نشده است.\n"
# Payments made against weekly credit: money in, but not new sales.
SALES_SETTLED_HEADER = "\n💵 <b>تسویه‌های هفتگی دریافت‌شده</b>\n"
SALES_SETTLED_LINE = "▫️ {day} · <b>{username}</b> · {amount:,} تومان\n"
SALES_SETTLED_MORE = "     … و {count} پرداخت دیگر\n"
SALES_SETTLED_TOTAL = "\n💰 جمع تسویه‌ها: <b>{total:,}</b> تومان · {count} پرداخت\n"

# --- the nightly summary ---
BTN_DIGEST = "📋 خلاصه‌ی امروز"
DIGEST_HEADER = "📋 <b>خلاصه‌ی امروز</b> · {day}\n\n"
DIGEST_SALES = "💰 فروش امروز: <b>{amount:,}</b> تومان · {gb:g} گیگ · {count} فروش\n"
DIGEST_NO_SALES = "💰 فروش امروز: بدون فروش\n"
DIGEST_SALES_METHODS = "🧾 روش پرداخت: {methods}\n"
# Who bought today and what — the totals above say how much, this says from whom.
DIGEST_BUYERS_HEADER = "\n🛒 <b>خریداران امروز</b> ({count} نفر)\n"
DIGEST_BUYER_LINE = "👤 <b>{who}</b> — <b>{amount:,}</b> تومان · {gb:g} گیگ · {count} خرید\n"
DIGEST_PURCHASE_LINE = "     ▫️ {time} · {username} · {gb:g} گیگ · {method} · {amount:,} تومان\n"
DIGEST_GRANTED = "🎁 افزودن دستی امروز: {gb:g} گیگ · {count} مورد\n{lines}"
DIGEST_GRANT_LINE = "     ▫️ {time} · {username} · {gb:g} گیگ · {who}\n"
DIGEST_SETTLED = "💵 تسویه‌ی هفتگی امروز: <b>{amount:,}</b> تومان · {count} پرداخت\n{payers}"
DIGEST_SETTLED_LINE = "     ▫️ {username} — {amount:,} تومان\n"
DIGEST_SETTLED_MORE = "     … و {count} پرداخت دیگر\n"
DIGEST_WALLET_CHARGED = "💼 شارژ کیف پول امروز: <b>{amount:,}</b> تومان · {count} پرداخت\n{payers}"
DIGEST_WALLET_CHARGE_LINE = "     ▫️ {who} — {amount:,} تومان\n"
DIGEST_PENDING = "🧾 رسیدهای در انتظار: {count} مورد ({amount:,} تومان)\n"
DIGEST_NO_PENDING = "🧾 رسید در انتظاری نیست ✅\n"
DIGEST_OVERDUE = "⏰ بدهی سررسیدگذشته: {count} مورد ({amount:,} تومان)\n"
# Who owes what, so chasing doesn't need a separate trip to the bills list.
DIGEST_DEBTORS = "\n💳 <b>بدهکاران</b>\n{rows}"
DIGEST_DEBTOR_LINE = "     ▫️ {who} — <b>{amount:,}</b> تومان{late}\n"
DIGEST_DEBTOR_LATE = " · {days} روز گذشته"
DIGEST_DEBTOR_DUE = " · در مهلت"
DIGEST_DEBTORS_MORE = "     … و {count} نفر دیگر\n"
DIGEST_DEBTORS_TOTAL = "💰 جمع کل: <b>{total:,}</b> تومان · {count} نفر\n"
DIGEST_NO_OVERDUE = "⏰ بدهی سررسیدگذشته‌ای نیست ✅\n"
DIGEST_LOW_PANELS = "\n📉 <b>پنل‌های رو به اتمام</b> (زیر {threshold:g} گیگ):\n{panels}"
DIGEST_LOW_PANEL_LINE = "     ▫️ {username} — {remaining_gb:.1f} گیگ\n"
DIGEST_MORE_PANELS = "     … و {count} پنل دیگر\n"
DIGEST_NO_LOW_PANELS = "\n📉 پنلی در آستانه‌ی اتمام نیست ✅"
DIGEST_PANELS_UNAVAILABLE = "\n📉 وضعیت پنل‌ها در دسترس نبود."

# --- one panel's traffic history ---
BTN_PANEL_HISTORY = "📜 تاریخچه‌ی شارژ"
BTN_HISTORY = "📜 تاریخچه"
ASK_HISTORY_USERNAME = "📜 نام کاربری پنل را وارد نمایید:"
HISTORY_HEADER = "📜 <b>تاریخچه‌ی شارژ پنل «{username}»</b>\n\n"
HISTORY_LINE = "▫️ <b>{day}</b>\n     ‎{gb:+g} گیگ · {method} · {amount:,} تومان\n"
HISTORY_LINE_FREE = "▫️ <b>{day}</b>\n     ‎{gb:+g} گیگ · {method}\n"
HISTORY_FOOTER = "\n📊 مجموع: {gb:g} گیگابایت در {count} نوبت"
HISTORY_EMPTY = "📜 برای پنل «{username}» تا کنون شارژی ثبت نشده است."

# --- acting on a customer, not on each separate debt ---
BTN_WARN_CUSTOMER = "⚠️ یادآوری پرداخت"
BTN_DELETE_CUSTOMER_BILL = "🗑 حذف بدهی"
BTN_PAY_BILL_INVOICE = "💳 پرداخت فاکتور #{id}"
BTN_PAY_BILL_WEEKLY = "💳 پرداخت پنل {username}"
WARN_ITEM_INVOICE = "▫️ فاکتور #{id} — {amount:,} تومان\n     {timing}\n"
WARN_ITEM_WEEKLY = "▫️ پرداخت هفتگی · {username} — {amount:,} تومان\n     {timing}\n"
NONPAYMENT_WARNING_MULTI = (
    "🔔 <b>اطلاعیه‌ی سیستم — عدم پرداخت</b>\n"
    "\n"
    "{items}"
    "\n"
    "💰 جمع بدهی: <b>{total:,}</b> تومان\n\n"
    "⛔️ در صورت عدم پرداخت، {service} شما به‌صورت خودکار معلق خواهد شد.\n"
    "برای جلوگیری از تعلیق، از دکمه‌های زیر اقدام به پرداخت نمایید."
)

# --- Black Friday festival (customers) ---
BTN_FESTIVAL = "🔥 جشنواره بلک فرایدی"
BTN_FESTIVAL_CODE = "🎁 وارد کردن کد هدیه"
BTN_FESTIVAL_OFFER = "⚡️ شارژ پنل با ۱۵۰۰ گیگ شارژ هدیه"
BTN_FESTIVAL_CONTINUE = "ادامه"
FESTIVAL_MENU = (
    "🔥 <b>جشنواره بلک فرایدی</b>\n"
    "\n"
    "⏳ زمان باقی‌مانده:\n"
    "<b>{days}</b> روز و <b>{hours}</b> ساعت و <b>{minutes}</b> دقیقه و <b>{seconds}</b> ثانیه\n"
    "تا پایان جشنواره بلک فرایدی\n\n"
    "یکی از گزینه‌های زیر را انتخاب نمایید:"
)
FESTIVAL_OVER = "⌛️ جشنواره بلک فرایدی به پایان رسیده است."
FESTIVAL_PANELS_ONLY = "⚠️ جشنواره بلک فرایدی مخصوص همکارانی است که پنل فعال دارند."
FESTIVAL_ASK_CODE = "🎁 کد هدیه را وارد نمایید:"
FESTIVAL_CODE_INVALID = "❌ کد وارد شده معتبر نیست."
FESTIVAL_CODE_TAKEN = (
    "😕 <b>متأسفانه به شما تعلق نگرفت</b>\n\n"
    "شما <b>{place}</b> نفری بودید که این کد را وارد کردید.\n"
    "هدیه‌ی این کد به برنده‌اش رسیده است.\n\n"
    "🔥 کدهای بعدی را از دست ندهید!"
)
# Ordinals for the late: "the 2nd", "the 3rd"… Past the tenth, a number.
FESTIVAL_PLACES = (
    "اولین", "دومین", "سومین", "چهارمین", "پنجمین",
    "ششمین", "هفتمین", "هشتمین", "نهمین", "دهمین",
)
FESTIVAL_PLACE_N = "{n}اُمین"
FESTIVAL_CODE_ALREADY = "⚠️ شما قبلاً از کد هدیه استفاده کرده‌اید؛ هر نفر فقط یک بار می‌تواند کد هدیه دریافت کند."
FESTIVAL_CODE_WON = (
    "🎉 <b>تبریک!</b>\n"
    "شما برنده‌ی این کد هدیه شدید.\n\n"
    "🎁 هدیه‌ی شما: <b>{gb:g} گیگابایت</b>"
)
FESTIVAL_CODE_PICK_PANEL = "🎁 هدیه به کدام پنل شارژ شود؟"
FESTIVAL_CODE_CREDITED = (
    "🎉 <b>تبریک! شما برنده‌ی کد هدیه شدید</b>\n\n"
    "🎁 هدیه: <b>{gb:g} گیگابایت</b>\n"
    "▪️ پنل: {username}\n"
    "📊 موجودی جدید: <b>{new_gb:.2f}</b> گیگابایت\n"
    "\n"
    "🔥 جشنواره بلک فرایدی نکسرا"
)
FESTIVAL_CODE_FAILED = "⚠️ شارژ هدیه انجام نشد ({error}). کد برای شما محفوظ است؛ کمی بعد دوباره «وارد کردن کد هدیه» را بزنید."
FESTIVAL_OFFER = (
    "🔥 <b>پیشنهاد ویژه‌ی جشنواره بلک فرایدی</b>\n"
    "\n"
    "خرید <b>{gb:,}</b> گیگابایت حجم برای پنل به همراه <b>{bonus:,} GB</b> حجم هدیه "
    "مخصوص جشنواره بلک فرای دی\n\n"
    "💰 مبلغ: <b>{price:,}</b> تومان"
)
FESTIVAL_LIMIT = "⚠️ سقف استفاده‌ی شما از جشنواره پر شده است."
FESTIVAL_PENDING = "⏳ رسید خرید قبلی شما از جشنواره در حال بررسی است؛ پس از تأیید آن می‌توانید دوباره خرید کنید."
FESTIVAL_DEBTS_FIRST = (
    "⚠️ برای استفاده از جشنواره باید فاکتورهای شما صفر شود.\n\n"
    "💰 بدهی فعلی: <b>{total:,}</b> تومان\n"
    "پس از پرداخت و تأیید، دوباره دکمه‌ی جشنواره را بزنید."
)
FESTIVAL_CODE_DEBTS_FIRST = (
    "⚠️ برای استفاده از کد هدیه باید فاکتورهای شما صفر شود.\n\n"
    "💰 بدهی فعلی: <b>{total:,}</b> تومان\n"
    "پس از پرداخت و تأیید، دوباره «وارد کردن کد هدیه» را بزنید."
)
FESTIVAL_PICK_PANEL = "⚡️ حجم جشنواره به کدام پنل شارژ شود؟"
FESTIVAL_CARD_INSTRUCTIONS = (
    "🔥 <b>خرید جشنواره بلک فرایدی</b>\n"
    "\n"
    "▪️ پنل: {username}\n"
    "📊 حجم: {gb:,} گیگ + {bonus:,} گیگ هدیه\n"
    "💰 مبلغ: <b>{price:,}</b> تومان\n\n"
    "لطفاً مبلغ را به شماره کارت زیر واریز نمایید:\n\n"
    "💳 <code>{card_number}</code>\n\n"
    "پس از واریز، تصویر رسید را ارسال نمایید."
)
FESTIVAL_SUBMITTED = "⏳ رسید خرید جشنواره ثبت شد. پس از تأیید، حجم و هدیه با هم به پنل شما شارژ می‌شود."
FESTIVAL_APPROVED = (
    "🔥 خرید جشنواره بلک فرایدی شما تأیید شد.\n"
    "{gb:g} گیگابایت + {bonus:g} گیگابایت هدیه به پنل «{username}» اضافه شد.\n"
    "موجودی جدید: {new_balance_gb:.2f} گیگابایت"
)

# --- Black Friday festival (superadmin) ---
BTN_FESTIVAL_ADMIN = "🔥 جشنواره"
FESTIVAL_ADMIN = (
    "🔥 <b>جشنواره بلک فرایدی</b>\n"
    "\n"
    "وضعیت: {status}\n"
    "⏳ پایان: {ends} (تهران)\n"
    "🕒 شروع شمارش خریدها: {started}\n\n"
    "🛒 خریدهای تأییدشده: <b>{purchases}</b> ({people} نفر) · در انتظار: {pending}\n"
    "🎁 حجم هدیه‌ی خریدها: {bonus_gb:g} گیگ\n"
    "🎟 کدهای هدیه: {codes_used} از {codes} استفاده شده · {codes_gb:g} گیگ شارژ شده\n\n"
    "روشن/خاموش کردن و زمان پایان از تنظیمات پنل نکسرا (Black Friday Festival) انجام می‌شود."
)
FESTIVAL_STATUS_LIVE = "🟢 فعال"
FESTIVAL_STATUS_OFF = "⚪️ غیرفعال"
BTN_GIFT_CODE_RANDOM = "➕ ساخت کد تصادفی"
BTN_GIFT_CODE_CUSTOM = "✏️ کد دلخواه"
BTN_GIFT_CODE_LIST = "📋 لیست کدها"
ASK_GIFT_CODE = "✏️ کد دلخواه را بفرستید (۳ تا ۳۲ حرف انگلیسی، عدد، - یا _):"
GIFT_CODE_INVALID = "⚠️ کد فقط می‌تواند حرف انگلیسی، عدد، - و _ باشد (۳ تا ۳۲ کاراکتر)."
GIFT_CODE_EXISTS = "⚠️ این کد قبلاً ساخته شده است."
GIFT_CODE_CREATED = "✅ کد هدیه ساخته شد ({gb:g} گیگ برای برنده):\n\n<code>{code}</code>{cond}"
GIFT_CODE_COND_SUFFIX = "\n\n📦 شرط (به کاربر گفته نمی‌شود): حداقل {min_gb:g} گیگ حجم در پنل"
ASK_GIFT_CODE_CONDITION = (
    "📦 برای این کد شرط حداقل حجم در پنل بگذارم؟\n\n"
    "این شرط از قبل به کاربر گفته نمی‌شود؛ فقط وقتی کد را بزند و شرط را نداشته باشد "
    "به او گفته می‌شود (پیش از اینکه بفهمد کد برنده داشته یا نه)."
)
BTN_GIFT_CODE_COND_NONE = "بدون شرط"
BTN_GIFT_CODE_COND_200 = "📦 حداقل ۲۰۰ گیگ"
BTN_GIFT_CODE_COND_OTHER = "✏️ مقدار دیگر"
ASK_GIFT_CODE_MIN_GB = "📦 حداقل حجم باقی‌مانده در پنل (گیگابایت) را بفرستید:"
INVALID_GIFT_CODE_MIN_GB = "⚠️ یک عدد بزرگ‌تر از صفر بفرستید (مثلاً 200)."
GIFT_CODE_LINE_COND = " · 📦≥{min_gb:g}"
FESTIVAL_CODE_UNMET = (
    "⛔️ <b>شما نمی‌توانید از این کد استفاده کنید</b>\n\n"
    "به این دلیل:\n"
    "{conditions}\n"
    "پس از برطرف کردن، دوباره کد را وارد کنید."
)
FESTIVAL_COND_DEBT = "💳 صفر بودن فاکتورها (بدهی فعلی: {total:,} تومان)\n"
FESTIVAL_COND_MIN_GB = "📦 داشتن حداقل {min_gb:g} گیگابایت حجم در پنل\n"
GIFT_CODES_EMPTY = "📋 هنوز کد هدیه‌ای ساخته نشده است."
GIFT_CODES_HEADER = "📋 <b>کدهای هدیه</b>\n\n"
GIFT_CODE_LINE_FREE = "▫️ <code>{code}</code> — 🟢 استفاده نشده{tried}\n"
GIFT_CODE_LINE_WON = "▫️ <code>{code}</code> — 🎁 {who} → {panel}{tried}\n"
GIFT_CODE_LINE_TRIED = " · 👥 {count} نفر"
GIFT_CODES_REPORT_HINT = "\n📊 برای دیدن اینکه چه کسانی هر کد را زدند، روی کد بزنید:"
GIFT_CODE_REPORT_HEADER = "📊 <b>گزارش کد</b> <code>{code}</code>\n👥 {count} نفر این کد را وارد کردند\n\n"
GIFT_CODE_REPORT_EMPTY = "📊 کد <code>{code}</code> را هنوز کسی وارد نکرده است."
GIFT_CODE_REPORT_LINE = "{n}. {icon} <b>{name}</b> {ident} — {time}\n      {reason}\n"
GIFT_CODE_REPORT_MORE = "… و {count} نفر دیگر\n"
# Each reason an entry got (or didn't get) the gift; several are joined.
GIFT_CODE_REASONS = {
    "won": ("🏆", "برنده شد → پنل {panel}"),
    "late": ("⏱", "دیر رسید؛ کد قبلاً برنده داشت"),
    "debt": ("💳", "بدهی داشت ({debt:,} تومان)"),
    "low": ("📦", "حجم پنلش کمتر از {min_gb:g} گیگ بود ({best_gb})"),
    "already": ("🔁", "قبلاً کد هدیه‌ی دیگری برده بود"),
}
GIFT_CODE_REASON_JOIN = "؛ "
GIFT_CODE_BEST_GB = "بیشترین: {gb:.0f} گیگ"
GIFT_CODE_REPORT_TRIES = " · {tries} بار زد"
GIFT_CODE_PANEL_PENDING = "پنل انتخاب نشده"
BTN_GIFT_CODE_DELETE = "🗑 حذف کد"
BTN_GIFT_CODE_CONFIRM_DELETE = "🗑 بله، حذف شود"
GIFT_CODES_DELETE_PICK = "🗑 کدام کد حذف شود؟\n🟢 استفاده نشده · 🎁 برنده داشته"
GIFT_CODE_CONFIRM_DELETE = (
    "🗑 کد <code>{code}</code> حذف شود؟\n"
    "بعد از حذف، وارد کردن این کد در ربات «نامعتبر» می‌شود."
)
GIFT_CODE_CONFIRM_DELETE_WON = (
    "🗑 کد <code>{code}</code> حذف شود؟\n"
    "این کد برنده داشته؛ هدیه‌ی برنده سر جایش می‌ماند و فقط کد از لیست حذف و غیرقابل استفاده می‌شود."
)
GIFT_CODE_DELETED = "🗑 کد <code>{code}</code> حذف شد."
GIFT_CODE_NOT_DELETED = "این کد قبلاً حذف شده یا وجود ندارد."
GIFT_CODE_DELETE_KEPT = "↩️ کد حذف نشد."
# Only the winner's name, so it can be posted to the channel as it is.
FESTIVAL_CODE_WON_NOTIFY = (
    "🏆 <b>برنده‌ی کد هدیه‌ی جشنواره بلک فرایدی</b>\n\n"
    "🎉 {name}\n\n"
    "⏰ زمان وارد کردن کد: ساعت {time} به وقت ایران\n"
    "📅 {date}\n"
    "🎁 هدیه: {gb:g} گیگابایت به حجم پنل اضافه شد\n\n"
    "@NexraGroup"
)

# --- announcements with a button (any time, not only the festival) ---
BTN_ANNOUNCE = "📢 پیام دکمه‌دار"
BTN_ANNOUNCE_FESTIVAL = "ورود به جشنواره"
ASK_ANNOUNCE_CONTENT = (
    "📢 پیام را بفرستید: متن، یا عکس / ویدیو / گیف با کپشن.\n"
    "ایموجی پریمیوم، متن پررنگ و لینک همان‌طور که نوشته‌اید ارسال می‌شوند.\n\n"
    "🔒 چیزی برای کسی ارسال نمی‌شود: اول فقط پیش‌نمایش برای خود شما می‌آید و "
    "ارسال در ربات یا کانال هر کدام جدا تأیید می‌خواهد."
)
ASK_ANNOUNCE_BUTTON = (
    "🔘 دکمه‌ی زیر پیام چه باشد؟\n\n"
    "زدن دکمه ربات را برای کاربر دوباره استارت می‌کند (منو تازه می‌شود و اگر جشنواره فعال باشد، "
    "صفحه‌ی جشنواره هم باز می‌شود).\n\n"
    "🧮 «بیا با هم حساب کنیم» پیشنهاد محاسبه‌گر سود همکاری را در ربات باز می‌کند."
)
BTN_ANNOUNCE_PRESET = "🔥 «ورود به جشنواره»"
BTN_ANNOUNCE_CALC = "🧮 «بیا با هم حساب کنیم»"
BTN_ANNOUNCE_CUSTOM = "✏️ متن دلخواه"
BTN_ANNOUNCE_NONE = "بدون دکمه"
ASK_ANNOUNCE_LABEL = (
    "✏️ متن دکمه را بفرستید.\n"
    "اگر اول متن یک ایموجی پریمیوم بگذارید، همان ایموجی آیکون دکمه می‌شود."
)
ANNOUNCE_LABEL_INVALID = "⚠️ متن دکمه خالی یا خیلی بلند است (حداکثر ۶۴ کاراکتر)."
ANNOUNCE_PREVIEW = (
    "👆 این پیش‌نمایش (ارسال تستی به پی‌وی شما) دقیقاً همان چیزی است که ارسال می‌شود.\n"
    "کجا ارسال شود؟"
)
BTN_ANNOUNCE_TO_BOT = "🤖 ارسال در ربات"
BTN_ANNOUNCE_TO_CHANNEL = "📢 ارسال در کانال"
BTN_ANNOUNCE_TEST = "🧪 ارسال تستی دوباره"
BTN_ANNOUNCE_DISCARD = "🗑 حذف پیش‌نویس"
BTN_ANNOUNCE_CONFIRM = "✅ بله، ارسال کن"
BTN_ANNOUNCE_CHANGE_CHANNEL = "✏️ کانال دیگر"
BTN_ANNOUNCE_BACK = "↩️ برگشت"
ANNOUNCE_CONFIRM_BOT = "🤖 پیام برای {count:,} کاربر ربات ارسال شود؟"
ANNOUNCE_CONFIRM_CHANNEL = "📢 پیام در کانال {channel} ارسال شود؟"
ASK_ANNOUNCE_CHANNEL = "📢 آیدی کانال را بفرستید (مثلاً @mychannel). ربات باید ادمین کانال باشد."
ANNOUNCE_SENDING = "⏳ در حال ارسال…"
ANNOUNCE_BOT_DONE = "🤖 پیام در ربات ارسال شد.\n✅ موفق: {sent:,}\n❌ ناموفق: {failed:,}"
ANNOUNCE_CHANNEL_DONE = "📢 پیام در کانال {channel} ارسال شد."
ANNOUNCE_CHANNEL_FAILED = "⚠️ ارسال در کانال {channel} انجام نشد: {error}\nمطمئن شوید ربات ادمین کانال است و اجازه‌ی ارسال پیام دارد."
ANNOUNCE_EXPIRED = "این پیش‌نویس دیگر در دسترس نیست؛ دوباره «پیام دکمه‌دار» را بزنید."
ANNOUNCE_GOT = "✅ دریافت شد."
ANNOUNCE_ALREADY_SENT = "این پیش‌نویس قبلاً همین‌جا ارسال شده است."
ANNOUNCE_DISCARDED = "🗑 پیش‌نویس حذف شد."
ANNOUNCE_UNSUPPORTED = "⚠️ این نوع پیام پشتیبانی نمی‌شود؛ متن، عکس، ویدیو، گیف یا فایل بفرستید."
