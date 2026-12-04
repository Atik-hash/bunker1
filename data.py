"""BunkerUz uchun ikki tilli (o'zbek / rus) ma'lumotlar.

Barcha matnlar `B(uz, ru)` ko'rinishida saqlanadi. `tr()` yordamida
tanlangan tilga mos qiymat olinadi.
"""

import random


def B(uz: str, ru: str) -> tuple[str, str]:
    return (uz, ru)


def tr(value, lang: str = "uz") -> str:
    if isinstance(value, tuple):
        return value[1] if lang == "ru" else value[0]
    return str(value)


# ---------------------------------------------------------------- KARTALAR

PROFESSIONS = [
    B("Shifokor (jarroh)", "Врач (хирург)"),
    B("Hamshira", "Медсестра"),
    B("Feldsher", "Фельдшер"),
    B("Stomatolog", "Стоматолог"),
    B("Psixiatr", "Психиатр"),
    B("Oshpaz", "Повар"),
    B("Konditer", "Кондитер"),
    B("Novvoy", "Пекарь"),
    B("Qassob", "Мясник"),
    B("Sutchi", "Дояр"),
    B("Quruvchi", "Строитель"),
    B("Me'mor", "Архитектор"),
    B("Duradgor", "Плотник"),
    B("Payvandchi", "Сварщик"),
    B("Temirchi", "Кузнец"),
    B("Elektrik", "Электрик"),
    B("Santexnik", "Сантехник"),
    B("Chilangar", "Слесарь"),
    B("Muhandis", "Инженер"),
    B("Geodezist", "Геодезист"),
    B("O'qituvchi", "Учитель"),
    B("Maktab direktori", "Директор школы"),
    B("Tarbiyachi", "Воспитатель"),
    B("Psixolog", "Психолог"),
    B("Tarjimon", "Переводчик"),
    B("Dasturchi", "Программист"),
    B("Tizim administratori", "Системный администратор"),
    B("Radiotexnik", "Радиотехник"),
    B("Laborant", "Лаборант"),
    B("Kimyogar", "Химик"),
    B("Biolog", "Биолог"),
    B("Geolog", "Геолог"),
    B("Agronom", "Агроном"),
    B("Fermer", "Фермер"),
    B("Chorvador", "Животновод"),
    B("Bog'bon", "Садовник"),
    B("Asalarichi", "Пасечник"),
    B("Baliqchi", "Рыбак"),
    B("Ovchi", "Охотник"),
    B("O'rmonchi", "Лесник"),
    B("Haydovchi", "Водитель"),
    B("Taksichi", "Таксист"),
    B("Traktorchi", "Тракторист"),
    B("Uchuvchi", "Пилот"),
    B("Dengizchi", "Моряк"),
    B("Politsiyachi", "Полицейский"),
    B("O't o'chiruvchi", "Пожарный"),
    B("Qutqaruvchi", "Спасатель"),
    B("Askar (zaxira)", "Военный (запас)"),
    B("Qo'riqchi", "Охранник"),
    B("Advokat", "Адвокат"),
    B("Sudya", "Судья"),
    B("Bankir", "Банкир"),
    B("Buxgalter", "Бухгалтер"),
    B("Iqtisodchi", "Экономист"),
    B("Jurnalist", "Журналист"),
    B("Rassom", "Художник"),
    B("Musiqachi", "Музыкант"),
    B("Aktyor", "Актёр"),
    B("Sportchi", "Спортсмен"),
    B("Trener", "Тренер"),
    B("Tikuvchi", "Швея"),
    B("Sartarosh", "Парикмахер"),
    B("Sotuvchi", "Продавец"),
    B("Dorixona xodimi", "Аптекарь"),
    B("Veterinar", "Ветеринар"),
    B("Arxeolog", "Археолог"),
    B("Kutubxonachi", "Библиотекарь"),
    B("Notarius", "Нотариус"),
    B("Logist", "Логист"),
]

HEALTH = [
    B("To'liq sog'lom", "Полностью здоров"),
    B("Temir salomatlik", "Железное здоровье"),
    B("Sportchi salomatligi", "Спортивное здоровье"),
    B("Yengil shamollash", "Лёгкая простуда"),
    B("Astma", "Астма"),
    B("Yurak kasalligi", "Болезнь сердца"),
    B("Yuqori qon bosimi", "Высокое давление"),
    B("Past qon bosimi", "Низкое давление"),
    B("Qandli diabet", "Сахарный диабет"),
    B("Epilepsiya", "Эпилепсия"),
    B("Artrit", "Артрит"),
    B("Bel og'rig'i", "Боль в спине"),
    B("Migren", "Мигрень"),
    B("Uyqusizlik", "Бессонница"),
    B("Oshqozon yarasi", "Язва желудка"),
    B("Buyrak kasalligi", "Болезнь почек"),
    B("Qalqonsimon bez muammosi", "Проблемы щитовидной железы"),
    B("Anemiya", "Анемия"),
    B("Ko'zi yomon ko'radi", "Плохое зрение"),
    B("Eshitish qobiliyati past", "Плохой слух"),
    B("Bir oyog'i nogiron", "Травма ноги"),
    B("Bitta oyog'i yo'q", "Одной ноги нет"),
    B("Bitta qo'li yo'q", "Одной руки нет"),
    B("Ikkala oyog'i yo'q", "Обеих ног нет"),
    B("Ikkala qo'li yo'q", "Обеих рук нет"),
    B("Shol (harakat cheklangan)", "Хромой (ограниченная подвижность)"),
    B("Qo'li jarohatlangan", "Травма руки"),
    B("Allergiya (changga)", "Аллергия на пыль"),
    B("Immunitet past", "Слабый иммунитет"),
    B("Depressiya", "Депрессия"),
    B("Vahima hurujlari", "Панические атаки"),
    B("Surunkali charchoq", "Хроническая усталость"),
]

SKILLS = [
    B("Birinchi yordam", "Первая помощь"),
    B("Jarrohlik asoslari", "Основы хирургии"),
    B("Dorivor o'simliklar", "Лекарственные растения"),
    B("Ovqat konservalash", "Консервирование"),
    B("Non yopish", "Выпечка хлеба"),
    B("Go'shtni qayta ishlash", "Обработка мяса"),
    B("Suv tozalash", "Очистка воды"),
    B("Quyoshda suv distillash", "Солнечная дистилляция"),
    B("Olov yoqish", "Разведение огня"),
    B("Baliq tutish", "Рыбалка"),
    B("Ov qilish", "Охота"),
    B("Tuzoq qurish", "Ловушки"),
    B("Yo'nalishni aniqlash", "Ориентирование"),
    B("Xarita bilan ishlash", "Работа с картой"),
    B("Yulduzlar bo'yicha yo'l topish", "Навигация по звёздам"),
    B("Bino qurish", "Строительство"),
    B("G'isht terish", "Кладка"),
    B("Duradgorlik", "Столярное дело"),
    B("Payvandlash", "Сварка"),
    B("Elektr simlarini ulash", "Электромонтаж"),
    B("Generator ta'mirlash", "Ремонт генератора"),
    B("Radio ta'mirlash", "Ремонт радио"),
    B("Avtomobil ta'mirlash", "Ремонт авто"),
    B("Tikuvchilik", "Шитьё"),
    B("Charm ishlash", "Работа с кожей"),
    B("Bog'dorchilik", "Садоводство"),
    B("Ekin ekish", "Земледелие"),
    B("Chorva boqish", "Уход за скотом"),
    B("Asalari boqish", "Пчеловодство"),
    B("O'zini himoya qilish", "Самооборона"),
    B("Muzokara olib borish", "Переговоры"),
    B("Dars berish", "Обучение"),
    B("Kimyo bilimlari", "Химия"),
    B("Psixologik yordam", "Психологическая помощь"),
    B("Qurilish chizmalari", "Строительные чертежи"),
]

