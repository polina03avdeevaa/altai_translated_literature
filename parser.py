import time
import requests
import pandas as pd

from pathlib import Path
from requests.exceptions import RequestException


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / 'nbra_corpus'
PDF_DIR = OUTPUT_DIR / 'pdf'

INPUT_FILE = OUTPUT_DIR / 'books_metadata.csv'

HEADERS = {
    'User-Agent': 'Mozilla/5.0'
}

PDF_DIR.mkdir(parents=True, exist_ok=True)


def clean_text(value):
    """Убираем лишние пробелы, не меняя исходное описание."""

    if pd.isna(value):
        return ''

    return ' '.join(str(value).split())


def download_pdf(row, session):
    """Скачиваем PDF и проверяем содержимое файла."""

    url = clean_text(row.get('pdf_url', ''))

    if not url:
        return {
            'pdf_status': 'missing_url',
            'pdf_path': '',
            'pdf_size_bytes': 0,
            'pdf_error': 'Нет PDF-ссылки'
        }

    record_id = clean_text(row.get('record_id', 'unknown'))
    pdf_path = PDF_DIR / f'{record_id}.pdf'

    if pdf_path.exists():
        with open(pdf_path, 'rb') as file:
            signature = file.read(5)

        if signature == b'%PDF-':
            return {
                'pdf_status': 'already_downloaded',
                'pdf_path': str(pdf_path.relative_to(BASE_DIR)),
                'pdf_size_bytes': pdf_path.stat().st_size,
                'pdf_error': ''
            }

    try:
        response = session.get(
            url,
            headers=HEADERS,
            timeout=60,
            stream=True
        )
        response.raise_for_status()

        content_type = response.headers.get('Content-Type', '').lower()

        with open(pdf_path, 'wb') as file:
            for chunk in response.iter_content(chunk_size=1024 * 64):
                if chunk:
                    file.write(chunk)

        with open(pdf_path, 'rb') as file:
            signature = file.read(5)

        if signature != b'%PDF-':
            pdf_path.unlink(missing_ok=True)

            return {
                'pdf_status': 'invalid_file',
                'pdf_path': '',
                'pdf_size_bytes': 0,
                'pdf_error': f'Файл не является PDF. Content-Type: {content_type}'
            }

        return {
            'pdf_status': 'downloaded',
            'pdf_path': str(pdf_path.relative_to(BASE_DIR)),
            'pdf_size_bytes': pdf_path.stat().st_size,
            'pdf_error': ''
        }

    except RequestException as error:
        pdf_path.unlink(missing_ok=True)

        return {
            'pdf_status': 'error',
            'pdf_path': '',
            'pdf_size_bytes': 0,
            'pdf_error': str(error)
        }


def main():
    """Скачиваем PDF по ссылкам из CSV."""

    if not INPUT_FILE.exists():
        print(f'Не найден исходный CSV: {INPUT_FILE}')
        return

    df = pd.read_csv(INPUT_FILE, encoding='utf-8-sig')

    print(f'Загружено записей: {len(df)}')
    print('Скачивание PDF...')

    stats = {
        'downloaded': 0,
        'already_downloaded': 0,
        'missing_url': 0,
        'invalid_file': 0,
        'error': 0
    }

    with requests.Session() as session:
        for index, row in df.iterrows():
            pdf_result = download_pdf(row, session)
            stats[pdf_result['pdf_status']] += 1

            print(
                f'{index + 1}/{len(df)} | '
                f'{row.get("record_id", "")} | '
                f'{pdf_result["pdf_status"]}'
            )

            time.sleep(0.2)


    print(f'Записей: {len(df)}')
    print(f'PDF скачано: {stats["downloaded"]}')
    print(f'Уже было скачано: {stats["already_downloaded"]}')
    print(f'Без ссылки: {stats["missing_url"]}')
    print(f'Ошибок PDF: {stats["error"]}')
    print(f'Некорректных файлов: {stats["invalid_file"]}')


if __name__ == '__main__':
    main()