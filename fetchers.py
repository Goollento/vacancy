import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from config import HH_API_URL, SEARCH_QUERY, PER_PAGE, AREAS, HABR_RSS_URL

def fetch_hh_vacancies():
    """Получает вакансии с hh.ru для всех указанных регионов."""
    all_vacancies = []
    for area in AREAS:
        params = {
            "text": SEARCH_QUERY,
            "per_page": PER_PAGE,
            "area": area,
            "only_with_salary": False,
            "order_by": "publication_time",
        }
        try:
            response = requests.get(HH_API_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            for item in data.get("items", []):
                # Пропускаем старые вакансии (старше 3 дней)
                pub_date = item.get("published_at")
                if pub_date:
                    try:
                        pub_dt = datetime.fromisoformat(pub_date.replace('Z', '+00:00'))
                        if datetime.now(pub_dt.tzinfo) - pub_dt > timedelta(days=3):
                            continue
                    except:
                        pass
                vacancy = {
                    "title": item.get("name", "Без названия"),
                    "company": item.get("employer", {}).get("name", "Неизвестная компания"),
                    "description": item.get("description", ""),
                    "url": item.get("alternate_url", "#"),
                    "skills": [s.get("name", "").lower() for s in item.get("key_skills", [])],
                    "source": f"hh.ru (регион {area})"
                }
                all_vacancies.append(vacancy)
        except Exception as e:
            print(f"Ошибка при запросе к hh.ru для региона {area}: {e}")
    return all_vacancies

def fetch_habr_vacancies():
    """Парсит RSS-ленту Хабр Карьеры (обычно только Россия, оставляем как есть)."""
    try:
        response = requests.get(HABR_RSS_URL, timeout=10)
        response.raise_for_status()
        root = ET.fromstring(response.content)
        vacancies = []
        for item in root.findall(".//item"):
            title = item.find("title").text if item.find("title") is not None else "Без названия"
            link = item.find("link").text if item.find("link") is not None else "#"
            pub_date = item.find("pubDate").text if item.find("pubDate") is not None else ""
            description = item.find("description").text if item.find("description") is not None else ""
            company = "Хабр Карьера"
            if pub_date:
                try:
                    pub_dt = datetime.strptime(pub_date, "%a, %d %b %Y %H:%M:%S %z")
                    if datetime.now(pub_dt.tzinfo) - pub_dt > timedelta(days=3):
                        continue
                except:
                    pass
            vacancy = {
                "title": title,
                "company": company,
                "description": description,
                "url": link,
                "skills": [],
                "source": "habr"
            }
            vacancies.append(vacancy)
        return vacancies
    except Exception as e:
        print(f"Ошибка парсинга Хабр RSS: {e}")
        return []

def get_all_vacancies():
    """Собирает вакансии из всех источников."""
    vacancies = []
    vacancies.extend(fetch_hh_vacancies())
    vacancies.extend(fetch_habr_vacancies())
    return vacancies