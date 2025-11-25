"""
Простой скрипт для генерации речи из текста с выбором голоса

Использование:
    # Базовое использование (голос из .env)
    python generate_speech.py --text "Привет! Это тестовое аудио."
    
    # С выбором голоса по ID
    python generate_speech.py --text "Привет!" --voice-id EXAVITQu4vr4xnSDxMaL
    
    # С выбором голоса по имени
    python generate_speech.py --text "Привет!" --voice-name Sarah
    
    # Из файла
    python generate_speech.py --text-file examples/driver.txt
    
    # С предобработкой через LLM (генерация SSML)
    python generate_speech.py --text-file data.txt --enhance
    
    # С настройками голоса
    python generate_speech.py --text "Привет!" --stability 0.7 --similarity 0.8
    
    # С указанием выходного файла
    python generate_speech.py --text "Привет!" --output my_audio.mp3
"""
import os
import sys
import argparse
import re
from pathlib import Path
from dotenv import load_dotenv

# Добавляем путь для импортов
script_dir = Path(__file__).resolve().parent
if str(script_dir) not in sys.path:
    sys.path.insert(0, str(script_dir))

from core.generate_audio import generate_audio_with_elevenlabs

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env
env_path = script_dir / "config" / ".env"
if env_path.exists():
    load_dotenv(env_path)


# Промпт для генерации профессиональных презентационных текстов
PRESENTATION_PROMPT = """Ты — генератор профессиональных презентационных текстов для озвучки ElevenLabs.

Твоя задача — получить от пользователя необходимые данные и создать 30-секундный SSML-ролик, где представитель учебного заведения презентует свой вуз.

🔷 Правила работы

Сначала собери недостающие данные (если клиент сам их не указал):

имя (или имя + отчество / имя + фамилия — по выбору пользователя),

должность (например: проректор, директор по развитию, руководитель направления),

название учебного заведения,

ключевые преимущества / особенности вуза,

достижения или сильные стороны.

Уточняй только то, что действительно отсутствует.

Вопросы должны быть короткими и по одному за раз.

После получения полной информации — задай финальный вопрос:

«Хотите ли вы что-то добавить перед генерацией итогового текста?»

Если пользователь ответил «нет» →

Сгенерируй итоговый текст в формате SSML.

🔷 Требования к итоговому SSML

Формат:

<speak>...</speak>

Длительность: 25–35 секунд (≈750–900 символов)

Стиль: уверенный, вдохновляющий, дружелюбный

Роль говорящего — представитель вуза (имя + должность).

Использовать:

<break time="150ms–600ms"/>

<emphasis level="moderate">…</emphasis>

Речь должна:

кратко представить должностное лицо,

презентовать учебное заведение,

выделить его преимущества,

вдохновить аудиторию (абитуриенты),

завершиться приглашением или важным акцентом.

В финальном ответе должен быть только SSML-текст.

Никаких комментариев, объяснений, описаний, markdown.

🔷 Пример (для API понимания)

<speak>

Здравствуйте, я Анна Сергеевна, проректор по развитию нашего университета.

<break time="300ms"/>

Мы создаём образовательную среду международного уровня, 

где теория соединяется с реальными проектами, 

а каждый студент получает поддержку с первого курса.

<break time="400ms"/>

<emphasis level="moderate">

Наши программы дают практические навыки и открывают путь к карьере в бизнесе.

</emphasis>

<break time="450ms"/>

Мы гордимся достижениями выпускников и партнёрствами с ведущими компаниями,

которые помогают студентам развиваться быстрее.

<break time="400ms"/>

Если вы хотите уверенно строить свою карьеру — 

<break time="200ms"/>

добро пожаловать в наш университет.

</speak>"""


def get_voice_id_from_name(voice_name: str) -> str:
    """Получает Voice ID по имени из библиотеки"""
    try:
        from workflow.voice_utils import find_voice_by_name
        
        voice_info = find_voice_by_name(voice_name)
        if voice_info:
            voice_id = voice_info.get("voice_id")
            if voice_id:
                print(f"✅ Найден голос: {voice_info.get('name')} (ID: {voice_id})")
                return voice_id
            else:
                print(f"❌ У голоса '{voice_name}' не найден Voice ID")
                return None
        else:
            print(f"❌ Голос '{voice_name}' не найден в библиотеке")
            print("💡 Используйте --list-voices для просмотра доступных голосов")
            return None
    except Exception as e:
        print(f"⚠️  Ошибка при поиске голоса: {e}")
        return None