HOBBIES = [
    B("Baliq ovlash", "Рыбалка"),
    B("Ovchilik", "Охота"),
    B("Shaxmat", "Шахматы"),
    B("Gitara chalish", "Игра на гитаре"),
    B("Pianino", "Пианино"),
    B("Yoga", "Йога"),
    B("Kitob o'qish", "Чтение книг"),
    B("Bog'dorchilik", "Садоводство"),
    B("Pazandachilik", "Кулинария"),
    B("Futbol", "Футбол"),
    B("Basketbol", "Баскетбол"),
    B("Yugurish", "Бег"),
    B("Velosiped", "Велосипед"),
    B("Rasm chizish", "Рисование"),
    B("Foto suratga olish", "Фотография"),
    B("Tikuvchilik", "Шитьё"),
    B("Radiotexnika", "Радиотехника"),
    B("Alpinizm", "Альпинизм"),
    B("Qo'shiq aytish", "Пение"),
    B("Raqs", "Танцы"),
    B("Otda yurish", "Верховая езда"),
    B("Kulolchilik", "Гончарное дело"),
    B("Kamondan otish", "Стрельба из лука"),
    B("Suzish", "Плавание"),
    B("Sayyohlik", "Туризм"),
    B("Tarix", "История"),
    B("Astronomiya", "Астрономия"),
    B("Duradgorlik", "Столярное дело"),
]

PHOBIAS = [
    B("Qorong'ilikdan qo'rqadi", "Боится темноты"),
    B("Yopiq joydan qo'rqadi", "Боится замкнутых пространств"),
    B("Hasharotlardan qo'rqadi", "Боится насекомых"),
    B("Suvdan qo'rqadi", "Боится воды"),
    B("Balandlikdan qo'rqadi", "Боится высоты"),
    B("Qondan qo'rqadi", "Боится крови"),
    B("Itlardan qo'rqadi", "Боится собак"),
    B("Ommadan qo'rqadi", "Боится толпы"),
    B("Ilonlardan qo'rqadi", "Боится змей"),
    B("Hech narsadan qo'rqmaydi", "Ничего не боится"),
    B("Yolg'izlikdan qo'rqadi", "Боится одиночества"),
    B("Sichqonlardan qo'rqadi", "Боится мышей"),
    B("Ignadan qo'rqadi", "Боится игл"),
    B("Momaqaldiroqdan qo'rqadi", "Боится грозы"),
    B("Olovdan qo'rqadi", "Боится огня"),
    B("Shifokorlardan qo'rqadi", "Боится врачей"),
    B("O'limdan qo'rqadi", "Боится смерти"),
    B("O'rgimchaklardan qo'rqadi", "Боится пауков"),
]

ITEMS = [
    B("Birinchi yordam to'plami", "Аптечка"),
    B("Dori-darmonlar", "Лекарства"),
    B("Gitara", "Гитара"),
    B("Bolta", "Топор"),
    B("Arra", "Пила"),
    B("Pichoq", "Нож"),
    B("Radio", "Радио"),
    B("Fonar", "Фонарь"),
    B("Batareyalar", "Батарейки"),
    B("Urug'lar to'plami", "Набор семян"),
    B("Tibbiy kitoblar", "Медицинские книги"),
    B("Xarita va kompas", "Карта и компас"),
    B("Mushuk", "Кошка"),
    B("Konserva (20 dona)", "Консервы (20 шт.)"),
    B("Kamera", "Камера"),
    B("Shaxmat", "Шахматы"),
    B("Igna va ip", "Иголки и нитки"),
    B("Noutbuk (zaryadsiz)", "Ноутбук (без зарядки)"),
    B("Quyosh paneli", "Солнечная панель"),
    B("Suv filtri", "Фильтр воды"),
    B("Arqon (20 m)", "Верёвка (20 м)"),
    B("Palatka", "Палатка"),
    B("Uxlash xaltasi", "Спальник"),
    B("Qarmoq", "Удочка"),
    B("Ov quroli", "Охотничье ружьё"),
    B("O'q-dorilar", "Патроны"),
    B("Benzin (20 l)", "Бензин (20 л)"),
    B("Generator", "Генератор"),
    B("G'alla urug'lari", "Семена зерновых"),
    B("Asalari uyasi", "Улей"),
    B("Hech narsasi yo'q", "Ничего нет"),
]

FACTS = [
    B("Uch tilda gapiradi", "Говорит на трёх языках"),
    B("Yaqinda bobo/buvi bo'lgan", "Недавно стал дедом/бабушкой"),
    B("Ilgari sudlangan", "Судим в прошлом"),
    B("Juda yaxshi suzadi", "Отлично плавает"),
    B("Tungi qo'riqchi bo'lib ishlagan", "Работал ночным сторожем"),
    B("Bolalarni juda yaxshi ko'radi", "Очень любит детей"),
    B("Juda ko'p gapiradi", "Очень разговорчив"),
    B("Sirni saqlay olmaydi", "Не умеет хранить секреты"),
    B("O't o'chirish kursini bitirgan", "Прошёл курс пожарной безопасности"),
    B("Hech qachon kasal bo'lmagan", "Никогда не болел"),
    B("Mashhur blogger", "Известный блогер"),
    B("Qo'rqoq, lekin aqlli", "Труслив, но умён"),
    B("Yetim o'sgan, hayotga ko'nikkan", "Вырос сиротой и привык к жизни"),
    B("Ikki marta uylangan", "Был женат дважды"),
    B("Bunker qurishda qatnashgan", "Участвовал в строительстве бункера"),
    B("Ilgari qutqaruvchi bo'lgan", "Работал спасателем"),
    B("Tungi smenada ishlagan", "Работал в ночную смену"),
    B("Ovqatni juda tez tayyorlaydi", "Очень быстро готовит"),
    B("Mashinani yaxshi boshqaradi", "Хорошо водит машину"),
    B("Yolg'onni darhol sezadi", "Сразу чувствует ложь"),
    B("Juda kuchli", "Очень сильный"),
    B("Tez yuguradi", "Быстро бегает"),
    B("Sovuqqa chidamli", "Устойчив к холоду"),
    B("Issiqqa chidamli", "Устойчив к жаре"),
    B("Sirli o'tmishi bor", "У него таинственное прошлое"),
    B("Hamma bilan tez til topadi", "Легко находит общий язык"),
    B("Hech kimga ishonmaydi", "Никому не доверяет"),
    B("Qimorda o'ynagan", "Играл в азартные игры"),
    B("Katta qarzdor", "Большой должник"),
    B("Zo'r hikoyachi", "Отличный рассказчик"),
]

