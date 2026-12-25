# Алтайская переводная литература

Учебный проект по оцифровке алтайских переводных изданий XX века из электронной библиотеки Национальной библиотеки Республики Алтай им. М. В. Чевалкова. Проект служит изучению алтайского языка и проверке того, насколько хорошо современные OCR и языковые модели распознают алтайскую кириллицу (буквы Ј ј, Ӧ ӧ, Ӱ ӱ, Ҥ ҥ).

**Проект учебный. Все материалы предназначены исключительно для учебных и научных целей.**

Источник: коллекция «Переводные издания» электронной библиотеки НБРА — <https://nbra.ru/elektronnaya-biblioteka/70-perevodnye-izdaniya>.

## Что есть в проекте

| Результат | Где лежит |
|---|---|
| Библиографические метаданные 120 изданий коллекции | `data/metadata_books.csv` |
| Разведочный анализ метаданных (EDA) и его таблицы | `notebooks/metadata_research.ipynb`, `data/metadata_*.csv` |
| Пайплайн оцифровки: PaddleOCR → посткоррекция мультимодальной LLM → сборка текста | `notebooks/paddleocr_altai.ipynb`, `notebooks/deepseek_ocr_correction.ipynb` |
| Постраничные тексты, проверенные LLM | `data/corrected/` |
| Сплошные тексты книг | `data/txt/` |
| Открытый датасет с текстами книг, свободных от авторских прав | Hugging Face: [ссылка](https://huggingface.co/datasets/alekseylifanov/altai-translated-literature-42) |

Обучаемой модели в проекте нет: используются готовые модели PaddleOCR и `deepseek-v4.1-flash` через API Ollama Cloud.

## Авторские права и состав датасета

Почти все книги коллекции — советские переводы 1935–1988 годов. Для переводного издания текст свободен, только если истёк срок охраны прав и автора оригинала, и переводчика. В России срок охраны — жизнь автора и 70 лет после его смерти, ещё 4 года добавляется тем, кто работал во время Великой Отечественной войны или воевал. Для репрессированных и посмертно реабилитированных авторов срок отсчитывается с года реабилитации.

- **В открытый датасет на Hugging Face вошли только 40 книг, которые можно публиковать в открытом доступе.** Для остальных книг статус публикации не подтверждён. Их тексты в открытом доступе не публикуются. Для таких книг в проекте есть только метаданные.

## Структура репозитория

```
altai_translated_literature/
├── README.md
├── requirements.txt
├── parser.py                         # скачивание PDF по ссылкам из таблицы метаданных
├── notebooks/
│   ├── parsing_metadata.ipynb        # сбор библиографических записей с сайта НБРА
│   ├── metadata_research.ipynb       # EDA по метаданным
│   ├── paddleocr_altai.ipynb         # постраничное распознавание PDF в CSV (PaddleOCR)
│   └── deepseek_ocr_correction.ipynb # посткоррекция OCR по скану, сборка TXT
└── data/
    ├── metadata_books.csv            # метаданные 120 изданий
    ├── metadata_completeness.csv     # заполненность полей метаданных
    ├── metadata_publications_by_year.csv
    ├── metadata_records_for_review.csv  # записи, требующие ручной проверки
    ├── corrected/                    # <record_id>_corrected.csv: тексты по страницам
    └── txt/                          # <record_id>.txt: сплошной текст книги
```

### Форматы данных

**`data/metadata_books.csv`** — одна строка на издание. Основные поля:

| Поле | Содержание |
|---|---|
| `record_id` | номер карточки в каталоге НБРА; по нему названы все файлы книги |
| `book_url` | ссылка на карточку издания |
| `description` | исходное библиографическое описание из каталога |
| `author`, `title`, `translator`, `editor`, `illustrator` | поля, выделенные из описания |
| `publication_place`, `publisher`, `publication_year`, `pages` | выходные данные |
| `needs_review`, `review_reason` | запись требует ручной проверки и почему (например, описание в каталоге обрезано) |

**`data/corrected/<record_id>_corrected.csv`** — одна строка на страницу:

| Столбец | Содержание |
|---|---|
| `id` | `<record_id>_<номер страницы>`; номер страницы = номер в PDF + `page_offset` |
| `original_ocr` | исходный вывод PaddleOCR |
| `normalized_ocr` | OCR после замены похожих символов (`j → ј`, `ö → ӧ`, `ў → ӱ`); есть не во всех файлах |
| `corrected_llm` | текст страницы после посткоррекции LLM по скану |
| `llm_error` | ошибка обработки страницы; `НЕТ_ТЕКСТА` — на странице только иллюстрация |

**`data/txt/<record_id>.txt`** — текст книги одной строкой: страницы склеены по порядку, переносы слов убраны, все дефисы удалены (`Анча-мынча` → `Анчамынча`), номера страниц и колонтитулы удалены моделью.

## Установка

Нужен Python 3.10–3.13: для Python 3.14 сборок PaddlePaddle пока нет.

```bash
git clone https://github.com/polina03avdeevaa/altai_translated_literature.git
cd altai_translated_literature
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m jupyterlab
```

Видеокарта не нужна: PaddleOCR работает на процессоре, LLM — в облаке Ollama.

Для посткоррекции нужен ключ Ollama Cloud: создайте его на <https://ollama.com/settings/keys> и задайте перед запуском Jupyter:

```bash
export OLLAMA_API_KEY="ваш_ключ"   # Windows (cmd): set OLLAMA_API_KEY=ваш_ключ
```

Если переменная не задана, ноутбук спросит ключ в скрытом поле. Не вписывайте ключ в код: он сохранится в файле ноутбука.

## Как воспроизвести результат

Пайплайн состоит из пяти шагов. Шаги 1–2 воспроизводят метаданные и EDA, шаги 3–5 — оцифровку одной книги.

```
сайт НБРА ─► parsing_metadata.ipynb ─► metadata_books.csv ─► metadata_research.ipynb (EDA)
                                                │
                                                ▼
                                   parser.py ─► PDF книги
                                                │
                                                ▼
                     paddleocr_altai.ipynb ─► <record_id>_paddle_cyrillic.csv  (original_ocr)
                                                │
                                                ▼
            deepseek_ocr_correction.ipynb ─► тот же CSV + corrected_llm ─► <record_id>.txt
```

### 1. Распознавание (PaddleOCR)

Откройте `notebooks/paddleocr_altai.ipynb`, положите PDF в папку с ноутбуком и укажите в разделе 2:

```python
pdf_path = Path("1351.pdf")
first_pdf_page = 5        # первая страница с текстом, по счётчику PDF
last_pdf_page = 34        # None — до конца книги
page_offset = -1          # номер в id = номер страницы PDF + page_offset
```

Ноутбук использует модели `PP-OCRv5_mobile_det` (поиск строк) и `cyrillic_PP-OCRv5_mobile_rec` (распознавание). Модели скачиваются автоматически при первом запуске. Результат — `1351_paddle_cyrillic.csv` со столбцами `id`, `original_ocr`, `normalized_ocr`. CSV сохраняется после каждой страницы, поэтому прерванную книгу можно дозапустить.

### 2. Посткоррекция LLM и сборка текста

Откройте `notebooks/deepseek_ocr_correction.ipynb` и укажите в разделе 2:

```python
books = [{"csv": "1351_paddle_cyrillic.csv", "pdf": "1351.pdf", "page_offset": -1}]
pages = None                # или список номеров страниц для пробы, например [4, 5, 6]
text_column = "normalized_ocr"
model = "deepseek-v4.1-flash"
```

Для каждой страницы модель получает скан (200 dpi) и текст OCR, исправляет ошибки распознавания по изображению и возвращает текст, который записывается в столбец `corrected_llm` того же CSV. Инструкция для модели (раздел 5 ноутбука) содержит алтайский алфавит и отдельные правила для Ҥ, Ӧ, Ӱ и Ј. Повторный запуск пропускает готовые страницы и заново отправляет страницы с ошибкой.

Раздел 7 склеивает `corrected_llm` в один файл `1351_paddle_cyrillic.txt`. Его можно сравнить с `data/txt/1351.txt`.


## Известные ограничения

- В словаре модели PaddleOCR нет буквы Ҥ, поэтому в `original_ocr` она всегда заменена на н или г. Восстанавливает её только LLM.
- Страницы-иллюстрации помечаются `НЕТ_ТЕКСТА` и не попадают в TXT.

## Лицензия

- Код: MIT.
- Метаданные и таблицы EDA: CC BY 4.0, с указанием Национальной библиотеки Республики Алтай как источника каталожных данных.
