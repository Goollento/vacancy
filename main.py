import schedule
import time
from fetchers import get_all_vacancies
from matcher import calculate_match_score, extract_skills_from_vacancy
from notifier import send_vacancy
from config import THRESHOLD

def job():
    print("Запуск поиска вакансий...")
    vacancies = get_all_vacancies()
    print(f"Найдено {len(vacancies)} вакансий.")
    for vac in vacancies:
        text = extract_skills_from_vacancy(vac)
        score = calculate_match_score(text)
        if score >= THRESHOLD:
            print(f"Подходит: {vac.get('title')} (score={score})")
            send_vacancy(vac, score)
        else:
            print(f"Не подходит: {vac.get('title')} (score={score})")

# Запуск каждые 3 часа (можно изменить)
schedule.every(3).hours.do(job)

if __name__ == "__main__":
    # Первый запуск сразу
    job()
    while True:
        schedule.run_pending()
        time.sleep(60)