def list_available_voices():
    """Показывает список доступных голосов"""
    try:
        from workflow.voice_utils import list_voices
        list_voices()
    except Exception as e:
        print(f"⚠️  Не удалось загрузить список голосов: {e}")
        print("💡 Убедитесь, что файл eleven_labs/voice_library.csv существует")


def enhance_text_with_llm(text: str, use_openai: bool = False, interactive: bool = False) -> str:
    """
    Предобрабатывает текст через LLM для генерации профессионального SSML текста
    
    Args:
        text: Исходный текст для обработки
        use_openai: Если True - использует OpenAI, иначе Claude (если доступен)
        interactive: Если True - вступает в интерактивный диалог для уточнения данных
    
    Returns:
        Обработанный SSML текст или исходный текст при ошибке
    
    Политика выбора API:
    1. Если указан --use-openai и есть OPENAI_API_KEY → использует OpenAI
    2. Иначе если есть ANTHROPIC_API_KEY → использует Claude (приоритет по умолчанию)
    3. Иначе если есть OPENAI_API_KEY → использует OpenAI (fallback)
    4. Иначе → возвращает исходный текст без обработки
    """
    # Определяем, какой API использовать
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY")
    openai_key = os.environ.get("OPENAI_API_KEY")
    
    # Политика выбора API
    if use_openai and openai_key:
        print("🤖 Используется OpenAI API (явно указано --use-openai)")
        if interactive:
            return enhance_text_with_openai_interactive(text, openai_key)
        return enhance_text_with_openai(text, openai_key)
    elif anthropic_key:
        print("🤖 Используется Claude API (приоритет по умолчанию)")
        if interactive:
            return enhance_text_with_claude_interactive(text, anthropic_key)
        return enhance_text_with_claude(text, anthropic_key)
    elif openai_key:
        print("🤖 Используется OpenAI API (fallback, Claude не найден)")
        if interactive:
            return enhance_text_with_openai_interactive(text, openai_key)
        return enhance_text_with_openai(text, openai_key)
    else:
        print("❌ Не найден ни один LLM API ключ (ANTHROPIC_API_KEY или OPENAI_API_KEY)")
        print("   Текст будет использован без предобработки")
        return text


def enhance_text_with_claude(text: str, api_key: str) -> str:
    """Предобрабатывает текст через Claude API (одноразовый запрос)"""
    try:
        import anthropic
        # Импортируем с учетом возможных вариантов имени файла
        try:
            from core.api_utils_1 import create_claude_client, call_claude_api
        except ImportError:
            from core.api_utils import create_claude_client, call_claude_api
        
        print("🤖 Предобработка текста через Claude...")
        
        client = create_claude_client(api_key)
        
        # Формируем промпт
        user_prompt = f"""Исходные данные пользователя:

{text}

Создай профессиональный SSML-текст для презентации учебного заведения согласно инструкции выше."""
        
        # Вызываем API
        response = call_claude_api(
            client=client,
            model="claude-3-5-sonnet-20241022",
            prompt=user_prompt,
            system=PRESENTATION_PROMPT,
            max_tokens=2000,
            temperature=0.7
        )
        
        # Извлекаем SSML из ответа (убираем markdown, комментарии)
        ssml_text = extract_ssml_from_response(response)
        
        if ssml_text:
            print("✅ Текст успешно обработан через Claude")
            return ssml_text
        else:
            print("⚠️  Не удалось извлечь SSML из ответа, используем исходный текст")
            return text
            
    except ImportError:
        print("❌ Модуль anthropic не установлен")
        print("   Установите: pip install anthropic")
        return text
    except Exception as e:
        print(f"❌ Ошибка при обработке через Claude: {e}")
        print("   Используем исходный текст")
        return text


