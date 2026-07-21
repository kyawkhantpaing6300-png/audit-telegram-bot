import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, CallbackQueryHandler, MessageHandler, filters

TOKEN="8886037852:AAGD1bQWOg7lmAoC7PDMVpTw6Do1BB1_OFc"

# Google Sheet မှ အချက်အလက် အပြည့်အစုံ
knowledge_base = {
    # 1. Fundamentals
    "audit objective": "Audit Objective (စာရင်းစစ်ခြင်း၏ ရည်ရွယ်ချက်):\nကျွန်ုပ်တို့၏ အဓိကရည်ရွယ်ချက်မှာ Financial Statement များသည် မှန်ကန်မှုရှိမရှိ (Accuracy)၊ ကုမ္ပဏီ၏ Policy များနှင့် ကိုက်ညီမှုရှိမရှိ (Compliance) နှင့် လုပ်ငန်းလည်ပတ်မှု အားနည်းချက်များကို ရှာဖွေဖော်ထုတ်ရန် ဖြစ်သည်။",
    "professional skepticism": "Professional Skepticism (သံသယရှိစိတ်ဖြင့် စစ်ဆေးခြင်း):\nAudit လုပ်တဲ့အခါ အရာအားလုံးကို မျက်စိစုံမှိတ် မယုံပါနဲ့။ အထောက်အထား (Evidence) ကို အဓိကထားပါ။ 'ဘာကြောင့် ဒီလိုဖြစ်ရတာလဲ?' ဆိုတဲ့ မေးခွန်းကို အမြဲမေးမြန်းပါ။",
    "evidence types": "Evidence Types (အထောက်အထား အမျိုးအစားများ):\n- Inspection: စာရွက်စာတမ်းများနှင့် ပစ္စည်းများကို ကိုယ်တိုင်စစ်ဆေးခြင်း။\n- Observation: လုပ်ငန်းစဉ်တစ်ခုကို အလုပ်လုပ်နေစဉ်တွင် ကိုယ်တိုင်ကြည့်ရှုစောင့်ကြည့်ခြင်း။\n- Inquiry: သက်ဆိုင်ရာ ဝန်ထမ်းများကို မေးမြန်းခြင်း (မှတ်ချက်- Inquiry တစ်ခုတည်းနဲ့တင် အထောက်အထား မလုံလောက်ပါ)",

    # 2. Procedures
    "stock count": "Stock Count (ပစ္စည်းလက်ကျန်စစ်ဆေးခြင်း):\nStep 1: စစ်ဆေးမည့် နေရာ (Location) ကို ကြိုတင်ပြင်ဆင်ပါ။\nStep 2: Tag သို့မဟုတ် Listing အရေအတွက်နှင့် လက်တွေ့ရှိသော ပစ္စည်းအရေအတွက်ကို တိုက်ဆိုင်စစ်ဆေးပါ။\nStep 3: ပျက်စီးနေသော (Damaged) သို့မဟုတ် သက်တမ်းကုန်ဆုံးနေသော (Expired) ပစ္စည်းများကို သီးသန့်မှတ်သားပါ။\nStep 4: Variance (ကွာဟချက်) ရှိပါက ချက်ချင်းမေးမြန်းပြီး စာရင်းသွင်းပါ။",
    "cash count": "Cash Count (ငွေသားစစ်ဆေးခြင်း):\nအမြဲတမ်း Surprise Cash Count (ကြိုတင်မပြောဘဲ စစ်ဆေးခြင်း) လုပ်ပါ။ Counting Sheet တွင် လက်မှတ်ထိုးခိုင်းရန် မမေ့ပါနှင့်။",

    # 3. Ethics
    "ethics": "Ethics & Integrity:\nAudit မှာ အရေးကြီးဆုံးက Auditor ရဲ့ ရိုးသားမှုနဲ့ ပွင့်လင်းမြင်သာမှုပါ။\n- Integrity (ရိုးသားမှု): အချက်အလက်တွေကို ချန်လှပ်ထားတာမျိုး၊ ပြင်ဆင်ရေးသားတာမျိုး လုံးဝမလုပ်ရပါ။\n- Objectivity (ဘက်လိုက်မှုကင်းခြင်း): အချက်အလက်ပေါ်မှာပဲ မူတည်ပြီး ဆုံးဖြတ်ပါ။\n- Confidentiality (လျှို့ဝှက်ထိန်းသိမ်းခြင်း): အတွင်းရေးအချက်အလက်တွေကို အပြင်လူ (သို့) အခြားဌာနတွေကို ပြန်မပြောပြပါနဲ့။",
    "professional competence": "Professional Competence:\nကိုယ်မသိတဲ့ အပိုင်း (သို့) ကိုယ်နဲ့ မကျွမ်းကျင်တဲ့နယ်ပယ်ကို စစ်ဆေးရမယ်ဆိုရင် အထက်လူကြီးကို အချိန်မီ အကြောင်းကြားပြီး အကူအညီတောင်းပါ။",

    # 4. Tips & Golden Rule
    "golden rule": "Golden Rule:\n\"Auditor တစ်ယောက် မရှိတော့သည့်တိုင် Working Paper ကို ကြည့်ရုံနဲ့ ဘာတွေလုပ်ခဲ့သလဲ၊ ဘာတွေတွေ့ခဲ့သလဲဆိုတာကို အခြားသူတစ်ယောက်က ချက်ချင်းနားလည်နိုင်ရမည်။\"",
    "content checklist": "Content Checklist (Working Paper တွင် ပါဝင်ရမည့်အချက်များ):\n- Who: ဘယ်သူစစ်တာလဲ?\n- When: ဘယ်အချိန်က စစ်တာလဲ?\n- What: ဘာကိုစစ်တာလဲ?\n- How: ဘယ်လိုနည်းလမ်းနဲ့ စစ်တာလဲ?\n- Finding: ဘာတွေ့ရှိချက်ရှိလဲ? (Issue + Impact + Recommendation)",

    # 5. Critical Audit Areas
    "fraud awareness": "Fraud Awareness (လိမ်လည်မှုများအား သတိပြုခြင်း):\n- အချက်အလက်တွေ တစ်ခုနဲ့တစ်ခု မကိုက်ညီနေခြင်း (Mismatch)\n- အကြောင်းပြချက် မခိုင်လုံဘဲ စာရင်းတွေကို အကြိမ်ကြိမ် ပြင်ဆင်ထားခြင်း\n- ဝန်ထမ်းတွေရဲ့ ပုံမှန်မဟုတ်တဲ့ အပြုအမူများ (ဥပမာ- စစ်ဆေးချိန် စိတ်လှုပ်ရှားနေခြင်း)",
    "materiality": "Materiality Concept:\nAudit မှာ အရာအားလုံးကို 100% စစ်ဖို့ မဖြစ်နိုင်ပါဘူး။ အရေးကြီးတဲ့ ပမာဏ (Material Amount) ကို အဓိကထားပြီး အချိန်ပေးပါ။ အရေးမကြီးတဲ့ အမှားအယွင်းသေးသေးလေးတွေအတွက် အချိန်အများကြီး မကုန်ပါစေနဲ့။",
    "audit trail": "The Audit Trail (အထောက်အထားလမ်းကြောင်း):\nငွေပေးချေမှု တစ်ခုကို စစ်မယ်ဆိုရင် Request Form -> Approval -> Invoice -> Delivery Order -> Payment Receipt ဆိုတဲ့ အဆင့်ဆင့်လမ်းကြောင်းကို အမြဲတမ်း ပြန်လည်ခြေရာခံပါ။",

    # 6. Dos & Don'ts
    "dos and don'ts": "Dos & Don'ts:\nDos (လုပ်သင့်သည်များ):\n- အလုပ်စမလုပ်ခင် Procedure ကို အရင်ဖတ်ပါ။\n- မသိတာရှိရင် မေးဖို့ မရှက်ပါနဲ့။\n- အထောက်အထားတွေကို စနစ်တကျ သိမ်းဆည်းပါ။\nDon'ts (မလုပ်သင့်သည်များ):\n- အထောက်အထား မရှိဘဲ ကောက်ချက်မချပါနဲ့။\n- အချိန်ကျော်လွန်ခြင်း မပြုပါနဲ့။",

    # 7. Communication Skills
    "communication skills": "Communication Skills:\n- Constructive Feedback: 'ဒီနေရာမှာ စာရင်းနည်းနည်းလွဲနေသလိုပဲ၊ ဘာကြောင့်ဖြစ်ရတာလဲ' ဟု ပုံစံမျိုးဖြင့် မေးမြန်းပါ။\n- No Confrontation: စစ်ဆေးခံရသူနဲ့ စကားများခြင်း၊ ရန်ဖြစ်ခြင်း လုံးဝမလုပ်ပါနဲ့။",

    # 8. Quick Tips
    "quick tips": "Quick Tips Module:\n- Tip 1: ဒီအချက်အလက်က မှန်ကန်တယ်ဆိုတာ ဘာသက်သေပြနိုင်မလဲ?\n- Tip 2: Working Paper ရေးရင် ချက်ချင်းရေးပါ၊ နောက်မှ ရေးမယ်ဆိုပြီး ချန်မထားပါနဲ့။\n- Tip 3: Audit စလုပ်တိုင်း Scope (ဘာတွေကို စစ်မှာလဲ) ကို အရင်သတ်မှတ်ပါ။"
}

