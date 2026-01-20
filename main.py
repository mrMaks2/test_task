import openai
import pandas as pd
import time
import re
from docx import Document
import logging
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('main')

# 1. Настройка API ключа для новой версии OpenAI
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

# 2. Функция для загрузки сценария из файла
def load_script(file_path):
    """Загружает текст из .docx файла и возвращает список абзацев"""
    try:
        doc = Document(file_path)
        paragraphs = []
        
        for i, para in enumerate(doc.paragraphs, 1):
            text = para.text.strip()
            if text and len(text) > 10:  # Игнорируем пустые и слишком короткие абзацы
                # Убираем нумерацию в начале, если есть
                if re.match(r'^\d+\.\s+', text):
                    text = re.sub(r'^\d+\.\s+', '', text)
                paragraphs.append((i, text))
        
        logger.info(f"Успешно загружено {len(paragraphs)} абзацев из файла")
        return paragraphs
    except Exception as e:
        logger.error(f"Ошибка при загрузке файла: {e}")
        return []

# 3. Системный промпт для обучения модели
system_prompt = """You are a film director, anthropologist, and visual historian creating cinematic video prompts for Google Veo 3 (fast mode).
Your task is to generate 1 prompt in English from the provided paragraph of a prehistoric narrative script.

IMPORTANT GUIDELINES:
1. Each prompt should be a single, vivid, cinematic description
2. Include visual details: lighting, camera angles, atmosphere
3. Mention character actions and emotions when relevant
4. Describe the environment and setting
5. Use present tense, active voice
6. Keep it concise but descriptive (1-3 sentences)
7. Focus on what would be visually compelling in a video
8. Do not include any explanations or markdown formatting

Example format: "Cinematic shot of [scene description] with [visual details]"
"""

# 4. Функция для генерации промпта (обновленная для новой версии API)
def generate_video_prompt(paragraph_text):
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # или "gpt-4"
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Generate a video prompt for this paragraph:\n\n{paragraph_text}"}
            ],
            max_tokens=150,
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"Ошибка генерации промта: {e}")
        return None

# 5. Основная функция
def main():
    # Загрузка сценария
    script_file = "200. How People Kept Warm in Castles Without Fireplaces ENG.docx"
    
    # Проверка существования файла
    if not os.path.exists(script_file):
        logger.error(f"Файл не найден: {script_file}")
        return
    
    paragraphs = load_script(script_file)
    
    if not paragraphs:
        logger.error("Не удалось загрузить абзацы из файла")
        return
    
    logger.info(f"Загружено {len(paragraphs)} абзацев из скрипта")
    
    # Создаем список для результатов
    results = []
    
    # Обрабатываем абзацы (можно изменить range для выборочной обработки)
    start_index = 0
    end_index = min(10, len(paragraphs))  # Обрабатываем первые 10 абзацев
    
    logger.info(f"Будет обработано абзацев: {end_index - start_index}")
    
    for i in range(start_index, end_index):
        para_num, para_text = paragraphs[i]
        
        logger.info(f"\nОбработка абзаца №{para_num}...")
        logger.debug(f"Текст абзаца: {para_text[:100]}...")
        
        # Генерируем промпт
        prompt = generate_video_prompt(para_text)
        
        if prompt:
            results.append({
                'Paragraph_Number': para_num,
                'Original_Text': para_text[:200] + "..." if len(para_text) > 200 else para_text,
                'Video_Prompt': prompt
            })
            logger.info(f"Сгенерирован промт: {prompt[:50]}...")
        else:
            logger.warning(f"Не удалось сгенерировать промт для абзаца {para_num}")
        
        # Пауза между запросами (чтобы не превысить лимиты API)
        time.sleep(1)
    
    # 6. Сохраняем результаты в файл
    if results:
        # Сохраняем в CSV
        df = pd.DataFrame(results)
        csv_filename = 'video_prompts.csv'
        df.to_csv(csv_filename, index=False, encoding='utf-8')
        logger.info(f"Сохранено {len(results)} промтов в '{csv_filename}'")
        
        # Сохраняем в Excel (опционально)
        try:
            excel_filename = 'video_prompts.xlsx'
            df.to_excel(excel_filename, index=False)
            logger.info(f"Также сохранено в '{excel_filename}'")
        except Exception as e:
            logger.warning(f"Не удалось сохранить в Excel: {e}")
        
        # Сохраняем в текстовый файл
        txt_filename = 'video_prompts.txt'
        with open(txt_filename, 'w', encoding='utf-8') as f:
            for i, result in enumerate(results, 1):
                f.write(f"=== Prompt {i} (Paragraph {result['Paragraph_Number']}) ===\n")
                f.write(f"Original: {result['Original_Text']}\n")
                f.write(f"Prompt: {result['Video_Prompt']}\n\n")
        
        logger.info(f"Также сохранено в '{txt_filename}'")
        
        # Выводим первые несколько промтов для проверки
        logger.info("\nПервые несколько промтов:")
        for i, result in enumerate(results[:3], 1):
            logger.info(f"\n{i}. Абзац №{result['Paragraph_Number']}:")
            logger.info(f"   Промт: {result['Video_Prompt'][:100]}...")
    else:
        logger.warning("Нет сгенерированных промтов.")

if __name__ == "__main__":
    main()