CHARACTERS = [
    B("Xotirjam va sovuqqon", "Спокойный и хладнокровный"),
    B("Asabiy va shoshqaloq", "Нервный и торопливый"),
    B("Mehribon, lekin qat'iy", "Добрый, но строгий"),
    B("Yolg'iz ishlashni yaxshi ko'radi", "Любит работать один"),
    B("Jamoa bilan ishlaydi", "Работает в команде"),
    B("Boshqarishni yaxshi ko'radi", "Любит командовать"),
    B("Buyruq olishni yoqtirmaydi", "Не любит подчиняться"),
    B("Kamtar", "Скромный"),
    B("Maqtanchoq", "Хвастливый"),
    B("Hazilkash", "Шутник"),
    B("Jiddiy", "Серьёзный"),
    B("Shubhali", "Подозрительный"),
    B("Sadoqatli", "Верный"),
    B("Xudbin", "Эгоист"),
    B("Himoyachi", "Защитник"),
    B("Tinchliksevar", "Миролюбивый"),
    B("Tajovuzkor", "Агрессивный"),
    B("Sekin qaror qabul qiladi", "Медленно принимает решения"),
    B("Tez qaror qabul qiladi", "Быстро принимает решения"),
    B("Optimist", "Оптимист"),
    B("Pessimist", "Пессимист"),
    B("Realist", "Реалист"),
]

# ---------------------------------------------------------------- FALOKATLAR