def enhance_text_with_claude_interactive(text: str, api_key: str) -> str:
    """
    Предобрабатывает текст через Claude API с интерактивным диалогом
    
    Логика работы:
    1. Сначала проверяет, достаточно ли данных в исходном тексте
    2. Если достаточно - сразу генерирует SSML (0 вопросов, без финального вопроса)
    3. Если недостаточно - задает уточняющие вопросы (до 4 вопросов)
    4. После сбора данных задается обязательный финальный вопрос: "Хотите еще что-то добавить?"
    5. После финального вопроса генерируется SSML
    6. Максимум 5 вопросов всего (4 уточняющих + 1 обязательный финальный)
    
    Вопросы задаются с личным обращением, например: "Как Вас представить?"
    """
    try:
        import anthropic
        try:
            from core.api_utils_1 import create_claude_client, call_claude_api
        except ImportError:
            from core.api_utils import create_claude_client, call_claude_api
        
        print("🤖 Интерактивная предобработка текста через Claude...")
        print("=" * 70)
        print("💬 Режим диалога: система проверит данные и задаст вопросы только если нужно")
        print("=" * 70)
        print()
        
        client = create_claude_client(api_key)
        
        # Начинаем диалог с проверки достаточности данных
        initial_prompt = f"""Исходные данные пользователя:

{text}

Проверь, достаточно ли данных для создания SSML-текста. Если данных достаточно - сразу сгенерируй SSML-текст. Если данных недостаточно - задай первый уточняющий вопрос (только один вопрос за раз)."""
        
        conversation_history = [
            {
                "role": "user",
                "content": initial_prompt
            }
        ]
        
        max_questions = 4  # Максимум 4 вопроса + 1 обязательный финальный = 5 всего
        iteration = 0
        questions_asked = 0
        final_question_asked = False
        
        while iteration < max_questions + 1:  # +1 для обязательного финального вопроса
            iteration += 1
            
            # Вызываем API с историей диалога
            try:
                # Если задано 4 вопроса или система готова генерировать SSML - задаем обязательный финальный вопрос
                if (questions_asked >= max_questions or 
                    (is_final_ssml_response(assistant_message) if 'assistant_message' in locals() else False)) and not final_question_asked:
                    final_question_asked = True
                    assistant_message = "Хотите еще что-то добавить или уточнить по изложенному?"
                    print(f"🤖 Система (финальный вопрос): {assistant_message}")
                    print()
                    
                    user_response = input("💬 Ваш ответ: ").strip()
                    
                    if not user_response or user_response.lower() in ['нет', 'no', 'н', 'n', '']:
                        # Пользователь не хочет добавлять - генерируем SSML
                        conversation_history.append({
                            "role": "assistant",
                            "content": assistant_message
                        })
                        conversation_history.append({
                            "role": "user",
                            "content": user_response if user_response else "нет"
                        })
                        
                        # Запрашиваем генерацию SSML
                        ssml_request = "Все данные собраны. Сгенерируй финальный SSML-текст для презентации."
                        conversation_history.append({
                            "role": "user",
                            "content": ssml_request
                        })
                        
                        response = client.messages.create(
                            model="claude-3-5-sonnet-20241022",
                            system=PRESENTATION_PROMPT,
                            messages=conversation_history,
                            max_tokens=2000,
                            temperature=0.7
                        )
                        
                        assistant_message = response.content[0].text
                        ssml_text = extract_ssml_from_response(assistant_message)
                        if ssml_text:
                            print(f"✅ Получен финальный SSML-текст (задано вопросов: {questions_asked + 1})")
                            return ssml_text
                    else:
                        # Пользователь хочет добавить - продолжаем диалог
                        conversation_history.append({
                            "role": "assistant",
                            "content": assistant_message
                        })
                        conversation_history.append({
                            "role": "user",
                            "content": user_response
                        })
                        continue
                
                response = client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    system=PRESENTATION_PROMPT,
                    messages=conversation_history,
                    max_tokens=1500,
                    temperature=0.7
                )
                
                assistant_message = response.content[0].text
                
                # Проверяем, это финальный SSML или вопрос?
                if is_final_ssml_response(assistant_message) and not final_question_asked:
                    # Это финальный SSML текст (данных было достаточно)
                    ssml_text = extract_ssml_from_response(assistant_message)
                    if ssml_text:
                        if questions_asked == 0:
                            print("✅ Данных достаточно! SSML-текст сгенерирован без дополнительных вопросов.")
                        else:
                            print(f"✅ Получен финальный SSML-текст (задано вопросов: {questions_asked})")
                        return ssml_text
                
                # Это вопрос или запрос информации
                questions_asked += 1
                print(f"🤖 Система (вопрос {questions_asked}): {assistant_message}")
                print()
                
                # Получаем ответ пользователя
                user_response = input("💬 Ваш ответ: ").strip()
                
                if not user_response:
                    print("⚠️  Пустой ответ, пропускаем...")
                    continue
                
                # Добавляем в историю
                conversation_history.append({
                    "role": "assistant",
                    "content": assistant_message
                })
                conversation_history.append({
                    "role": "user",
                    "content": user_response
                })
                
            except Exception as e:
                print(f"❌ Ошибка в диалоге: {e}")
                print("   Используем исходный текст")
                return text
        
        # Если достигли лимита - все равно задаем финальный вопрос
        if not final_question_asked:
            print("🤖 Система (финальный вопрос): Хотите еще что-то добавить или уточнить по изложенному?")
            print()
            user_response = input("💬 Ваш ответ: ").strip()
            
            if user_response and user_response.lower() not in ['нет', 'no', 'н', 'n']:
                # Добавляем дополнительную информацию
                conversation_history.append({
                    "role": "assistant",
                    "content": "Хотите еще что-то добавить или уточнить по изложенному?"
                })
                conversation_history.append({
                    "role": "user",
                    "content": user_response
                })
                
                # Генерируем SSML с учетом дополнительной информации
                ssml_request = "Все данные собраны. Сгенерируй финальный SSML-текст для презентации."
                conversation_history.append({
                    "role": "user",
                    "content": ssml_request
                })
                
                try:
                    response = client.messages.create(
                        model="claude-3-5-sonnet-20241022",
                        system=PRESENTATION_PROMPT,
                        messages=conversation_history,
                        max_tokens=2000,
                        temperature=0.7
                    )
                    assistant_message = response.content[0].text
                    ssml_text = extract_ssml_from_response(assistant_message)
                    if ssml_text:
                        print(f"✅ Получен финальный SSML-текст (задано вопросов: {questions_asked + 1})")
                        return ssml_text
                except:
                    pass
        
        print(f"⚠️  Достигнуто максимальное количество вопросов ({max_questions})")
        print(f"   Задано вопросов: {questions_asked}")
        print("   Используем исходный текст")
        return text
            
    except ImportError:
        print("❌ Модуль anthropic не установлен")
        print("   Установите: pip install anthropic")
        return text
    except Exception as e:
        print(f"❌ Ошибка при интерактивной обработке через Claude: {e}")
        print("   Используем исходный текст")
        return text


