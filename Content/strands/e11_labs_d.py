"""E11-X05: the messages of a backup app in five languages."""
from authoring import lab
from strands.e05_harness import HARNESS

CATALOG = r'''
"""The texts of the backup app. Translators own this file. Do not change it.

A text is a plain string, or a dictionary with one string for each plural form of its language.
Words in braces are filled in by the program. "late" is new and not translated everywhere yet.
"""

TEXTS = {
    "en": {
        "copied": {"one": "{count} file copied", "other": "{count} files copied"},
        "missing": "{name} is missing",
        "progress": "{count} of {total}: {name}",
        "space": "{size} GB free",
        "late": {"one": "Last backup {count} day ago", "other": "Last backup {count} days ago"},
    },
    "de": {
        "copied": {"one": "{count} Datei kopiert", "other": "{count} Dateien kopiert"},
        "missing": "{name} fehlt",
        "progress": "{count} von {total}: {name}",
        "space": "{size} GB frei",
        "late": {"one": "Letzte Sicherung vor {count} Tag", "other": "Letzte Sicherung vor {count} Tagen"},
    },
    "pl": {
        "copied": {"one": "Skopiowano {count} plik", "few": "Skopiowano {count} pliki", "many": "Skopiowano {count} plików"},
        "missing": "Brak pliku {name}",
        "progress": "{count} z {total}: {name}",
        "space": "Wolne: {size} GB",
    },
    "ar": {
        "copied": {"zero": "لم يُنسخ أي ملف", "one": "نُسخ ملف واحد", "two": "نُسخ ملفان", "few": "نُسخت {count} ملفات",
                   "many": "نُسخ {count} ملفًا", "other": "نُسخ {count} ملف"},
        "missing": "الملف {name} مفقود",
        "progress": "{count} من {total}: {name}",
        "space": "المساحة المتاحة: {size} غيغابايت",
    },
    "ja": {
        "copied": {"other": "{count} 個のファイルをコピーしました"},
        "missing": "{name} がありません",
        "progress": "{total} 個中 {count} 個目: {name}",
        "space": "空き容量 {size} GB",
    },
}

# digits 0 to 9, sign between groups of three digits, decimal sign, digits needed before the first group sign is used
NUMBERS = {
    "en": ("0123456789", ",", ".", 4),
    "de": ("0123456789", ".", ",", 4),
    "pl": ("0123456789", "\u00a0", ",", 5),          # a space at which a line cannot break. 1234 but 12 345
    "ar": ("٠١٢٣٤٥٦٧٨٩", "\u066c", "\u066b", 4),
    "ja": ("0123456789", ",", ".", 4),
}
'''

TEXT_DOC = r'''
"""Messages in the language of the person who reads them. The texts and the signs for numbers stand in catalog.py.

plural(language, n)
    The name of the plural form for a whole number n >= 0:
        en, de   one: n is 1                                              other: the rest
        ja       other: always
        pl       one: n is 1
                 few: the last digit is 2, 3 or 4, but the last two digits are not 12, 13 or 14
                 many: the rest
        ar       zero: 0   one: 1   two: 2
                 few: the last two digits are 03 to 10   many: the last two digits are 11 to 99   other: the rest

number(language, value)
    A whole number without decimals, a float with exactly one decimal, rounded as f"{value:.1f}" does.
    Digits, group sign and decimal sign come from NUMBERS. A minus sign "-" stands in front.

message(locale, key, **values)
    1. A locale is a language, or a language with a region: "pl", "pl-PL". The text is searched in TEXTS under
       the locale, then under its language, then under "en". If no language has the key, the result is "[key]".
    2. If the text has plural forms, `count` decides which one is used.
       The rule is the one of the language in which the *text* is written. The same holds for all numbers in it.
    3. Each word in braces is replaced by the value with this name, once. Numbers go through number().
       Texts from people go in unchanged, also if they contain braces themselves.
       In an Arabic text each of them is put between "\u2068" and "\u2069". These invisible signs keep a Latin
       file name from mixing up the order of the line.
    4. If a value is missing, KeyError is raised.

shorten(text, width)
    At most `width` letters, for a narrow window. A letter is a character together with all combining marks
    that follow it (unicodedata.combining(c) is not 0). A text that fits is returned unchanged. Otherwise the
    result is the first width - 1 letters, without spaces at their end, and then "…". The width is at least 1.
"""
'''

TEXT_OLD = TEXT_DOC + r'''from catalog import TEXTS


def message(locale, key, **values):
    text = TEXTS["en"][key]
    if isinstance(text, dict):
        text = text["one"] if values["count"] <= 1 else text["other"]
    for name, value in values.items():
        text = text.replace("{" + name + "}", str(value))
    return text


def shorten(text, width):
    return text[:width - 1] + "…"
'''