DISASTERS = [
    {"title": B("Yadro urushi", "Ядерная война"), "story": B(
        "Shaharlar bir kechada kulga aylandi. Radiatsiya buluti osmonni qopladi, tashqarida har bir nafas o'lim xavfi. Bunker eshigi oxirgi marta yopildi.",
        "Города за одну ночь превратились в пепел. Радиационное облако закрыло небо, каждый вдох снаружи смертелен. Двери бункера закрылись в последний раз.",
    )},
    {"title": B("Global pandemiya", "Глобальная пандемия"), "story": B(
        "Noma'lum virus bir haftada qit'alarni qamrab oldi. Kasalxonalar to'lib-toshdi, ko'chalar bo'shab qoldi. Endi faqat izolyatsiya va toza havo qutqaradi.",
        "Неизвестный вирус за неделю охватил континенты. Больницы переполнены, улицы опустели. Теперь спасают только изоляция и чистый воздух.",
    )},
    {"title": B("Meteorit zarbasi", "Удар метеорита"), "story": B(
        "Katta meteorit okeanga quladi. Osmonda quyoshni to'sadigan chang qatlami paydo bo'ldi, harorat keskin tushdi.",
        "Огромный метеорит упал в океан. В небе появился слой пыли, закрывший солнце, температура резко упала.",
    )},
    {"title": B("Supervulqon", "Супервулкан"), "story": B(
        "Yer osti ulkan vulqoni otildi. Kul shaharlarni ko'mdi, quyosh nuri yo'qoldi, ekinlar nobud bo'ldi.",
        "Огромный подземный вулкан взорвался. Пепел похоронил города, солнечный свет исчез, урожай погиб.",
    )},
    {"title": B("Zombi infeksiyasi", "Зомби-инфекция"), "story": B(
        "Laboratoriyadan chiqqan infeksiya odamlarni tajovuzkor mavjudotlarga aylantirdi. Tunda ko'chalarda qichqiriq eshitiladi.",
        "Инфекция, вырвавшаяся из лаборатории, превратила людей в агрессивных существ. По ночам на улицах слышны крики.",
    )},
    {"title": B("Global toshqin", "Всемирный потоп"), "story": B(
        "Muzliklar erib, okeanlar qirg'oqlarni yutdi. Faqat baland tog'lar va suvdan himoyalangan bunkerlar qoldi.",
        "Ледники растаяли, океаны поглотили побережья. Остались только высокие горы и защищённые от воды бункеры.",
    )},
    {"title": B("Yangi muzlik davri", "Новый ледниковый период"), "story": B(
        "Quyosh nuri kamaydi, harorat -60°C ga tushdi. Tashqarida faqat qor, muz va ochlik hukm suradi.",
        "Солнечный свет ослаб, температура упала до -60°C. Снаружи только снег, лёд и голод.",
    )},
    {"title": B("Quyosh bo'roni", "Солнечная буря"), "story": B(
        "Quyoshdan kelgan ulkan zarba elektr tarmoqlarini yo'q qildi. Radio, internet va telefonlar jim qoldi.",
        "Мощный удар от Солнца уничтожил электросети. Радио, интернет и телефоны замолчали.",
    )},
    {"title": B("Qurg'oqchilik", "Засуха"), "story": B(
        "Ikki yildan beri yomg'ir yog'madi. Daryolar quridi, tuproq yorildi, oziq-ovqat zaxirasi tugamoqda.",
        "Два года не было дождя. Реки пересохли, земля потрескалась, запасы еды заканчиваются.",
    )},
    {"title": B("Kimyoviy bulut", "Химическое облако"), "story": B(
        "Zaharli gaz shaharlar ustidan tarqaldi. Havo ko'rinmas zaharga aylandi, niqobsiz tashqariga chiqish mumkin emas.",
        "Ядовитый газ распространился над городами. Воздух стал невидимым ядом, выходить без маски невозможно.",
    )},
    {"title": B("Kuchli zilzila", "Сильное землетрясение"), "story": B(
        "Kuchli zilzila shaharlarni vayron qildi. Yo'llar yopildi, ko'priklar quladi, qutqaruvchilar yetib kelmaydi.",
        "Сильное землетрясение разрушило города. Дороги перекрыты, мосты рухнули, спасатели не придут.",
    )},
    {"title": B("Biolaboratoriya avariyasi", "Авария в биолаборатории"), "story": B(
        "Tajriba natijasida mutatsiyaga uchragan organizmlar tashqariga qochdi. Ular odamlarga hujum qiladi va tez ko'payadi.",
        "В результате эксперимента мутировавшие организмы вырвались наружу. Они нападают на людей и быстро размножаются.",
    )},
    {"title": B("Doimiy bo'ronlar", "Вечные бури"), "story": B(
        "Yer yuzida bir-birini almashtiruvchi bo'ronlar boshlandi. Chang va shamol ko'rish masofasini nolga tushirdi.",
        "По Земле пошли непрерывные бури. Пыль и ветер снизили видимость до нуля.",
    )},
    {"title": B("AES portlashi", "Взрыв АЭС"), "story": B(
        "Atom stansiyasi portladi. Radioaktiv bulut yuzlab kilometrni qopladi, suv va oziq-ovqatning bir qismi zaharlandi.",
        "Атомная станция взорвалась. Радиоактивное облако накрыло сотни километров, часть воды и еды отравлена.",
    )},
    {"title": B("Dengiz sathining ko'tarilishi", "Поднятие уровня моря"), "story": B(
        "Dengiz sathi bir necha metrga ko'tarildi. Qirg'oq shaharlari suv ostida qoldi, millionlab odamlar boshpana izlamoqda.",
        "Уровень моря поднялся на несколько метров. Прибрежные города ушли под воду, миллионы людей ищут убежище.",
    )},
    {"title": B("Chigirtkalar bosqini", "Нашествие саранчи"), "story": B(
        "Chigirtkalar buluti barcha ekinlarni yeb bitirdi. Omborlar bo'sh, fermerlar ocharchilikka tayyorlanmoqda.",
        "Облако саранчи съело все посевы. Склады пусты, фермеры готовятся к голоду.",
    )},
    {"title": B("Qora tuman", "Чёрный туман"), "story": B(
        "Zaharli zamburug' sporalari havoni qopladi. Nafas olish og'irlashdi, o'pka kasalliklari tez tarqalmoqda.",
        "Ядовитые споры грибка заполнили воздух. Дышать стало тяжело, лёгочные болезни быстро распространяются.",
    )},
    {"title": B("Yer osti cho'kishi", "Обрушение подземелья"), "story": B(
        "Yer yuzida ulkan yoriqlar paydo bo'ldi. Bunker ostidagi tuproq siljimoqda, chiqish yo'llari qulamoqda.",
        "На поверхности появились огромные трещины. Земля под бункером движется, выходы обрушиваются.",
    )},
    {"title": B("Sun'iy intellekt qo'zg'oloni", "Восстание ИИ"), "story": B(
        "Sun'iy intellekt tizimlari inson buyrug'ini rad etdi. Dronlar va robotlar shaharlarni qo'riqlaydi, odamlar ovga aylangan.",
        "Системы искусственного интеллекта перестали подчиняться людям. Дроны и роботы патрулируют города, люди стали добычей.",
    )},
    {"title": B("O'zga sayyoralik sporalar", "Инопланетные споры"), "story": B(
        "Osmondan tushgan sporalar odamlar va hayvonlarni yuqtirdi. Infeksiya g'alati xatti-harakat va tajovuzni keltirib chiqaradi.",
        "Споры, упавшие с неба, заразили людей и животных. Инфекция вызывает странное поведение и агрессию.",
    )},
    {"title": B("Gamma-nurlanish", "Гамма-излучение"), "story": B(
        "Koinotdan kelgan gamma zarbasi atmosferani buzdi. Quyosh nuri xavfli bo'lib qoldi, teri va ko'zlar zarar ko'rmoqda.",
        "Гамма-всплеск из космоса повредил атмосферу. Солнечный свет стал опасен, кожа и глаза страдают.",
    )},
    {"title": B("Ekin vabosi", "Эпидемия растений"), "story": B(
        "Noma'lum zamburug' barcha don ekinlarini yo'q qildi. Non va urug'lik zaxirasi tez tugamoqda.",
        "Неизвестный грибок уничтожил все зерновые. Хлеб и семенные запасы быстро заканчиваются.",
    )},
    {"title": B("Global yong'in", "Глобальный пожар"), "story": B(
        "Qurg'oqchilikdan keyin o'rmonlar yonib ketdi. Tutun osmonni qopladi, havo nafas olish uchun yaroqsiz.",
        "После засухи загорелись леса. Дым закрыл небо, воздух стал непригоден для дыхания.",
    )},
    {"title": B("Tsunami", "Цунами"), "story": B(
        "Zilzila okean tubida tsunami keltirib chiqardi. Ulkan to'lqin qirg'oqdagi hamma narsani supurib tashladi.",
        "Землетрясение на дне океана вызвало цунами. Огромная волна снесла всё на побережье.",
    )},
    {"title": B("Vulqon kuli", "Вулканический пепел"), "story": B(
        "Vulqon kuli aviatsiyani to'xtatdi, quyoshni to'sdi. Shaharlar kul ostida qoldi, suv manbalari ifloslandi.",
        "Вулканический пепел остановил авиацию и закрыл солнце. Города под пеплом, источники воды загрязнены.",
    )},
    {"title": B("Abadiy muzlik virusi", "Вирус из вечной мерзлоты"), "story": B(
        "Permafrost erishi bilan qadimiy virus uyg'ondi. Zamonaviy immunitet unga qarshi kurashmaydi.",
        "Таяние вечной мерзлоты разбудило древний вирус. Современный иммунитет не умеет с ним бороться.",
    )},
    {"title": B("Magnit qutblarining siljishi", "Смещение магнитных полюсов"), "story": B(
        "Yer magnit maydoni siljidi. Kompaslar ishlamaydi, quyosh radiatsiyasi himoyasiz kirib keladi.",
        "Магнитное поле Земли сместилось. Компасы не работают, солнечная радиация проходит без защиты.",
    )},
    {"title": B("Ozon qatlamining yo'qolishi", "Разрушение озонового слоя"), "story": B(
        "Ozon qatlami yupqalashdi. Quyosh nuri terini kuydiradi, tashqarida uzoq yurish mumkin emas.",
        "Озоновый слой истончился. Солнце обжигает кожу, долго находиться снаружи нельзя.",
    )},
    {"title": B("Global qorong'ilik", "Глобальная тьма"), "story": B(
        "Atmosferadagi qalin chang quyoshni to'sdi. Dunyo abadiy alacakaranlikka cho'mdi.",
        "Плотная пыль в атмосфере закрыла солнце. Мир погрузился в вечные сумерки.",
    )},
    {"title": B("Nanotexnologiya avariyasi", "Авария нанотехнологий"), "story": B(
        "Nazoratdan chiqqan nanorobotlar metall va betonni yeb, havoga zahar tarqatdi.",
        "Вышедшие из-под контроля нанороботы поедают металл и бетон, отравляя воздух.",
    )},
    {"title": B("Mutant hasharotlar", "Мутировавшие насекомые"), "story": B(
        "Mutatsiyaga uchragan hasharotlar zaharli tishlash bilan odamlarga hujum qilmoqda.",
        "Мутировавшие насекомые нападают на людей ядовитыми укусами.",
    )},
    {"title": B("Zaharli tuman", "Ядовитый туман"), "story": B(
        "Sanoat halokatidan keyin og'ir zaharli tuman pastliklarni qopladi. Ko'rinish yo'q, nafas olish xavfli.",
        "После промышленной аварии тяжёлый ядовитый туман заполнил низины. Видимости нет, дышать опасно.",
    )},
    {"title": B("Suv osti vulqoni", "Подводный вулкан"), "story": B(
        "Okean ostidagi vulqon otilishi suvni isitdi va zaharli gazlarni chiqardi. Baliqlar qirilib, suv iflos.",
        "Подводный вулкан нагрел воду и выбросил ядовитые газы. Рыба погибла, вода отравлена.",
    )},
    {"title": B("Qum bo'roni", "Песчаная буря"), "story": B(
        "Cho'llardan ko'tarilgan qum bo'roni shaharlarni ko'mdi. Havo to'la chang, ko'chalar yo'q.",
        "Песчаная буря из пустынь засыпала города. Воздух полон пыли, улиц больше не видно.",
    )},
    {"title": B("Qizil yomg'ir", "Красный дождь"), "story": B(
        "Osmondan qizil suv yog'di. Uning tarkibida noma'lum zahar bor, ekin va suv manbalarini iflos qildi.",
        "С неба пошёл красный дождь. В нём неизвестный яд, он отравил посевы и воду.",
    )},
    {"title": B("Uyqu kasalligi", "Сонная болезнь"), "story": B(
        "Noma'lum kasallik odamlarni uyquga cho'mdirib, keyin uyg'onmasligiga olib keladi.",
        "Неизвестная болезнь погружает людей в сон, из которого они не просыпаются.",
    )},
    {"title": B("Xotira virusi", "Вирус потери памяти"), "story": B(
        "Virus odamlarning xotirasini o'chiradi. Ular o'z oilasini ham tanimaydi.",
        "Вирус стирает память. Люди не узнают даже свою семью.",
    )},
    {"title": B("Jim o'lim", "Тихая смерть"), "story": B(
        "Shahar ustida tarqalgan tovush odamlarni bir zumda hushsiz qoldirdi. Manba noma'lum.",
        "Звук, распространившийся над городом, мгновенно лишил людей сознания. Источник неизвестен.",
    )},
    {"title": B("Abadiy qish", "Вечная зима"), "story": B(
        "Quyosh chang bilan to'sildi, qor hech qachon erimaydi. Issiqlik uchun kurash boshlandi.",
        "Солнце закрыто пылью, снег никогда не растает. Началась борьба за тепло.",
    )},
    {"title": B("Global ocharchilik", "Глобальный голод"), "story": B(
        "Ekinlar nobud, transport to'xtadi. Oziq-ovqat eng qimmat resursga aylandi.",
        "Урожай погиб, транспорт остановился. Еда стала самым дорогим ресурсом.",
    )},
    {"title": B("Suv zaharlanishi", "Отравление воды"), "story": B(
        "Barcha yirik suv manbalariga zaharli modda tushdi. Bir stakan suv o'limga olib keladi.",
        "В крупные источники воды попало ядовитое вещество. Один стакан воды может убить.",
    )},
    {"title": B("Radiatsiya sizib chiqishi", "Утечка радиации"), "story": B(
        "Bir nechta reaktor bir vaqtda avariyaga uchradi. Shamol radioaktiv changni shaharlarga tarqatdi.",
        "Несколько реакторов аварийно разгерметизировались одновременно. Ветер разнёс радиоактивную пыль по городам.",
    )},
    {"title": B("Dronlar to'dasi", "Рой дронов"), "story": B(
        "Nazoratdan chiqqan jangovar dronlar shaharlarni qamal qildi. Ular harakatni va issiqlikni kuzatadi.",
        "Вышедшие из-под контроля боевые дроны окружили города. Они отслеживают движение и тепло.",
    )},
    {"title": B("Super quyosh chaqnashi", "Супервспышка Солнца"), "story": B(
        "Quyoshdan kelgan zarba hamma narsani yo'q qilishi mumkin. Elektr tarmoqlari kuyib, sun'iy yo'ldoshlar ishlamaydi.",
        "Удар от Солнца может уничтожить всё. Электросети сгорели, спутники не работают.",
    )},
    {"title": B("Oq bo'ron", "Белая буря"), "story": B(
        "Qor bo'roni ko'rinishni yo'q qildi, harorat keskin tushdi. Uydan chiqqan odam yo'lni topa olmaydi.",
        "Снежная буря уничтожила видимость, температура резко упала. Вышедший из дома человек не найдёт дорогу.",
    )},
    {"title": B("Mutant kalamushlar", "Мутировавшие крысы"), "story": B(
        "Katta va tajovuzkor kalamushlar oziq-ovqat omborlariga hujum qilmoqda. Ular kasallik tarqatadi.",
        "Крупные агрессивные крысы нападают на склады еды. Они разносят болезни.",
    )},
    {"title": B("Kislotali yomg'ir", "Кислотный дождь"), "story": B(
        "Yomg'ir kislotaga aylandi. U binolarni yemiradi, terini kuydiradi, suvni iflos qiladi.",
        "Дождь превратился в кислоту. Он разъедает здания, обжигает кожу и отравляет воду.",
    )},
    {"title": B("Qora quyosh", "Чёрное солнце"), "story": B(
        "Quyosh qorayib, nuri so'ndi. Dunyo sovuq va qorong'ilikka cho'mdi.",
        "Солнце потемнело, его свет погас. Мир погрузился в холод и тьму.",
    )},
    {"title": B("Noma'lum signal", "Неизвестный сигнал"), "story": B(
        "Butun dunyo bo'ylab radio orqali noma'lum signal eshitildi. Undan keyin odamlar g'alati tushlar ko'ra boshladi.",
        "По всему миру по радио прозвучал неизвестный сигнал. После него люди начали видеть странные сны.",
    )},
    {"title": B("Oxirgi soat", "Последний час"), "story": B(
        "Barcha soatlar bir vaqtda to'xtadi. Osmon qizarib, yer titray boshladi. Hech kim nima bo'layotganini bilmaydi.",
        "Все часы остановились одновременно. Небо покраснело, земля задрожала. Никто не знает, что происходит.",
    )},
]