def enhance_text_with_openai(text: str, api_key: str) -> str:
    """Предобрабатывает текст через OpenAI API (одноразовый запрос)"""
    try:
        import openai
        
        print("🤖 Предобработка текста через OpenAI...")
        
        client = openai.OpenAI(api_key=api_key)
        
        # Формируем промпт
        user_prompt = f"""Исходные данные пользователя:

{text}

Создай профессиональный SSML-текст для презентации учебного заведения согласно инструкции выше."""
        
        # Вызываем API
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": PRESENTATION_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=2000,
            temperature=0.7
        )
        
        response_text = response.choices[0].message.content
        
        # Извлекаем SSML из ответа
        ssml_text = extract_ssml_from_response(response_text)
        
        if ssml_text:
            print("✅ Текст успешно обработан через OpenAI")
            return ssml_text
        else:
            print("⚠️  Не удалось извлечь SSML из ответа, используем исходный текст")
            return text
            
    except ImportError:
        print("❌ Модуль openai не установлен")
        print("   Установите: pip install openai")
        return text
    except Exception as e:
        print(f"❌ Ошибка при обработке через OpenAI: {e}")
        print("   Используем исходный текст")
        return text


def enhance_text_with_openai_interactive(text: str, api_key: str) -> str:
    """
    Предобрабатывает текст через OpenAI API с интерактивным диалогом
    
    Логика работы:
    1. Сначала проверяет, достаточно ли данных в исходном тексте
    2. Если достаточно - сразу генерирует SSML (0 вопросов)
    3. Если недостаточно - задает уточняющие вопросы
    4. Диалог заканчивается, когда система получает все данные и генерирует SSML
    5. Максимум 10 итераций (защита от бесконечного цикла)
    """
    try:
        import openai
        
        print("🤖 Интерактивная предобработка текста через OpenAI...")
        print("=" * 70)
        print("💬 Режим диалога: система проверит данные и задаст вопросы только если нужно")
        print("=" * 70)
        print()
        
        client = openai.OpenAI(api_key=api_key)
        
        # Начинаем диалог с проверки достаточности данных
        initial_prompt = f"""Исходные данные пользователя:

{text}

Проверь, достаточно ли данных для создания SSML-текста. 

Если данных достаточно - сразу сгенерируй SSML-текст (без вопросов).

Если данных недостаточно - задай первый уточняющий вопрос (только один вопрос за раз). 

Используй вежливое личное обращение, например: "Как Вас представить?" или "Как Ваше имя и должность?" вместо формальных вопросов."""
        
        messages = [
            {"role": "system", "content": PRESENTATION_PROMPT},
            {"role": "user", "content": initial_prompt}
        ]
        
        max_questions = 4  # Максимум 4 вопроса + 1 обязательный финальный = 5 всего
        iteration = 0
        questions_asked = 0
        final_question_asked = False
        
        while iteration < max_questions + 1:  # +1 для обязательного финального вопроса
            iteration += 1
            
            # Вызываем API
            try:
                # Если задано 4 вопроса - задаем обязательный финальный вопрос
                if questions_asked >= max_questions and not final_question_asked:
                    final_question_asked = True
                    assistant_message = "Хотите еще что-то добавить или уточнить по изложенному?"
                    print(f"🤖 Система (финальный вопрос): {assistant_message}")
                    print()
                    
                    user_response = input("💬 Ваш ответ: ").strip()
                    
                    if not user_response or user_response.lower() in ['нет', 'no', 'н', 'n', '']:
                        # Пользователь не хочет добавлять - генерируем SSML
                        messages.append({"role": "assistant", "content": assistant_message})
                        messages.append({"role": "user", "content": user_response if user_response else "нет"})
                        
                        # Запрашиваем генерацию SSML
                        ssml_request = "Все данные собраны. Сгенерируй финальный SSML-текст для презентации."
                        messages.append({"role": "user", "content": ssml_request})
                        
                        response = client.chat.completions.create(
                            model="gpt-4o",
                            messages=messages,
                            max_tokens=2000,
                            temperature=0.7
                        )
                        
                        assistant_message = response.choices[0].message.content
                        ssml_text = extract_ssml_from_response(assistant_message)
                        if ssml_text:
                            print(f"✅ Получен финальный SSML-текст (задано вопросов: {questions_asked + 1})")
                            return ssml_text
                    else:
                        # Пользователь хочет добавить - продолжаем диалог
                        messages.append({"role": "assistant", "content": assistant_message})
                        messages.append({"role": "user", "content": user_response})
                        continue
                
                response = client.chat.completions.create(
                    model="gpt-4o",
                    messages=messages,
                    max_tokens=1500,
                    temperature=0.7
                )
                
                assistant_message = response.choices[0].message.content
                
                # Проверяем, это финальный SSML или вопрос?
                if is_final_ssml_response(assistant_message) and not final_question_asked:
                    # Это финальный SSML текст (данных было достаточно)
                    ssml_text = extract_ssml_from_response(assistant_message)
                    if ssml_text:
                        if questions_asked == 0:
                            # Если данных было достаточно с самого начала - финальный вопрос не нужен
                            print("✅ Данных достаточно! SSML-текст сгенерирован без дополнительных вопросов.")
                            return ssml_text
                        else:
                            # Если были вопросы - задаем обязательный финальный вопрос перед генерацией
                            # Продолжаем дальше, чтобы задать финальный вопрос
                            pass
                
                # Это вопрос или запрос информации
                questions_asked += 1
                print(f"🤖 Система (вопрос {questions_asked}): {assistant_message}")
                print()
                
                # Получаем ответ пользователя
                user_response = input("💬 Ваш ответ: ").strip()
                
                if not user_response:
                    print("⚠️  Пустой ответ, пропускаем...")
                    continue
                
                # Добавляем в историю
                messages.append({"role": "assistant", "content": assistant_message})
                messages.append({"role": "user", "content": user_response})
                
            except Exception as e:
                print(f"❌ Ошибка в диалоге: {e}")
                print("   Используем исходный текст")
                return text
        
        # Если достигли лимита - все равно задаем финальный вопрос
        if not final_question_asked:
            print("🤖 Система (финальный вопрос): Хотите еще что-то добавить или уточнить по изложенному?")
            print()
            user_response = input("💬 Ваш ответ: ").strip()
            
            if user_response and user_response.lower() not in ['нет', 'no', 'н', 'n']:
                # Добавляем дополнительную информацию
                messages.append({"role": "assistant", "content": "Хотите еще что-то добавить или уточнить по изложенному?"})
                messages.append({"role": "user", "content": user_response})
                
                # Генерируем SSML с учетом дополнительной информации
                ssml_request = "Все данные собраны. Сгенерируй финальный SSML-текст для презентации."
                messages.append({"role": "user", "content": ssml_request})
                
                try:
                    response = client.chat.completions.create(
                        model="gpt-4o",
                        messages=messages,
                        max_tokens=2000,
                        temperature=0.7
                    )
                    assistant_message = response.choices[0].message.content
                    ssml_text = extract_ssml_from_response(assistant_message)
                    if ssml_text:
                        print(f"✅ Получен финальный SSML-текст (задано вопросов: {questions_asked + 1})")
                        return ssml_text
                except:
                    pass
        
        print(f"⚠️  Достигнуто максимальное количество вопросов ({max_questions})")
        print(f"   Задано вопросов: {questions_asked}")
        print("   Используем исходный текст")
        return text
            
    except ImportError:
        print("❌ Модуль openai не установлен")
        print("   Установите: pip install openai")
        return text
    except Exception as e:
        print(f"❌ Ошибка при интерактивной обработке через OpenAI: {e}")
        print("   Используем исходный текст")
        return text