# ခလုတ်များ ဖန်တီးခြင်း
def get_menu_keyboard():
    keyboard = [
        [InlineKeyboardButton("🎯 Audit Objective", callback_data="audit objective"),
         InlineKeyboardButton("🔍 Skepticism", callback_data="professional skepticism")],
        [InlineKeyboardButton("📊 Stock Count", callback_data="stock count"),
         InlineKeyboardButton("💵 Cash Count", callback_data="cash count")],
        [InlineKeyboardButton("⚖️ Ethics", callback_data="ethics"),
         InlineKeyboardButton("📌 Golden Rule", callback_data="golden rule")],
        [InlineKeyboardButton("⚠️ Dos & Don'ts", callback_data="dos and don'ts"),
         InlineKeyboardButton("🚨 Fraud Awareness", callback_data="fraud awareness")],
        [InlineKeyboardButton("💡 Quick Tips", callback_data="quick tips"),
         InlineKeyboardButton("💬 Communication", callback_data="communication skills")]
    ]
    return InlineKeyboardMarkup(keyboard)

async def post_init(application):
    commands = [
        BotCommand("start", "ဘော့ကို စတင်ရန်နှင့် မီနူးဖွင့်ရန်"),
        BotCommand("stock", "Stock Count အချက်အလက်"),
        BotCommand("ethics", "Ethics ဆိုင်ရာ အချက်အလက်"),
        BotCommand("golden", "Golden Rule အချက်အလက်")
    ]
    await application.bot.set_my_commands(commands)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = "မင်္ဂလာပါ ခင်ဗျာ။ ဂျူနီယာ အော်ဒီတာများအတွက် လိုအပ်သော အချက်အလက်များကို အောက်ပါခလုတ်များမှ တစ်ဆင့် ရွေးချယ်နိုင်ပါသည် -"
    await update.message.reply_text(welcome_text, reply_markup=get_menu_keyboard())