TEXT_SOL = TEXT_DOC + r'''import re
import unicodedata

from catalog import NUMBERS, TEXTS

RIGHT_TO_LEFT = {"ar"}


def plural(language, n):
    if language == "ja":
        return "other"
    if language == "pl":
        if n == 1:
            return "one"
        return "few" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else "many"
    if language == "ar":
        if n <= 2:
            return ("zero", "one", "two")[n]
        return "few" if 3 <= n % 100 <= 10 else "many" if n % 100 >= 11 else "other"
    return "one" if n == 1 else "other"


def number(language, value):
    digits, group, decimal, first_group_at = NUMBERS[language]
    plain = f"{value:.1f}" if isinstance(value, float) else str(value)
    sign = "-" if plain.startswith("-") else ""
    whole, _dot, rest = plain.lstrip("-").partition(".")
    if len(whole) >= first_group_at:
        whole = f"{int(whole):,}".replace(",", group)
    result = sign + whole + (decimal + rest if rest else "")
    return "".join(digits[int(c)] if c in "0123456789" else c for c in result)


def find(locale, key):
    """The language in which the key has a text, and this text."""
    for language in (locale, locale.split("-")[0], "en"):
        if key in TEXTS.get(language, {}):
            return language, TEXTS[language][key]
    return None, None


def message(locale, key, **values):
    language, text = find(locale, key)
    if text is None:
        return f"[{key}]"
    if isinstance(text, dict):
        text = text[plural(language, values["count"])]

    def fill(match):
        value = values[match[1]]
        if not isinstance(value, str):
            return number(language, value)
        return f"\u2068{value}\u2069" if language in RIGHT_TO_LEFT else value

    return re.sub(r"\{(\w+)\}", fill, text)         # one walk through the text, so inserted braces are not read again


def shorten(text, width):
    starts = [i for i, c in enumerate(text) if i == 0 or not unicodedata.combining(c)]
    if len(starts) <= width:
        return text
    return text[:starts[width - 1]].rstrip(" ") + "…"
'''