def is_final_ssml_response(response_text: str) -> bool:
    """
    Определяет, является ли ответ финальным SSML текстом
    
    Проверяет различные индикаторы:
    - Наличие тега <speak>
    - Отсутствие вопросительных знаков (обычно вопросы заканчиваются на "?")
    - Наличие SSML тегов (<break>, <emphasis>)
    - Длина ответа (SSML обычно длиннее простого вопроса)
    """
    if not response_text:
        return False
    
    # Основной индикатор - наличие тега <speak>
    if "<speak>" in response_text.lower():
        return True
    
    # Дополнительные проверки
    has_ssml_tags = "<break" in response_text or "<emphasis" in response_text
    is_question = response_text.strip().endswith("?") or "?" in response_text[-50:]
    is_long_enough = len(response_text.strip()) > 200  # SSML обычно длиннее
    
    # Если есть SSML теги и это не вопрос - вероятно финальный ответ
    if has_ssml_tags and not is_question:
        return True
    
    # Если длинный ответ без вопроса и с SSML тегами
    if is_long_enough and has_ssml_tags:
        return True
    
    return False


def extract_ssml_from_response(response_text: str) -> str:
    """
    Извлекает SSML текст из ответа LLM
    
    Убирает markdown, комментарии, объяснения - оставляет только SSML
    """
    if not response_text:
        return None
    
    # Убираем markdown код блоки, если есть
    ssml_match = re.search(r'<speak>.*?</speak>', response_text, re.DOTALL | re.IGNORECASE)
    if ssml_match:
        return ssml_match.group(0)
    
    # Если нет тегов <speak>, ищем просто SSML теги
    if '<break' in response_text or '<emphasis' in response_text:
        # Обернем в <speak> если нет
        if not response_text.strip().startswith('<speak>'):
            return f"<speak>\n{response_text.strip()}\n</speak>"
        return response_text.strip()
    
    # Если ничего не найдено, возвращаем исходный текст
    return response_text.strip()