# ---------------------------------------------------------------- BUNKERLAR

BUNKER_TYPES = [
    {"name": B("Eski harbiy bunker", "Старый военный бункер"), "desc": B(
        "Tog' yonidagi sovet davridan qolgan beton bunker. Eshiklari po'lat, ichida zanglagan generator bor.",
        "Бетонный бункер советских времён у подножия горы. Стальные двери, внутри ржавый генератор.",
    )},
    {"name": B("Tog' ichidagi boshpana", "Убежище в горе"), "desc": B(
        "Tog' bag'ridagi tabiiy g'or kengaytirilib, boshpanaga aylantirilgan. Ichkarida sovuq va nam.",
        "Природная пещера в горе расширена и превращена в убежище. Внутри холодно и сыро.",
    )},
    {"name": B("Tashlandiq metro bekati", "Заброшенная станция метро"), "desc": B(
        "Shahar ostidagi eski metro bekati. Perronlar bo'sh, tunnellar qorong'i, ba'zi eshiklar qulagan.",
        "Старая станция метро под городом. Платформы пусты, туннели тёмные, некоторые двери обрушены.",
    )},
    {"name": B("Kon shaxtasi", "Шахта"), "desc": B(
        "Chuqur kon ostidagi boshpana. Lift ishlamaydi, pastga faqat zinapoya orqali tushiladi.",
        "Убежище в глубине шахты. Лифт не работает, спускаться можно только по лестнице.",
    )},
    {"name": B("Yirik bino yerto'lasi", "Подвал большого здания"), "desc": B(
        "Osmono'par binoning yerto'lasidagi mustahkam xona. Beton devorlar va katta ombor bor.",
        "Крепкое помещение в подвале небоскрёба. Бетонные стены и большой склад.",
    )},
    {"name": B("Ilmiy laboratoriya", "Научная лаборатория"), "desc": B(
        "Sobiq ilmiy markaz ostidagi boshpana. Ichida laboratoriya jihozlari va muhrlangan xonalar bor.",
        "Убежище под бывшим научным центром. Внутри лабораторное оборудование и запечатанные комнаты.",
    )},
    {"name": B("Suv osti bunkeri", "Подводный бункер"), "desc": B(
        "Dengiz bo'yidagi suv osti inshooti. Eshiklar germetik, lekin namlik yuqori.",
        "Подводное сооружение у моря. Двери герметичны, но влажность высокая.",
    )},
    {"name": B("Cho'l qal'asi", "Крепость в пустыне"), "desc": B(
        "Cho'l o'rtasidagi qadimiy qal'a. Devorlari qalin, ichida quduq va sovuq ombor bor.",
        "Древняя крепость посреди пустыни. Толстые стены, внутри колодец и холодный склад.",
    )},
    {"name": B("Masjid yerto'lasi", "Подвал мечети"), "desc": B(
        "Qishloq masjidi ostidagi keng yerto'la. Gilamlar, kitoblar va suv zaxirasi bor.",
        "Просторный подвал под сельской мечетью. Ковры, книги и запасы воды.",
    )},
    {"name": B("Zamonaviy xususiy bunker", "Современный частный бункер"), "desc": B(
        "Boy oila qurgan zamonaviy bunker. Avtomatik eshiklar va quyosh panellari bor.",
        "Современный бункер, построенный богатой семьёй. Автоматические двери и солнечные панели.",
    )},
    {"name": B("Sobiq sovet bunkeri", "Бывший советский бункер"), "desc": B(
        "Sovet davridagi maxfiy bunker. Xaritalar eskirgan, ba'zi xonalar muhrlangan.",
        "Секретный бункер советских времён. Карты устарели, некоторые комнаты запечатаны.",
    )},
    {"name": B("G'or bazasi", "База в пещере"), "desc": B(
        "Katta g'or ichida qurilgan harbiy baza. Tomidan suv tomadi, lekin mustahkam.",
        "Военная база, построенная в большой пещере. С потолка капает вода, но стены крепкие.",
    )},
    {"name": B("Kema yuk bo'limi", "Грузовой отсек корабля"), "desc": B(
        "Quruqlikka chiqib qolgan katta kemaning yuk bo'limi. Eshiklar zanglagan, ichida kema zaxiralari bor.",
        "Грузовой отсек большого корабля, выброшенного на берег. Двери ржавые, внутри корабельные запасы.",
    )},
    {"name": B("Kurort yerto'lasi", "Подвал курорта"), "desc": B(
        "Tog' kurortining yerto'lasi. Issiq suv tizimi ishlamaydi, lekin xonalar keng.",
        "Подвал горного курорта. Горячая вода не работает, но комнаты просторные.",
    )},
    {"name": B("Kasalxona ostidagi boshpana", "Убежище под больницей"), "desc": B(
        "Kasalxona ostidagi tibbiy boshpana. Ko'chalar, dori zaxirasi va generator bor.",
        "Медицинское убежище под больницей. Койки, запас лекарств и генератор.",
    )},
    {"name": B("Bank seyfi", "Банковское хранилище"), "desc": B(
        "Bankning yer osti seyfi. Eshiklar juda mustahkam, ichida qimmatbaho narsalar va kam oziq-ovqat bor.",
        "Подземное хранилище банка. Двери очень крепкие, внутри ценности и мало еды.",
    )},
    {"name": B("Aeroport ostidagi tunnel", "Туннель под аэропортом"), "desc": B(
        "Aeroport ostidagi xizmat tunnellari. Katta yo'laklar, lekin chiqishlar yopilgan.",
        "Служебные туннели под аэропортом. Большие коридоры, но выходы закрыты.",
    )},
    {"name": B("Kutubxona yerto'lasi", "Подвал библиотеки"), "desc": B(
        "Eski kutubxona ostidagi boshpana. Minglab kitob va chang bosgan javonlar bor.",
        "Убежище под старой библиотекой. Тысячи книг и покрытые пылью полки.",
    )},
    {"name": B("Muzey ombori", "Музейный склад"), "desc": B(
        "Muzeyning yer osti ombori. Qadimiy buyumlar, sovuq beton va yopiq eshiklar.",
        "Подземный склад музея. Древние предметы, холодный бетон и закрытые двери.",
    )},
    {"name": B("Issiqxona bunkeri", "Бункер-теплица"), "desc": B(
        "Yer ostida qurilgan issiqxona. O'simliklar uchun lampalar, suv va urug'lar bor.",
        "Теплица, построенная под землёй. Лампы для растений, вода и семена.",
    )},
    {"name": B("Traktor zavodi", "Тракторный завод"), "desc": B(
        "Zavod ostidagi ishlab chiqarish bunkeri. Asboblar va ehtiyot qismlar ko'p.",
        "Производственный бункер под заводом. Много инструментов и запчастей.",
    )},
    {"name": B("Kemasozlik zavodi", "Судостроительный завод"), "desc": B(
        "Kemasozlik zavodining yer osti sexi. Katta stanoklar va temir zaxirasi bor.",
        "Подземный цех судостроительного завода. Большие станки и запасы металла.",
    )},
    {"name": B("Suv inshooti", "Водозаборное сооружение"), "desc": B(
        "Shahar suv inshooti ostidagi boshpana. Nasoslar ishlamaydi, lekin suv quvurlari bor.",
        "Убежище под городским водозабором. Насосы не работают, но трубы с водой есть.",
    )},
    {"name": B("Tog' observatoriyasi", "Горная обсерватория"), "desc": B(
        "Tog'dagi observatoriya ostidagi xona. Teleskoplar va aloqa uskunalari bor.",
        "Помещение под горной обсерваторией. Телескопы и оборудование связи.",
    )},
    {"name": B("Radio minorasi ostidagi xona", "Помещение под радиомачтой"), "desc": B(
        "Katta radio minorasi ostidagi texnik xona. Antennalar va generator bor.",
        "Техническое помещение под большой радиомачтой. Антенны и генератор.",
    )},
    {"name": B("Chegara posti", "Пограничный пост"), "desc": B(
        "Tog'dagi eski chegara posti. Qo'riqxona, qurol ombori va kichik kasalxona bor.",
        "Старый пограничный пост в горах. Казарма, оружейный склад и маленький медпункт.",
    )},
    {"name": B("Qamoqxona yerto'lasi", "Подвал тюрьмы"), "desc": B(
        "Eski qamoqxona ostidagi boshpana. Kamerlar mustahkam, lekin derazalar yo'q.",
        "Убежище под старой тюрьмой. Камеры крепкие, но окон нет.",
    )},
    {"name": B("Maktab ostidagi sport zali", "Спортзал под школой"), "desc": B(
        "Maktab yerto'lasidagi sport zali. Katta maydon, suv va oziq-ovqat zaxirasi.",
        "Спортзал в подвале школы. Большая площадка, вода и запасы еды.",
    )},
    {"name": B("Universitet laboratoriyasi", "Университетская лаборатория"), "desc": B(
        "Universitet ostidagi ilmiy laboratoriya. Kimyoviy moddalar va kitoblar bor.",
        "Научная лаборатория под университетом. Химические вещества и книги.",
    )},
    {"name": B("Sport saroyi yerto'lasi", "Подвал дворца спорта"), "desc": B(
        "Sport saroyi ostidagi katta xona. Trenajyorlar va oziq-ovqat ombori.",
        "Большое помещение под дворцом спорта. Тренажёры и склад еды.",
    )},
    {"name": B("Savdo markazi ombori", "Склад торгового центра"), "desc": B(
        "Savdo markazining yer osti ombori. Kiyim, oziq-ovqat va generator bor.",
        "Подземный склад торгового центра. Одежда, еда и генератор.",
    )},
    {"name": B("Mehmonxona podvali", "Подвал гостиницы"), "desc": B(
        "Katta mehmonxonaning podvali. Ko'p xona, lekin suv zaxirasi kam.",
        "Подвал большой гостиницы. Много комнат, но мало воды.",
    )},
    {"name": B("Restoran yerto'lasi", "Подвал ресторана"), "desc": B(
        "Restoran ostidagi oshxona va ombor. Konservalar va gaz plitasi bor.",
        "Кухня и склад под рестораном. Консервы и газовая плита.",
    )},
    {"name": B("Non zavodi ombori", "Склад хлебозавода"), "desc": B(
        "Non zavodining un ombori. Un, suv va katta pechlar bor.",
        "Мучной склад хлебозавода. Мука, вода и большие печи.",
    )},
    {"name": B("Sovutgich kamera", "Холодильная камера"), "desc": B(
        "Katta sovutgich kamera. Harorat past, oziq-ovqat uzoq saqlanadi.",
        "Большая холодильная камера. Низкая температура, еда хранится долго.",
    )},
    {"name": B("Yer osti garaji", "Подземный гараж"), "desc": B(
        "Ko'p qavatli yer osti garaji. Mashinalar, beton va yopiq yo'laklar.",
        "Многоэтажный подземный гараж. Машины, бетон и закрытые проходы.",
    )},
    {"name": B("Transport tuneli", "Транспортный туннель"), "desc": B(
        "Shahar ostidagi transport tuneli. Eshiklar yo'q, lekin yashirinish oson.",
        "Транспортный туннель под городом. Дверей нет, но спрятаться легко.",
    )},
    {"name": B("Kanal kollektori", "Коллектор канализации"), "desc": B(
        "Katta suv kanali kollektori. Nam va hidli, lekin tashqaridan yashirin.",
        "Большой коллектор канализации. Сыро и пахнет, но снаружи незаметно.",
    )},
    {"name": B("Tog' g'ori", "Горная пещера"), "desc": B(
        "Tabiiy g'or, ichida suv tomchilari va qorong'ilik. Kirish qismi tor.",
        "Природная пещера с капелью и темнотой. Вход узкий.",
    )},
    {"name": B("Quduq ostidagi g'or", "Пещера под колодцем"), "desc": B(
        "Quduq orqali kiriladigan yer osti g'ori. Suv va sirli yo'laklar bor.",
        "Подземная пещера, вход через колодец. Вода и таинственные проходы.",
    )},
    {"name": B("Eski cherkov yerto'lasi", "Подвал старой церкви"), "desc": B(
        "Cherkov ostidagi tosh yerto'la. Qadimiy devorlar va shamlar.",
        "Каменный подвал под старой церковью. Древние стены и свечи.",
    )},
    {"name": B("Qal'a devori ichidagi xona", "Комната в стене крепости"), "desc": B(
        "Qadimiy qal'a devori ichidagi maxfiy xona. Tor, lekin mustahkam.",
        "Тайная комната внутри стены древней крепости. Тесно, но надёжно.",
    )},
    {"name": B("Yer osti issiqxonasi", "Подземная теплица"), "desc": B(
        "Yer ostida quyosh lampalari bilan ishlaydigan issiqxona. Ko'kat va sabzavot yetishtiriladi.",
        "Подземная теплица с солнечными лампами. Здесь выращивают зелень и овощи.",
    )},
    {"name": B("Razvedka punkti", "Разведывательный пункт"), "desc": B(
        "Tog'dagi yashirin razvedka punkti. Aloqa, xaritalar va qurol ombori.",
        "Скрытый разведпункт в горах. Связь, карты и оружейный склад.",
    )},
    {"name": B("Shimoliy stansiya", "Северная станция"), "desc": B(
        "Qutb yaqinidagi ilmiy stansiya. Issiqlik izolyatsiyasi yaxshi, lekin oziq-ovqat kam.",
        "Научная станция у полюса. Хорошая изоляция, но мало еды.",
    )},
    {"name": B("Arktik baza", "Арктическая база"), "desc": B(
        "Muzlar orasidagi harbiy baza. Kuchli shamol, lekin mustahkam devorlar.",
        "Военная база среди льдов. Сильный ветер, но крепкие стены.",
    )},
    {"name": B("Cho'l qudug'i yonidagi boshpana", "Убежище у колодца в пустыне"), "desc": B(
        "Cho'ldagi quduq yonida qurilgan kichik boshpana. Suv bor, lekin issiq.",
        "Маленькое убежище у колодца в пустыне. Вода есть, но очень жарко.",
    )},
    {"name": B("O'rmon ovchilar uyi", "Лесной охотничий дом"), "desc": B(
        "O'rmon chuquridagi ovchilar uyi. Yog'och devorlar, qurol va tuzoqlar.",
        "Охотничий дом в глубине леса. Деревянные стены, оружие и ловушки.",
    )},
    {"name": B("Baliqchilar ombori", "Склад рыбаков"), "desc": B(
        "Ko'l bo'yidagi baliqchilar ombori. Qayiqlar, to'rlar va konservalar.",
        "Склад рыбаков у озера. Лодки, сети и консервы.",
    )},
    {"name": B("Tog' tibbiyot punkti", "Горный медпункт"), "desc": B(
        "Tog'dagi kichik tibbiyot punkti. Dori, karavot va generator bor.",
        "Маленький горный медпункт. Лекарства, койки и генератор.",
    )},
]