lab(
    id="E11-X05", slot="unassisted", title="0 file copied", family="e11-five-languages", skill="localized-text", minutes=70,
    objective="Fill in messages for five languages with the right plural form, number signs and fallback, and shorten names without breaking letters.",
    ticket="""
    A backup app was written for English and is now used in Germany, Poland, Egypt and Japan. The translators have delivered `catalog.py`. The program still shows English everywhere, and not even that is right: after a run without new files it says *0 file copied*.

    More problems are waiting. Polish has three forms for whole numbers and Arabic has six. A German reads 1.234 as one thousand two hundred and thirty-four. One text is not translated yet. A file is called `{total}.txt`, and the name was changed on the screen. In a narrow window the name `Résumé` lost an accent, because the accent was a character of its own.

    The complete contract stands at the top of `texts.py`. Write the four functions. You do not need to know the languages. That is the normal case at work: you follow the rule, and somebody who speaks the language checks the result.
    """,
    files={"texts.py": TEXT_OLD, "catalog.py": CATALOG}, editable=["texts.py"],
    visible=HARNESS + r'''
texts = use("texts")

@case("English and German plural forms")
def _():
    for locale, n, want in (("en", 0, "0 files copied"), ("en", 1, "1 file copied"), ("de", 1, "1 Datei kopiert"), ("de", 1234, "1.234 Dateien kopiert")):
        got = texts.message(locale, "copied", count=n)
        if got != want:
            return f"{locale}, {n}: got {got!r}, expected {want!r}"

@case("Polish forms and a locale with a region")
def _():
    for n, want in ((1, "Skopiowano 1 plik"), (2, "Skopiowano 2 pliki"), (5, "Skopiowano 5 plików")):
        got = texts.message("pl-PL", "copied", count=n)
        if got != want:
            return f"{n}: got {got!r}, expected {want!r}"

@case("a text that is not translated is shown in English")
def _():
    got = texts.message("pl", "late", count=3)
    if got != "Last backup 3 days ago":
        return f"got {got!r}"

@case("a name that is too long")
def _():
    got = [texts.shorten("holiday.jpg", 11), texts.shorten("holiday.jpg", 6)]
    if got != ["holiday.jpg", "holid…"]:
        return f"got {got}"

done()
''',
    heldout=HARNESS + r'''
import random, unicodedata
texts, catalog = use("texts"), use("catalog")

def compare(got, want, what):
    if got != want:
        return f"{what}: got {ascii(got) if any(ord(c) > 0x2000 for c in str(got)) else repr(got)}, expected {ascii(want) if any(ord(c) > 0x2000 for c in str(want)) else repr(want)}"

@case("English, German and Japanese plural forms")
def _():
    for n in range(0, 130):
        for language, want in (("en", "one" if n == 1 else "other"), ("de", "one" if n == 1 else "other"), ("ja", "other")):
            why = compare(texts.plural(language, n), want, f"plural({language!r}, {n})")
            if why:
                return why

@case("Polish plural forms up to 1300")
def _():
    few = {n for n in range(1300) for ending in ("2", "3", "4") if str(n).endswith(ending) and not str(n).endswith("1" + ending)}
    for n in range(1300):
        why = compare(texts.plural("pl", n), "one" if n == 1 else "few" if n in few else "many", f"plural('pl', {n})")
        if why:
            return why

@case("Arabic plural forms up to 1300")
def _():
    names = ["other"] * 3 + ["few"] * 8 + ["many"] * 89
    for n in range(1300):
        why = compare(texts.plural("ar", n), {0: "zero", 1: "one", 2: "two"}.get(n, names[n % 100]), f"plural('ar', {n})")
        if why:
            return why

@case("numbers with the signs of each language")
def _():
    for language, value, want in (("en", 0, "0"), ("en", 999, "999"), ("en", 1000, "1,000"), ("en", 1234567, "1,234,567"), ("en", 1234.56, "1,234.6"),
                                  ("de", 1234.5, "1.234,5"), ("de", 12, "12"), ("de", -4321, "-4.321"), ("de", 2.0, "2,0"), ("de", -0.5, "-0,5"),
                                  ("pl", 1234, "1234"), ("pl", 12345, "12\u00a0345"), ("pl", 1234567.8, "1\u00a0234\u00a0567,8"), ("pl", 9999.5, "9999,5"),
                                  ("ja", 10000, "10,000"), ("ar", 1234567, "١\u066c٢٣٤\u066c٥٦٧"), ("ar", 80.5, "٨٠\u066b٥"), ("ar", -7, "-٧")):
        why = compare(texts.number(language, value), want, f"number({language!r}, {value})")
        if why:
            return why

@case("random numbers can be read back")
def _():
    rng = random.Random(5)
    for _i in range(600):
        language = rng.choice(sorted(catalog.NUMBERS))
        digits, group, decimal, first = catalog.NUMBERS[language]
        value = rng.choice([rng.randrange(-10 ** rng.randint(1, 10), 10 ** rng.randint(1, 10)), rng.randrange(-99999, 99999) / 10])
        got = texts.number(language, value)
        plain = "".join(str(digits.index(c)) if c in digits else "." if c == decimal else c for c in got if c != group)
        if (float(plain) != value) or ("." in plain) != isinstance(value, float):
            return f"number({language!r}, {value}) gave {got!r}"
        parts = got.lstrip("-").split(decimal)[0].split(group)
        size = sum(map(len, parts))
        if [len(p) for p in parts[1:]] != [3] * ((size - 1) // 3 if size >= first else 0):
            return f"number({language!r}, {value}) gave {got!r}. The groups are wrong"

@case("every language uses its own forms and signs in a message")
def _():
    for locale, count, want in (("pl", 22, "Skopiowano 22 pliki"), ("pl", 12, "Skopiowano 12 plików"), ("pl", 112, "Skopiowano 112 plików"), ("pl", 0, "Skopiowano 0 plików"),
                                ("pl", 21, "Skopiowano 21 plików"), ("ja-JP", 1, "1 個のファイルをコピーしました"), ("de-AT", 10000, "10.000 Dateien kopiert"),
                                ("ar", 0, "لم يُنسخ أي ملف"), ("ar", 1, "نُسخ ملف واحد"), ("ar", 2, "نُسخ ملفان"), ("ar-EG", 3, "نُسخت ٣ ملفات"),
                                ("ar", 11, "نُسخ ١١ ملفًا"), ("ar", 1000, "نُسخ ١\u066c٠٠٠ ملف")):
        why = compare(texts.message(locale, "copied", count=count), want, f"{locale}, {count} files")
        if why:
            return why
    for locale, want in (("en", "80.5 GB free"), ("de", "80,5 GB frei"), ("pl", "Wolne: 80,5 GB"), ("ar", "المساحة المتاحة: ٨٠\u066b٥ غيغابايت"), ("ja", "空き容量 80.5 GB")):
        why = compare(texts.message(locale, "space", size=80.5), want, f"{locale}, free space")
        if why:
            return why

@case("a text that falls back to English follows the English rules")
def _():
    for locale in ("ja", "pl", "ar", "ar-EG", "fr", "fr-CA"):
        for count, want in ((1, "Last backup 1 day ago"), (0, "Last backup 0 days ago"), (2, "Last backup 2 days ago"), (1234, "Last backup 1,234 days ago")):
            why = compare(texts.message(locale, "late", count=count), want, f"{locale}, {count} days")
            if why:
                return why
    why = compare(texts.message("de-CH", "late", count=1), "Letzte Sicherung vor 1 Tag", "de-CH, 1 day")
    return why or compare(texts.message("de", "goodbye", count=1), "[goodbye]", "a key that nobody has")

@case("names of files are inserted unchanged")
def _():
    for name in ("{total}.txt", "{count} {name}", "{}", "{0}", "100 %s \\1", "a{", "{unknown}", ""):
        for locale, want in (("en", f"3 of 9: {name}"), ("ja", f"9 個中 3 個目: {name}"), ("de", f"3 von 9: {name}"), ("ar", f"٣ من ٩: \u2068{name}\u2069")):
            for values in ({"count": 3, "total": 9, "name": name}, {"name": name, "total": 9, "count": 3}):
                why = compare(texts.message(locale, "progress", **values), want, f"{locale}, a file called {name!r}")
                if why:
                    return why
    return compare(texts.message("en", "missing", name="2024"), "2024 is missing", "a file called 2024")

@case("a missing value is an error and not a hole in the text")
def _():
    for key, values in (("copied", {}), ("progress", {"count": 1, "total": 2}), ("space", {"name": "x"})):
        try:
            got = texts.message("pl", key, **values)
        except KeyError:
            continue
        return f"{key} with {values} gave {got!r}"

@case("shortening counts letters and keeps accents")
def _():
    accents = "Re\u0301sume\u0301"
    for text, width, want in ((accents, 6, accents), (accents, 5, "Re\u0301su…"), (accents, 3, "Re\u0301…"), ("ab", 2, "ab"), ("abc", 1, "…"), ("", 1, ""),
                              ("my long name", 4, "my…"), ("my long name", 3, "my…"), ("e\u0323\u0301e\u0323\u0301e", 2, "e\u0323\u0301…"), ("コピー済み", 4, "コピー…")):
        why = compare(texts.shorten(text, width), want, f"{ascii(text)} with width {width}")
        if why:
            return why

done()
''',
    solution={"texts.py": TEXT_SOL},
    wrong=[
        ("The plural rule follows the reader and not the text. A Japanese reader who sees the English text then gets “1 days ago”, because Japanese has only one form.", {
            "texts.py": TEXT_SOL.replace('text = text[plural(language, values["count"])]', 'text = text.get(plural(locale.split("-")[0], values["count"]), text.get("other"))')}),
        ("The Polish rule looks only at the last digit. That works up to 11 and then gives the wrong form for 12, 13 and 14, and again for 112.", {
            "texts.py": TEXT_SOL.replace(' and n % 100 not in (12, 13, 14)', '')}),
        ("The values are replaced one after the other. If the name of a file contains braces, the next replacement changes the name.", {
            "texts.py": TEXT_SOL.replace('    return re.sub(r"\\{(\\w+)\\}", fill, text)         # one walk through the text, so inserted braces are not read again',
                                         '''    for name in re.findall(r"\\{(\\w+)\\}", text):
        text = text.replace("{" + name + "}", fill([None, name]))
    for name in values:
        text = text.replace("{" + name + "}", fill([None, name]))
    return text''')}),
        ("The text is cut after a number of characters. An accent that is a character of its own is cut off, or is counted as a letter.", {
            "texts.py": TEXT_SOL.replace("if i == 0 or not unicodedata.combining(c)]", "]")}),
    ],
    hints=[
        "Write `plural` first and test it for 0 to 25 and for 100 to 125. Copy the rules from the contract line by line.",
        "`f\"{n:,}\"` already makes groups of three. After that you only exchange signs. Take care when the group sign and the decimal sign change places.",
        "Let one helper find the text and tell you in *which language* it was found. Use this language for everything that follows.",
        "Replacing in a loop reads the inserted names again. `re.sub` with a function walks through the text only once.",
        "For `shorten`, make a list of the positions at which a letter begins. A combining mark never begins one.",
    ],
    notes="""
    The rules are short, but each of them breaks an assumption: that plural means *one or many*, that digits are 0 to 9, that a character is a letter, that words come in the same order. The Japanese text has the total first, which is why texts have names in braces and not positions.

    The finest trap is the fallback. A program that finds the English text for a Japanese reader must use English rules for it. The language belongs to the text.

    Real apps use tables for this that are kept by experts, for example through the system's own formatting functions. The learner builds a small version to understand what these tables do. In a product the built-in functions are the better choice.

    `shorten` handles combining marks only. Flags, families and other joined pictures need more rules. This limit is written into the contract and should be said aloud.

    The texts in the catalogue were written for this exercise. In a real project a native speaker has to check them.
    """,
    dims=["correctness", "requirements", "design"], prereqs=("E11-L04",),
    failure_injection="Plural borders in five languages, missing translations, names with braces, and accents that are characters of their own.",
    change_request="The app shall say “3 of 12 files copied”. Two numbers now stand in one sentence. Which one decides about the plural form in English? Ask a speaker of another language how it is there, and change the catalogue so that both fit.",
)