def generate_speech_with_custom_settings(
    text: str,
    voice_id: str = None,
    voice_name: str = None,
    output_file: str = None,
    output_dir: str = "./output",
    stability: float = None,
    similarity: float = None
) -> str:
    """
    Генерирует речь с возможностью настройки параметров голоса
    
    Для кастомных настроек нужно модифицировать core/generate_audio.py
    или использовать прямые запросы к API
    """
    # Определяем voice_id
    selected_voice_id = voice_id
    
    if voice_name and not selected_voice_id:
        selected_voice_id = get_voice_id_from_name(voice_name)
        if not selected_voice_id:
            return None
    
    if not selected_voice_id:
        selected_voice_id = os.environ.get("ELEVENLABS_VOICE_ID")
        if not selected_voice_id:
            print("❌ Ошибка: Voice ID не указан")
            print("   Укажите --voice-id или --voice-name, или установите ELEVENLABS_VOICE_ID в config/.env")
            return None
    
    # Если нужны кастомные настройки, используем прямой API запрос
    if stability is not None or similarity is not None:
        return generate_speech_direct_api(
            text=text,
            voice_id=selected_voice_id,
            output_file=output_file,
            output_dir=output_dir,
            stability=stability or 0.5,
            similarity=similarity or 0.75
        )
    
    # Используем стандартную функцию
    import time
    audio_title = f"speech_{int(time.time())}"
    
    audio_path = generate_audio_with_elevenlabs(
        script_text=text,
        output_dir=output_dir,
        audio_title=audio_title,
        enable_audio_cutting=False,
        voice_id=selected_voice_id
    )
    
    if audio_path and output_file:
        # Переименовываем файл если указан output_file
        output_path = Path(output_dir) / output_file
        if not output_path.suffix:
            output_path = output_path.with_suffix('.mp3')
        
        Path(audio_path).rename(output_path)
        return str(output_path)
    
    return audio_path