async def command_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    command = update.message.text[1:].lower()
    if command == "stock":
        await update.message.reply_text(knowledge_base["stock count"])
    elif command == "ethics":
        await update.message.reply_text(knowledge_base["ethics"])
    elif command == "golden":
        await update.message.reply_text(knowledge_base["golden rule"])
    else:
        await update.message.reply_text("အချက်အလက် မတွေ့ရှိပါ။")

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    key = query.data
    if key in knowledge_base:
        await query.message.reply_text(knowledge_base[key])

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text.lower()
    response_sent = False
    for key, value in knowledge_base.items():
        if key in user_text:
            await update.message.reply_text(value)
            response_sent = True
            break
    if not response_sent:
        await update.message.reply_text("တောင်းဆိုထားသော အချက်အလက် မတွေ့ရှိပါ။ အောက်ပါ မီနူးမှ ရွေးချယ်နိုင်ပါသည် -", reply_markup=get_menu_keyboard())

def main():
    application = ApplicationBuilder().token(TOKEN).post_init(post_init).build()
    
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler(["stock", "ethics", "golden"], command_handler))
    application.add_handler(CallbackQueryHandler(button_click))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("Auditor Knowledge Bot အပြည့်အစုံ စတင်အလုပ်လုပ်နေပါပြီ...")
    application.run_polling()

if __name__ == '__main__':
    main()