BUNKER_AREAS = [
    B("45 kv.m", "45 кв.м"), B("70 kv.m", "70 кв.м"), B("90 kv.m", "90 кв.м"),
    B("120 kv.m", "120 кв.м"), B("180 kv.m", "180 кв.м"), B("250 kv.m", "250 кв.м"),
    B("350 kv.m", "350 кв.м"), B("500 kv.m", "500 кв.м"),
]

BUNKER_ROOMS = [
    B("Yotoqxona", "Спальня"), B("Oshxona", "Кухня"), B("Ombor", "Склад"),
    B("Kutubxona", "Библиотека"), B("Ustaxona", "Мастерская"),
    B("Shifoxona xonasi", "Медицинская комната"), B("Issiqxona", "Теплица"),
    B("Hammom", "Ванная"), B("Laboratoriya", "Лаборатория"),
    B("Radio xonasi", "Радиорубка"), B("Sport zali", "Спортзал"),
    B("Bolalar xonasi", "Детская комната"),
]

BUNKER_FOOD = [
    B("Oziq-ovqat zaxirasi 2 yilga yetadi", "Запасов еды хватит на 2 года"),
    B("Oziq-ovqat zaxirasi 1 yilga yetadi", "Запасов еды хватит на 1 год"),
    B("Oziq-ovqat zaxirasi 8 oyga yetadi", "Запасов еды хватит на 8 месяцев"),
    B("Oziq-ovqat zaxirasi 6 oyga yetadi", "Запасов еды хватит на 6 месяцев"),
    B("Oziq-ovqat zaxirasi 3 oyga yetadi", "Запасов еды хватит на 3 месяца"),
    B("Oziq-ovqat zaxirasi 1 oyga yetadi", "Запасов еды хватит на 1 месяц"),
    B("Konservalar ko'p, ammo yangi oziq-ovqat yo'q", "Много консервов, но нет свежей еды"),
]