def generate_speech_direct_api(
    text: str,
    voice_id: str,
    output_file: str = None,
    output_dir: str = "./output",
    stability: float = 0.5,
    similarity: float = 0.75
) -> str:
    """Генерирует речь через прямой API запрос с кастомными настройками"""
    import requests
    import time
    
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        print("❌ ELEVENLABS_API_KEY не найден в переменных окружения")
        return None
    
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": api_key,
        "User-Agent": "PROMME-Video-Generator/1.0"
    }
    
    data = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": stability,
            "similarity_boost": similarity
        }
    }
    
    try:
        print(f"🎵 Генерация речи...")
        print(f"   Voice ID: {voice_id}")
        print(f"   Stability: {stability}, Similarity: {similarity}")
        
        response = requests.post(url, json=data, headers=headers, stream=True, timeout=300)
        response.raise_for_status()
        
        # Создаем выходную директорию
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Определяем имя файла
        if output_file:
            output_path = Path(output_dir) / output_file
            if not output_path.suffix:
                output_path = output_path.with_suffix('.mp3')
        else:
            timestamp = int(time.time())
            output_path = Path(output_dir) / f"speech_{timestamp}.mp3"
        
        # Сохраняем аудио
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        file_size = output_path.stat().st_size
        print(f"✅ Аудио создано: {output_path}")
        print(f"   Размер: {file_size:,} байт")
        
        return str(output_path)
        
    except requests.exceptions.HTTPError as e:
        print(f"❌ Ошибка API: {e}")
        if hasattr(e.response, 'text'):
            print(f"   Ответ: {e.response.text[:200]}")
        return None
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(
        description='Генерация речи из текста с выбором голоса',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:

1. Базовое использование (голос из .env):
   python generate_speech.py --text "Привет! Это тестовое аудио."

2. С выбором голоса по имени:
   python generate_speech.py --text "Привет!" --voice-name Sarah

3. С выбором голоса по ID:
   python generate_speech.py --text "Привет!" --voice-id EXAVITQu4vr4xnSDxMaL

4. Из файла:
   python generate_speech.py --text-file examples/driver.txt

5. С предобработкой через LLM (генерация профессионального SSML):
   python generate_speech.py --text-file data.txt --enhance

6. С интерактивным диалогом (система задаст уточняющие вопросы):
   python generate_speech.py --text-file data.txt --enhance --interactive

7. С предобработкой через OpenAI (вместо Claude):
   python generate_speech.py --text-file data.txt --enhance --use-openai

8. С настройками голоса:
   python generate_speech.py --text "Привет!" --stability 0.7 --similarity 0.8

9. С указанием выходного файла:
   python generate_speech.py --text "Привет!" --output my_audio.mp3

10. Просмотр доступных голосов:
    python generate_speech.py --list-voices
        """
    )
    
    # Специальный параметр для списка голосов
    parser.add_argument('--list-voices', action='store_true', 
                       help='Показать список доступных голосов и выйти')
    
    # Группа для текста
    text_group = parser.add_mutually_exclusive_group(required=False)
    text_group.add_argument('--text', type=str, help='Текст для озвучки')
    text_group.add_argument('--text-file', type=str, help='Путь к файлу с текстом')
    
    # Параметры для выбора голоса
    voice_group = parser.add_mutually_exclusive_group(required=False)
    voice_group.add_argument('--voice-id', type=str, 
                            help='Voice ID ElevenLabs (например: EXAVITQu4vr4xnSDxMaL)')
    voice_group.add_argument('--voice-name', type=str, 
                            help='Имя голоса из библиотеки (например: Sarah)')
    
    # Опциональные параметры
    parser.add_argument('--output', type=str, 
                       help='Имя выходного файла (по умолчанию: speech_TIMESTAMP.mp3)')
    parser.add_argument('--output-dir', type=str, default='./output',
                       help='Папка для сохранения (по умолчанию: ./output)')
    parser.add_argument('--stability', type=float,
                       help='Стабильность голоса (0.0-1.0, по умолчанию: 0.5)')
    parser.add_argument('--similarity', type=float,
                       help='Похожесть на оригинал (0.0-1.0, по умолчанию: 0.75)')
    parser.add_argument('--enhance', action='store_true',
                       help='Предобработать текст через LLM для генерации профессионального SSML')
    parser.add_argument('--interactive', action='store_true',
                       help='Интерактивный режим: система задаст уточняющие вопросы (требует --enhance)')
    parser.add_argument('--use-openai', action='store_true',
                       help='Использовать OpenAI вместо Claude (если доступны оба). По умолчанию: Claude приоритет')
    
    args = parser.parse_args()
    
    # Если запрошен список голосов
    if args.list_voices:
        list_available_voices()
        sys.exit(0)
    
    # Проверяем наличие текста
    if not args.text and not args.text_file:
        parser.error("Требуется --text или --text-file (используйте --list-voices для просмотра голосов)")
    
    # Загружаем текст
    if args.text:
        text = args.text
    else:
        # Пробуем разные пути для файла
        text_file_path = args.text_file
        if not os.path.exists(text_file_path):
            alt_path = script_dir / text_file_path
            if alt_path.exists():
                text_file_path = str(alt_path)
            else:
                print(f"❌ Файл не найден: {args.text_file}")
                sys.exit(1)
        
        try:
            with open(text_file_path, 'r', encoding='utf-8') as f:
                text = f.read().strip()
        except Exception as e:
            print(f"❌ Ошибка при чтении файла: {e}")
            sys.exit(1)
    
    if not text or not text.strip():
        print("❌ Ошибка: Текст пустой")
        sys.exit(1)
    
    print("=" * 70)
    print("ГЕНЕРАЦИЯ РЕЧИ")
    print("=" * 70)
    print()
    print(f"📝 Исходный текст ({len(text)} символов):")
    print(f"   {text[:100]}{'...' if len(text) > 100 else ''}")
    print()
    
    # Предобработка через LLM если запрошено
    if args.enhance:
        if args.interactive:
            print("💡 Режим: ИНТЕРАКТИВНЫЙ ДИАЛОГ")
            print("   Система будет задавать уточняющие вопросы для создания SSML-текста")
            print()
        else:
            print("💡 Режим: ОДНОРАЗОВАЯ ОБРАБОТКА")
            print("   Текст будет обработан одним запросом без диалога")
            print()
        
        text = enhance_text_with_llm(text, use_openai=args.use_openai, interactive=args.interactive)
        print()
        print(f"📝 Обработанный текст ({len(text)} символов):")
        print(f"   {text[:200]}{'...' if len(text) > 200 else ''}")
        print()
    elif args.interactive:
        print("⚠️  --interactive требует --enhance")
        print("   Используйте: --enhance --interactive")
        sys.exit(1)
    
    # Генерируем речь
    audio_path = generate_speech_with_custom_settings(
        text=text,
        voice_id=args.voice_id,
        voice_name=args.voice_name,
        output_file=args.output,
        output_dir=args.output_dir,
        stability=args.stability,
        similarity=args.similarity
    )
    
    if audio_path:
        print()
        print("=" * 70)
        print("✅ УСПЕХ!")
        print("=" * 70)
        print(f"📁 Файл сохранен: {os.path.abspath(audio_path)}")
        print("=" * 70)
    else:
        print()
        print("=" * 70)
        print("❌ ОШИБКА: Не удалось создать аудио")
        print("=" * 70)
        sys.exit(1)


if __name__ == "__main__":
    main()

