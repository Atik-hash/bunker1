"""BunkerUz uchun ikki tilli interfeys matnlari."""

from __future__ import annotations


def _bi(uz: str, ru: str) -> tuple[str, str]:
    return (uz, ru)


TEXTS: dict[str, tuple[str, str]] = {
    # ------------------------------------------------------------- umumiy
    "brand": _bi("☢️ <b>BUNKER UZ</b>", "☢️ <b>BUNKER UZ</b>"),
    "divider": _bi("━━━━━━━━━━━━━━━━━━", "━━━━━━━━━━━━━━━━━━"),
    "open_bot_button": _bi("🤖 Botga o'tish", "🤖 Перейти в бота"),
    "join_button": _bi("🚪 Qo'shilish", "🚪 Присоединиться"),
    "no_players": _bi("• hali hech kim qo'shilmadi", "• пока никто не присоединился"),
    "yes": _bi("Ha", "Да"),
    "no": _bi("Yo'q", "Нет"),

    # ------------------------------------------------------------- start
    "start_private": _bi(
        "☢️ <b>BunkerUz</b> — omon qolish o'yini!\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Men sizga shaxsiy xabar orqali maxfiy kartangizni yuboraman. "
        "Kartada kasbingiz, sog'lig'ingiz, ko'nikmalaringiz va qo'rquvlaringiz bo'ladi.\n\n"
        "🎮 O'yinni boshlash uchun meni guruhga qo'shing va guruhda <code>/newgame</code> yuboring.\n"
        "🃏 Kartangizni ko'rish: <code>/mycard</code>\n"
        "📜 Qoidalar: <code>/rules</code>\n"
        "🌐 Tilni tanlash: <code>/lang</code>",
        "☢️ <b>BunkerUz</b> — игра на выживание!\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Я пришлю вашу секретную карту в личные сообщения. "
        "На карте будут профессия, здоровье, навыки и страхи.\n\n"
        "🎮 Чтобы начать игру, добавьте меня в группу и отправьте <code>/newgame</code>.\n"
        "🃏 Посмотреть карту: <code>/mycard</code>\n"
        "📜 Правила: <code>/rules</code>\n"
        "🌐 Выбор языка: <code>/lang</code>",
    ),
    "start_group": _bi(
        "☢️ <b>BunkerUz</b> guruhga qo'shildi!\n\n"
        "🎮 Yangi o'yin: <code>/newgame</code>\n"
        "🌐 Guruh tili: <code>/lang</code>\n"
        "📜 Qoidalar: <code>/rules</code>",
        "☢️ <b>BunkerUz</b> добавлен в группу!\n\n"
        "🎮 Новая игра: <code>/newgame</code>\n"
        "🌐 Язык группы: <code>/lang</code>\n"
        "📜 Правила: <code>/rules</code>",
    ),

    # ------------------------------------------------------------- til
    "lang_prompt_private": _bi(
        "🌐 <b>Tilni tanlang</b>\n\n"
        "Shaxsiy xabarlar va kartangiz qaysi tilda ko'rsatilsin?",
        "🌐 <b>Выберите язык</b>\n\n"
        "На каком языке показывать личные сообщения и вашу карту?",
    ),
    "lang_prompt_group": _bi(
        "🌐 <b>Guruh tili</b>\n\n"
        "Guruhdagi e'lonlar va ovozli xabar qaysi tilda bo'lsin?",
        "🌐 <b>Язык группы</b>\n\n"
        "На каком языке будут объявления и голосовое сообщение в группе?",
    ),
    "lang_uz": _bi("🇺🇿 O'zbekcha", "🇺🇿 Узбекский"),
    "lang_ru": _bi("🇷🇺 Русский", "🇷🇺 Русский"),
    "lang_set_user": _bi("✅ Shaxsiy tilingiz: o'zbekcha.", "✅ Ваш личный язык: русский."),
    "lang_set_group": _bi("✅ Guruh tili: o'zbekcha.", "✅ Язык группы: русский."),
    "lang_private_only": _bi(
        "Bu sozlama faqat shaxsiy chatda o'zgartiriladi.",
        "Этот параметр меняется только в личном чате.",
    ),
    "lang_group_only": _bi(
        "Bu sozlama faqat guruhda o'zgartiriladi.",
        "Этот параметр меняется только в группе.",
    ),

    # ------------------------------------------------------------- qoidalar
    "rules": _bi(
        "📜 <b>BunkerUz qoidalari</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "1️⃣ Dunyoda falokat yuz berdi. Bunkerda joy cheklangan.\n"
        "2️⃣ Har bir o'yinchi maxfiy karta oladi: kasb, yosh, sog'liq, ko'nikma, hobbi, qo'rquv va boshqalar.\n"
        "3️⃣ Har raundda har bir o'yinchi <b>bitta</b> xususiyatini ochishi mumkin.\n"
        "4️⃣ Kartangizni ko'rish va ochish: shaxsiy chatda <code>/mycard</code>.\n"
        "5️⃣ Muhokamadan so'ng o'yinchilarning o'zi <b>«Ovoz berishni boshlash»</b> tugmasini bosadi.\n"
        "6️⃣ Eng ko'p ovoz olgan o'yinchi bunkerdan chiqariladi va uning kartasi ochiladi.\n"
        "7️⃣ Bunkerda joy qolgan o'yinchilar g'olib bo'ladi!",
        "📜 <b>Правила BunkerUz</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "1️⃣ В мире произошла катастрофа. Мест в бункере ограниченное количество.\n"
        "2️⃣ Каждый игрок получает секретную карту: профессия, возраст, здоровье, навык, хобби, страх и другое.\n"
        "3️⃣ В каждом раунде игрок может открыть <b>одну</b> характеристику.\n"
        "4️⃣ Посмотреть и открыть карту: <code>/mycard</code> в личном чате.\n"
        "5️⃣ После обсуждения игроки сами нажимают <b>«Начать голосование»</b>.\n"
        "6️⃣ Игрок с наибольшим числом голосов покидает бункер, его карта раскрывается.\n"
        "7️⃣ Игроки, занявшие места в бункере, побеждают!",
    ),

    # ------------------------------------------------------------- yangi o'yin
    "private_only": _bi(
        "Bu buyruq faqat guruhda ishlaydi.",
        "Эта команда работает только в группе.",
    ),
    "group_only_mycard": _bi(
        "Kartangizni ko'rish uchun «🤖 Botga o'tish» tugmasini bosing yoki botga shaxsiy xabar yuboring: <code>/mycard</code>",
        "Чтобы посмотреть карту, нажмите «🤖 Перейти в бота» или напишите боту в личку: <code>/mycard</code>",
    ),
    "game_already_running": _bi(
        "⚠️ Bu guruhda o'yin davom etmoqda.\nYangi o'yin uchun avval <code>/endgame</code> yuboring.",
        "⚠️ В этой группе уже идёт игра.\nЧтобы начать новую, сначала отправьте <code>/endgame</code>.",
    ),
    "old_game_closed": _bi(
        "♻️ Eski o'yin yopildi. Yangi o'yin boshlanadi.",
        "♻️ Старая игра закрыта. Начинается новая игра.",
    ),
    "lobby": _bi(
        "🎮 <b>YANGI O'YIN OCHILDI</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "🏚 <b>{title}</b>\n\n"
        "👥 <b>O'yinchilar: {count}</b>\n"
        "{names}\n\n"
        "⏳ Kamida <b>{min_players}</b> o'yinchi kerak.\n"
        "🚀 Boshlash: <code>/startgame</code>\n"
        "🌐 Til: <code>/lang</code>",
        "🎮 <b>НОВАЯ ИГРА ОТКРЫТА</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "🏚 <b>{title}</b>\n\n"
        "👥 <b>Игроки: {count}</b>\n"
        "{names}\n\n"
        "⏳ Нужно минимум <b>{min_players}</b> игроков.\n"
        "🚀 Начать: <code>/startgame</code>\n"
        "🌐 Язык: <code>/lang</code>",
    ),
    "join_ok": _bi("✅ Siz o'yinga qo'shildingiz!", "✅ Вы присоединились к игре!"),
    "already_joined": _bi("Siz allaqachon qo'shilgansiz.", "Вы уже присоединились."),
    "join_closed": _bi(
        "O'yin allaqachon boshlangan yoki tugagan.",
        "Игра уже началась или закончилась.",
    ),
    "game_not_found": _bi(
        "O'yin topilmadi. <code>/newgame</code> bilan yangi o'yin oching.",
        "Игра не найдена. Откройте новую игру командой <code>/newgame</code>.",
    ),
    "stale_button": _bi(
        "Bu tugma eskirgan. Yangi xabar yuboring.",
        "Эта кнопка устарела. Отправьте новое сообщение.",
    ),

    # ------------------------------------------------------------- startgame
    "no_game": _bi(
        "Avval <code>/newgame</code> bilan o'yin oching.",
        "Сначала откройте игру командой <code>/newgame</code>.",
    ),
    "game_finished_short": _bi(
        "Bu o'yin tugagan. Yangi o'yin uchun <code>/newgame</code> yuboring.",
        "Эта игра закончилась. Для новой отправьте <code>/newgame</code>.",
    ),
    "game_started_already": _bi(
        "O'yin allaqachon boshlangan.",
        "Игра уже началась.",
    ),
    "starting_wait": _bi(
        "Kartalar yuborilmoqda, biroz kuting...",
        "Отправляю карты, подождите немного...",
    ),
    "not_enough_players": _bi(
        "⚠️ Kamida <b>{min_players}</b> o'yinchi kerak. Hozir: <b>{count}</b>.",
        "⚠️ Нужно минимум <b>{min_players}</b> игроков. Сейчас: <b>{count}</b>.",
    ),
    "cards_failed": _bi(
        "⚠️ Bu o'yinchilarga karta yuborib bo'lmadi:\n{names}\n\n"
        "Ular avval botni ochib, <b>Start</b> tugmasini bosishi kerak: {bot_url}\n"
        "Keyin yana <code>/startgame</code> yuboring.",
        "⚠️ Не удалось отправить карты этим игрокам:\n{names}\n\n"
        "Им нужно открыть бота и нажать <b>Start</b>: {bot_url}\n"
        "Затем снова отправьте <code>/startgame</code>.",
    ),
    "cards_sent_private": _bi(
        "📩 Maxfiy kartangiz shaxsiy xabarga yuborildi.",
        "📩 Ваша секретная карта отправлена в личные сообщения.",
    ),
    "deck_error": _bi(
        "⚠️ Kartalar to'plamini tayyorlab bo'lmadi. Qayta urinib ko'ring.",
        "⚠️ Не удалось подготовить колоду карт. Попробуйте ещё раз.",
    ),

    # ------------------------------------------------------------- hikoya
    "story": _bi(
        "🚨 <b>O'YIN BOSHLANDI!</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "☢️ <b>FALOKAT: {disaster_title}</b>\n"
        "<blockquote>{disaster_story}</blockquote>\n\n"
        "🏚 <b>BUNKER: {bunker_name}</b>\n"
        "<blockquote>{bunker_desc}</blockquote>\n\n"
        "{bunker_rows}\n\n"
        "🪑 <b>Bunkerda joylar:</b> {places}\n"
        "👥 <b>O'yinchilar:</b> {players}\n\n"
        "🃏 Kartangizni ko'rish: <code>/mycard</code>\n"
        "🗣 Muhokama qiling. Tayyor bo'lganda ovoz berishni <b>o'zingiz</b> boshlang.",
        "🚨 <b>ИГРА НАЧАЛАСЬ!</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "☢️ <b>КАТАСТРОФА: {disaster_title}</b>\n"
        "<blockquote>{disaster_story}</blockquote>\n\n"
        "🏚 <b>БУНКЕР: {bunker_name}</b>\n"
        "<blockquote>{bunker_desc}</blockquote>\n\n"
        "{bunker_rows}\n\n"
        "🪑 <b>Мест в бункере:</b> {places}\n"
        "👥 <b>Игроки:</b> {players}\n\n"
        "🃏 Посмотреть карту: <code>/mycard</code>\n"
        "🗣 Обсуждайте. Когда будете готовы, <b>сами</b> начните голосование.",
    ),
    "voice_caption": _bi(
        "🔊 Falokat va bunker haqida qisqa hikoya.",
        "🔊 Краткий рассказ о катастрофе и бункере.",
    ),
    "bunker_photo_caption": _bi(
        "🏚 <b>{name}</b>\n☢️ Falokat: <b>{disaster}</b>\n\n"
        "Bu rasmda bunker haqidagi ma'lumotlar ko'rsatilgan.",
        "🏚 <b>{name}</b>\n☢️ Катастрофа: <b>{disaster}</b>\n\n"
        "На этом изображении — информация о бункере.",
    ),
    "bunker_row": _bi(
        "▫️ <b>{label}:</b> {value}",
        "▫️ <b>{label}:</b> {value}",
    ),

    # ------------------------------------------------------------- karta
    "card_title": _bi(
        "🃏 <b>SIZNING MAXFIY KARTANGIZ</b>\n"
        "🏚 {title}\n"
        "🔁 Raund: <b>{round}</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "{fields}\n\n"
        "🔒 Bu kartani boshqalarga ko'rsatmang!\n"
        "👇 Har raundda bitta xususiyatni ochish mumkin.",
        "🃏 <b>ВАША СЕКРЕТНАЯ КАРТА</b>\n"
        "🏚 {title}\n"
        "🔁 Раунд: <b>{round}</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "{fields}\n\n"
        "🔒 Не показывайте эту карту другим!\n"
        "👇 В каждом раунде можно открыть одну характеристику.",
    ),
    "card_field": _bi(
        "▫️ <b>{label}:</b> {value}{mark}",
        "▫️ <b>{label}:</b> {value}{mark}",
    ),
    "card_revealed_mark": _bi(" ✅ <i>(ochilgan)</i>", " ✅ <i>(открыто)</i>"),
    "card_caption": _bi(
        "🃏 <b>{name}</b> — maxfiy karta\n🏚 {title}\n🔁 {round}-raund",
        "🃏 <b>{name}</b> — секретная карта\n🏚 {title}\n🔁 Раунд {round}",
    ),
    "card_image_caption": _bi(
        "🃏 <b>{name}</b> — maxfiy karta",
        "🃏 <b>{name}</b> — секретная карта",
    ),
    "card_full_caption": _bi(
        "🃏 <b>{name}</b>ning to'liq kartasi",
        "🃏 Полная карта игрока <b>{name}</b>",
    ),
    "choose_reveal": _bi(
        "👇 <b>Qaysi xususiyatni ochmoqchisiz?</b> Ochilganlari belgilangan va tugmalarda yo'q.",
        "👇 <b>Какое качество хотите открыть?</b> Уже открытые отмечены и убраны из кнопок.",
    ),
    "card_not_yours": _bi(
        "Siz hozircha faol o'yinda emassiz.\nGuruhda <code>/newgame</code> oching va «Qo'shilish» tugmasini bosing.",
        "Вы пока не участвуете в активной игре.\nОткройте <code>/newgame</code> в группе и нажмите «Присоединиться».",
    ),
    "card_send_failed": _bi(
        "Kartani yuborib bo'lmadi. Botni bloklamaganmisiz?",
        "Не удалось отправить карту. Вы не блокировали бота?",
    ),
    "card_eliminated": _bi(
        "🚪 Siz «{title}» o'yinidan chiqarilgansiz.\n\n🃏 Sizning kartangiz:",
        "🚪 Вас исключили из игры «{title}».\n\n🃏 Ваша карта:",
    ),
    "card_game_finished": _bi(
        "🏆 «{title}» o'yini tugagan.\n\n🃏 Sizning kartangiz:",
        "🏆 Игра «{title}» завершена.\n\n🃏 Ваша карта:",
    ),

    # ------------------------------------------------------------- ochish
    "reveal_button": _bi("🔎 {label}", "🔎 {label}"),
    "reveal_random_button": _bi("🎲 Tasodifiy xususiyatni ochish", "🎲 Открыть случайную характеристику"),
    "reveal_group": _bi(
        "🃏 <b>{name}</b> kartasidan xususiyat ochdi — {round}-raund:\n\n"
        "▫️ <b>{label}:</b> {value}\n\n"
        "🗣 Muhokama davom etadi.",
        "🃏 <b>{name}</b> открыл характеристику из карты — раунд {round}:\n\n"
        "▫️ <b>{label}:</b> {value}\n\n"
        "🗣 Обсуждение продолжается.",
    ),
    "reveal_ok": _bi("✅ Xususiyat guruhga ochildi!", "✅ Характеристика раскрыта в группе!"),
    "reveal_already": _bi(
        "Bu xususiyat allaqachon ochilgan.",
        "Эта характеристика уже открыта.",
    ),
    "reveal_limit": _bi(
        "Bu raundda allaqachon {limit} ta xususiyat ochdingiz. Keyingi raundni kuting.",
        "В этом раунде вы уже открыли {limit} характеристику. Дождитесь следующего раунда.",
    ),
    "reveal_all_done": _bi(
        "Barcha xususiyatlar allaqachon ochilgan.",
        "Все характеристики уже открыты.",
    ),
    "reveal_unavailable": _bi(
        "Hozir kartani ochish mumkin emas.",
        "Сейчас нельзя открыть карту.",
    ),
    "game_not_active": _bi(
        "O'yin faol emas.",
        "Игра неактивна.",
    ),
    "not_in_game": _bi(
        "Siz bu o'yinda emassiz.",
        "Вы не участвуете в этой игре.",
    ),
    "eliminated_no_action": _bi(
        "Siz o'yindan chiqarilgansiz.",
        "Вы исключены из игры.",
    ),
    "voting_active_alert": _bi(
        "Avval ovoz berishni yakunlang.",
        "Сначала завершите голосование.",
    ),

    # ------------------------------------------------------------- ovoz
    "vote_start_button": _bi("🗳 Ovoz berishni boshlash", "🗳 Начать голосование"),
    "vote_started_alert": _bi("Ovoz berish boshlandi!", "Голосование началось!"),
    "vote_already": _bi(
        "Ovoz berish allaqachon davom etmoqda.",
        "Голосование уже идёт.",
    ),
    "vote_lock_wait": _bi(
        "Ovoz berish boshlanmoqda, biroz kuting...",
        "Голосование начинается, подождите...",
    ),
    "vote_text": _bi(
        "🗳 <b>{mode} — {round}-raund</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Kim bunkerdan chiqarilsin?\n\n"
        "{candidates}\n\n"
        "🗳 Ovoz berdi: <b>{voted}/{total}</b>\n"
        "⏭ O'tkazib yubordi: <b>{skipped}/{total}</b>\n"
        "Har bir o'yinchi bitta nomzodga ovoz beradi yoki o'tkazib yuboradi.",
        "🗳 <b>{mode} — раунд {round}</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Кого исключить из бункера?\n\n"
        "{candidates}\n\n"
        "🗳 Проголосовали: <b>{voted}/{total}</b>\n"
        "⏭ Пропустили: <b>{skipped}/{total}</b>\n"
        "Каждый игрок голосует за одного кандидата или пропускает голосование.",
    ),
    "vote_mode_normal": _bi("OVOZ BERISH", "ГОЛОСОВАНИЕ"),
    "vote_mode_runoff": _bi("QAYTA OVOZ BERISH", "ПОВТОРНОЕ ГОЛОСОВАНИЕ"),
    "vote_finish_button": _bi("⏹ Ovoz berishni yakunlash", "⏹ Завершить голосование"),
    "vote_skip_button": _bi("⏭ Ovoz berishni o'tkazib yuborish", "⏭ Пропустить голосование"),
    "vote_skip_alert": _bi("Siz ovoz berishni o'tkazib yubordingiz.", "Вы пропустили голосование."),
    "vote_skip_already": _bi(
        "Siz allaqachon o'tkazib yubordingiz.",
        "Вы уже пропустили голосование.",
    ),
    "vote_skip_wait": _bi(
        "O'tkazib yubordingiz. Boshqa o'yinchilarni kuting.",
        "Вы пропустили. Ожидайте других игроков.",
    ),
    "vote_skipped": _bi(
        "⏭ <b>Ovoz berish o'tkazib yuborildi.</b>\n\n"
        "Hech kim bunkerdan chiqarilmadi. Keyingi raund boshlandi.",
        "⏭ <b>Голосование пропущено.</b>\n\n"
        "Никто не был исключён из бункера. Начался следующий раунд.",
    ),
    "vote_skip_restart": _bi(
        "🗳 Tayyor bo'lganda ovoz berishni qaytadan boshlang.",
        "🗳 Когда будете готовы, начните голосование заново.",
    ),
    "vote_candidate": _bi("❌ {name}", "❌ {name}"),
    "vote_accepted": _bi("✅ Ovozingiz qabul qilindi.", "✅ Ваш голос принят."),
    "vote_not_candidate": _bi(
        "Bu nomzodga ovoz berib bo'lmaydi.",
        "За этого кандидата голосовать нельзя.",
    ),
    "vote_expired": _bi(
        "Bu ovoz berish eskirgan.",
        "Это голосование устарело.",
    ),
    "vote_finalizing": _bi(
        "Ovoz berish yakunlanmoqda...",
        "Голосование завершается...",
    ),
    "vote_no_votes": _bi(
        "Hali hech kim ovoz bermadi.",
        "Пока никто не проголосовал.",
    ),
    "vote_only_alive": _bi(
        "Faqat tirik o'yinchilar ovoz berishi mumkin.",
        "Голосовать могут только живые игроки.",
    ),
    "vote_only_alive_end": _bi(
        "Faqat tirik o'yinchilar yakunlay oladi.",
        "Завершить могут только живые игроки.",
    ),
    "only_creator": _bi(
        "⛔ Bu amalni faqat o'yin yaratuvchisi bajarishi mumkin.",
        "⛔ Это действие может выполнить только создатель игры.",
    ),
    "host_changed": _bi(
        "👤 Yaratuvchi o'yinni tark etgani uchun boshqaruv endi <b>{name}</b> ga tegishli.",
        "👤 Создатель покинул игру — управление теперь у <b>{name}</b>.",
    ),
    "vote_result_line": _bi(
        "• {name} — <b>{count}</b> ovoz",
        "• {name} — <b>{count}</b> голос(ов)",
    ),
    "vote_skip_result_line": _bi(
        "• O'tkazib yuborganlar — <b>{count}</b>",
        "• Пропустили голосование — <b>{count}</b>",
    ),
    "vote_tie_skip": _bi(
        "🤝 <b>TENGLEK!</b>\n\n"
        "Ovoz olganlar bilan o'tkazib yuborganlar soni teng: <b>{skipped}</b> = <b>{top_votes}</b>.\n\n"
        "{results}\n\n"
        "Hech kim chiqarilmaydi — barcha tirik o'yinchilar qayta ovoz beradi.",
        "🤝 <b>НИЧЬЯ!</b>\n\n"
        "Число голосов равно числу пропустивших: <b>{skipped}</b> = <b>{top_votes}</b>.\n\n"
        "{results}\n\n"
        "Никто не исключается — все живые игроки голосуют заново.",
    ),
    "vote_tie_again": _bi(
        "🤝 <b>QAYTA TENGLEK!</b>\n\n"
        "Hech kim chiqarilmaydi, keyingi raund boshlanadi.\n\n{results}",
        "🤝 <b>СНОВА НИЧЬЯ!</b>\n\n"
        "Никто не исключается, начинается следующий раунд.\n\n{results}",
    ),
    "vote_tie": _bi(
        "🤝 <b>TENGLEK!</b>\n\n{tied} bir xil ovoz oldi.\n\n{results}\n\n"
        "Qayta ovoz berish boshlanadi. Faqat shu nomzodlar orasidan tanlang.",
        "🤝 <b>НИЧЬЯ!</b>\n\n{tied} получили одинаковое число голосов.\n\n{results}\n\n"
        "Начинается повторное голосование. Выбирайте только среди этих кандидатов.",
    ),
    "vote_tie_random": _bi(
        "⚠️ Tenglik saqlanib qoldi, tasodifiy tanlov qilindi.",
        "⚠️ Ничья сохранилась, выбор сделан случайно.",
    ),
    "eliminated": _bi(
        "🚪 <b>{name}</b> bunkerdan chiqarildi!\n\n"
        "Ovoz natijalari:\n{results}{tie_note}",
        "🚪 <b>{name}</b> исключён из бункера!\n\n"
        "Результаты голосования:\n{results}{tie_note}",
    ),

    # ------------------------------------------------------------- raund / oxir
    "round_started": _bi(
        "🔁 <b>{round}-RAUND BOSHLANDI!</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🟢 <b>Tirik o'yinchilar:</b>\n{names}\n\n"
        "🃏 Har kim bitta xususiyatini ochishi mumkin: <code>/mycard</code>\n"
        "🗣 Muhokama qiling, tayyor bo'lganda ovoz berishni boshlang.",
        "🔁 <b>РАУНД {round} НАЧАЛСЯ!</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🟢 <b>Живые игроки:</b>\n{names}\n\n"
        "🃏 Каждый может открыть одну характеристику: <code>/mycard</code>\n"
        "🗣 Обсуждайте, когда будете готовы — начните голосование.",
    ),
    "round_private": _bi(
        "🔔 «{title}» guruhida {round}-raund boshlandi.\n"
        "Kartangizni ko'rish va xususiyat ochish uchun <code>/mycard</code> yuboring.",
        "🔔 В группе «{title}» начался раунд {round}.\n"
        "Чтобы посмотреть карту и открыть характеристику, отправьте <code>/mycard</code>.",
    ),
    "finished": _bi(
        "🏆 <b>O'YIN TUGADI!</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🪑 Bunkerda joylashganlar:\n{names}\n\n"
        "🪑 Joylar: <b>{places}</b>\n"
        "🔁 Raundlar: <b>{round}</b>\n\n"
        "Yangi o'yin uchun: <code>/newgame</code>",
        "🏆 <b>ИГРА ЗАВЕРШЕНА!</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🪑 Заняли места в бункере:\n{names}\n\n"
        "🪑 Мест: <b>{places}</b>\n"
        "🔁 Раундов: <b>{round}</b>\n\n"
        "Для новой игры: <code>/newgame</code>",
    ),
    "endgame": _bi(
        "🛑 O'yin to'xtatildi. Yangi o'yin uchun <code>/newgame</code> yuboring.",
        "🛑 Игра остановлена. Для новой игры отправьте <code>/newgame</code>.",
    ),
    "no_game_end": _bi(
        "Bu guruhda o'yin yo'q.",
        "В этой группе нет игры.",
    ),

    # ------------------------------------------------------------- status
    "status_lobby": _bi(
        "📊 <b>O'yin holati: yig'ilmoqda</b>\n"
        "👥 Qo'shilganlar ({count}):\n{names}",
        "📊 <b>Статус игры: набор игроков</b>\n"
        "👥 Присоединились ({count}):\n{names}",
    ),
    "status_game": _bi(
        "📊 <b>O'yin holati: davom etmoqda</b>\n"
        "🔁 Raund: <b>{round}</b>\n"
        "🪑 Joylar: <b>{places}</b>\n"
        "👥 Tirik o'yinchilar ({alive_count}):\n{names}",
        "📊 <b>Статус игры: идёт</b>\n"
        "🔁 Раунд: <b>{round}</b>\n"
        "🪑 Мест: <b>{places}</b>\n"
        "👥 Живые игроки ({alive_count}):\n{names}",
    ),
    "status_eliminated": _bi(
        "\n\n🚪 Chiqarilganlar:\n{names}",
        "\n\n🚪 Исключённые:\n{names}",
    ),
    "status_voting": _bi(
        "\n\n🗳 Hozir ovoz berish davom etmoqda.",
        "\n\n🗳 Сейчас идёт голосование.",
    ),
    "status_finished": _bi(
        "\n\n🏆 O'yin tugagan.",
        "\n\n🏆 Игра завершена.",
    ),

    # ------------------------------------------------------------- xatolar
    "invalid_button": _bi("Noto'g'ri tugma.", "Неверная кнопка."),
    "unknown_command": _bi(
        "Buyruq tushunarsiz. <code>/help</code> yuboring.",
        "Команда непонятна. Отправьте <code>/help</code>.",
    ),
}


def t(lang: str, key: str, **kwargs) -> str:
    """Matnni tilga moslab qaytaradi va `{}` o'rniga qiymatlarni qo'yadi."""
    pair = TEXTS.get(key)
    if not pair:
        return f"[{key}]"
    text = pair[1] if lang == "ru" else pair[0]
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, ValueError):
            return text
    return text