BUNKER_WATER = [
    B("Toza suv quduqi bor", "Есть колодец с чистой водой"),
    B("Suv filtri ishlaydi", "Фильтр воды работает"),
    B("Suv filtri buzilgan, zaxira suv 2 oyga yetadi", "Фильтр сломан, запас воды на 2 месяца"),
    B("Yomg'ir suvini yig'ish tizimi bor", "Есть система сбора дождевой воды"),
    B("Suv juda kam, qat'iy tejash kerak", "Воды очень мало, нужна жёсткая экономия"),
    B("Issiq suv yo'q, sovuq suv yetarli", "Горячей воды нет, холодной достаточно"),
]

BUNKER_POWER = [
    B("Elektr generatori bor, yoqilg'i 2 yilga yetadi", "Есть генератор, топлива на 2 года"),
    B("Quyosh panellari ishlaydi", "Солнечные панели работают"),
    B("Generator bor, yoqilg'i 3 oyga yetadi", "Есть генератор, топлива на 3 месяца"),
    B("Elektr yo'q, sham va fonarlar bor", "Электричества нет, есть свечи и фонари"),
    B("Akkumulyator zaxirasi 1 oyga yetadi", "Запаса аккумуляторов хватит на месяц"),
    B("Shamollatish tizimi quvvatga bog'liq, lekin quvvat cheklangan", "Вентиляция зависит от энергии, но её мало"),
]

