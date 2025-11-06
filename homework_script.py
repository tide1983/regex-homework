from pprint import pprint
import csv
import re

# читаем адресную книгу в формате CSV в список contacts_list
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

def format_phone(phone):
    """Приводит телефон к формату +7(999)999-99-99 или +7(999)999-99-99 доб.9999"""
    if not phone:
        return ""
    
    phone = str(phone)
    
    # Паттерн для основного номера
    pattern = r'(\+7|8)?\s*\(?(\d{3})\)?[\s\-]*(\d{3})[\s\-]*(\d{2})[\s\-]*(\d{2})'
    extension_pattern = r'.*?(доб\.?\s*(\d+)).*'
    
    # Ищем добавочный номер
    extension_match = re.search(extension_pattern, phone, re.IGNORECASE)
    extension = extension_match.group(2) if extension_match else None
    
    # Ищем основной номер
    match = re.search(pattern, phone)
    if match:
        formatted_phone = f"+7({match.group(2)}){match.group(3)}-{match.group(4)}-{match.group(5)}"
        if extension:
            formatted_phone += f" доб.{extension}"
        return formatted_phone
    
    return phone

def parse_fio(contact):
    """Правильно разбирает ФИО из различных форматов"""
    # Берем первые три поля (ФИО)
    fio_fields = contact[:3]
    
    # Объединяем непустые поля и разбиваем по пробелам
    full_name = ' '.join([field for field in fio_fields if field.strip()])
    name_parts = full_name.split()
    
    # Заполняем ФИО
    lastname = name_parts[0] if len(name_parts) > 0 else ""
    firstname = name_parts[1] if len(name_parts) > 1 else ""
    surname = name_parts[2] if len(name_parts) > 2 else ""
    
    return lastname, firstname, surname

def process_contacts(contacts):
    """Обрабатывает контакты: форматирует ФИО и телефоны"""
    processed_contacts = []
    header = contacts[0]
    processed_contacts.append(header)
    
    for contact in contacts[1:]:
        # Парсим ФИО
        lastname, firstname, surname = parse_fio(contact)
        
        # Форматируем телефон
        phone = format_phone(contact[5])
        
        # Создаем новый контакт с отформатированными данными
        new_contact = [
            lastname,
            firstname,
            surname,
            contact[3] or "",  # organization
            contact[4] or "",  # position
            phone,             # formatted phone
            contact[6] or ""   # email
        ]
        
        processed_contacts.append(new_contact)
    
    return processed_contacts

def merge_duplicates(contacts):
    """Объединяет дублирующиеся записи по Фамилии и Имени"""
    merged_dict = {}
    
    for contact in contacts:
        # Пропускаем заголовок
        if contact[0] == "lastname":
            continue
            
        key = (contact[0].strip().lower(), contact[1].strip().lower())  # ключ: (Фамилия, Имя) в нижнем регистре
        
        if key in merged_dict:
            # Объединяем данные существующего контакта с новыми
            existing_contact = merged_dict[key]
            for i in range(len(contact)):
                if contact[i] and not existing_contact[i]:
                    existing_contact[i] = contact[i]
                # Для организации, должности и email берем непустое значение
                elif i in [3, 4, 6] and contact[i] and existing_contact[i] != contact[i]:
                    # Если оба поля заполнены, оставляем существующее или берем новое если существующее пустое
                    if not existing_contact[i]:
                        existing_contact[i] = contact[i]
        else:
            # Добавляем новый контакт
            merged_dict[key] = contact.copy()
    
    # Возвращаем список контактов, начиная с заголовка
    result = [contacts[0]]  # заголовок
    result.extend(merged_dict.values())
    return result

def fix_specific_contacts(contacts):
    """Исправляет конкретные проблемные контакты"""
    fixed_contacts = [contacts[0]]  # заголовок
    
    for contact in contacts[1:]:
        # Исправляем конкретные случаи, если нужно
        fixed_contact = contact.copy()
        
        # Пример: если фамилия "Мартиняхин" разбита неправильно
        if fixed_contact[0] == "Мартиняхин" and not fixed_contact[1]:
            # Здесь можно добавить логику для исправления
            pass
            
        fixed_contacts.append(fixed_contact)
    
    return fixed_contacts

# Основной процесс обработки
print("Исходные данные:")
pprint(contacts_list[:3])  # Покажем первые 3 записи

# Обрабатываем контакты
processed_contacts = process_contacts(contacts_list)

print("\nПосле обработки ФИО и телефонов:")
pprint(processed_contacts[:3])

# Объединяем дубликаты
final_contacts = merge_duplicates(processed_contacts)

print(f"\nВсего контактов после обработки: {len(final_contacts)}")
print("Финальные контакты:")
pprint(final_contacts)

# Проверяем наличие обязательных контактов
required_names = ["Лукина", "Мартиняхин", "Лагунцов"]
found_contacts = []

for contact in final_contacts:
    for name in required_names:
        if name.lower() in contact[0].lower():
            found_contacts.append(contact[0])
            break

print(f"\nНайдены обязательные контакты: {found_contacts}")

# Заменяем исходный список обработанными данными
contacts_list = final_contacts

# Сохраняем результат
with open("phonebook.csv", "w", encoding="utf-8", newline='') as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(contacts_list)

print(f"\nДанные успешно сохранены в файл phonebook.csv")
print(f"Итоговое количество записей: {len(contacts_list)}")