BUNKER_AIR = [
    B("Yaxshi shamollatish tizimi bor", "Хорошая система вентиляции"),
    B("Havo filtri ishlaydi", "Воздушный фильтр работает"),
    B("Havo filtri eskirgan, almashtirish kerak", "Воздушный фильтр изношен, нужна замена"),
    B("Tashqi havo bilan aloqa bor, lekin filtr yo'q", "Есть связь с внешним воздухом, но без фильтра"),
    B("Aloqa uskunalari ishlamaydi", "Оборудование связи не работает"),
    B("Qisqa to'lqinli radio ishlaydi", "Коротковолновое радио работает"),
]

BUNKER_DEFENSE = [
    B("Mustahkam po'lat eshik", "Крепкая стальная дверь"),
    B("Kirish qismi mina bilan qo'riqlanadi", "Вход охраняется минами"),
    B("Faqat bitta yashirin chiqish yo'li bor", "Есть только один тайный выход"),
    B("Derazalar yo'q, eshiklar mustahkam", "Окон нет, двери крепкие"),
    B("Bunker xaritasi bor, lekin kirish qismi qulagan", "Есть карта бункера, но вход обрушен"),
    B("Atrofda qo'riqchi minorasi bor", "Рядом есть сторожевая башня"),
]

BUNKER_EXTRAS = [
    B("Dori zaxirasi kam", "Мало запасов лекарств"),
    B("Kutubxona va ustaxona bor", "Есть библиотека и мастерская"),
    B("Issiqxona bor", "Есть теплица"),
    B("Uy hayvonlari uchun joy bor", "Есть место для домашних животных"),
    B("Hammom ishlamaydi", "Ванная не работает"),
    B("Kanalizatsiya tizimi qisman ishlaydi", "Канализация работает частично"),
    B("Eski radio va antennalar bor", "Есть старое радио и антенны"),
    B("Stol o'yinlari va kitoblar ko'p", "Много настольных игр и книг"),
    B("Kir yuvish mashinasi ishlamaydi", "Стиральная машина не работает"),
    B("Kichik tibbiyot xonasi bor", "Есть маленький медицинский кабинет"),
]

BUNKER_LABELS = {
    "area": B("Maydoni", "Площадь"),
    "rooms": B("Xonalar", "Комнаты"),
    "food": B("Oziq-ovqat", "Еда"),
    "water": B("Suv", "Вода"),
    "power": B("Energiya", "Энергия"),
    "air": B("Havo va aloqa", "Воздух и связь"),
    "defense": B("Xavfsizlik", "Безопасность"),
    "extra": B("Qo'shimcha", "Дополнительно"),
}

CARD_FIELD_KEYS = [
    "profession",
    "age_gender",
    "experience",
    "health",
    "skill",
    "hobby",
    "phobia",
    "item",
    "character",
    "fact",
]

CARD_LABELS = {
    "profession": B("Kasb", "Профессия"),
    "age_gender": B("Yosh va jins", "Возраст и пол"),
    "experience": B("Tajriba", "Опыт"),
    "health": B("Salomatlik", "Здоровье"),
    "skill": B("Ko'nikma", "Навык"),
    "hobby": B("Hobbi", "Хобби"),
    "phobia": B("Fobiya", "Фобия"),
    "item": B("Buyum", "Предмет"),
    "character": B("Xarakter", "Характер"),
    "fact": B("Qo'shimcha fakt", "Дополнительный факт"),
}


def _ru_years(n: int) -> str:
    if n % 10 == 1 and n % 100 != 11:
        return f"{n} год"
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return f"{n} года"
    return f"{n} лет"


def make_card(profession=None):
    age = random.randint(18, 75)
    gender = random.choice([
        B("erkak", "мужчина"),
        B("ayol", "женщина"),
    ])
    gender_uz, gender_ru = gender
    experience_years = random.randint(0, max(0, age - 18))

    if age >= 60 and random.random() < 0.3:
        experience = B("Nafaqadagi mutaxassis", "Специалист на пенсии")
    elif experience_years == 0:
        experience = B("Yangi boshlovchi", "Новичок")
    elif experience_years >= 30:
        experience = B("O'z sohasining ustasi", "Мастер своего дела")
    else:
        experience = B(
            f"{experience_years} yillik tajriba",
            f"Опыт: {_ru_years(experience_years)}",
        )

    return {
        "profession": profession or random.choice(PROFESSIONS),
        "age_gender": B(
            f"{age} yosh, {gender_uz}",
            f"{_ru_years(age)}, {gender_ru}",
        ),
        "experience": experience,
        "health": random.choice(HEALTH),
        "skill": random.choice(SKILLS),
        "hobby": random.choice(HOBBIES),
        "phobia": random.choice(PHOBIAS),
        "item": random.choice(ITEMS),
        "character": random.choice(CHARACTERS),
        "fact": random.choice(FACTS),
    }


def card_key(card):
    return tuple(value[0] if isinstance(value, tuple) else value for value in card.values())


def build_deck(size: int = 120):
    """Kamida `size` ta takrorlanmaydigan karta yaratadi."""
    deck = []
    seen = set()
    professions = PROFESSIONS[:]
    random.shuffle(professions)
    attempts = 0

    while len(deck) < size and attempts < size * 80:
        card = make_card(professions[len(deck) % len(professions)])
        key = card_key(card)
        attempts += 1
        if key in seen:
            continue
        seen.add(key)
        deck.append(card)

    return deck


def make_bunker():
    chosen = random.choice(BUNKER_TYPES)
    return {
        "name": chosen["name"],
        "desc": chosen["desc"],
        "area": random.choice(BUNKER_AREAS),
        "rooms": random.sample(BUNKER_ROOMS, k=random.randint(2, 4)),
        "food": random.choice(BUNKER_FOOD),
        "water": random.choice(BUNKER_WATER),
        "power": random.choice(BUNKER_POWER),
        "air": random.choice(BUNKER_AIR),
        "defense": random.choice(BUNKER_DEFENSE),
        "extra": random.choice(BUNKER_EXTRAS),
    }


def bunker_rows(bunker, lang="uz"):
    return [
        (tr(BUNKER_LABELS["area"], lang), tr(bunker["area"], lang)),
        (tr(BUNKER_LABELS["rooms"], lang), ", ".join(tr(r, lang) for r in bunker["rooms"])),
        (tr(BUNKER_LABELS["food"], lang), tr(bunker["food"], lang)),
        (tr(BUNKER_LABELS["water"], lang), tr(bunker["water"], lang)),
        (tr(BUNKER_LABELS["power"], lang), tr(bunker["power"], lang)),
        (tr(BUNKER_LABELS["air"], lang), tr(bunker["air"], lang)),
        (tr(BUNKER_LABELS["defense"], lang), tr(bunker["defense"], lang)),
        (tr(BUNKER_LABELS["extra"], lang), tr(bunker["extra"], lang)),
    ]



