from pprint import pprint
import csv
import re

# читаем адресную книгу в формате CSV в список contacts_list
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

# TODO 1: выполните пункты 1-3 ДЗ

def format_phone(phone):
    """Приводит телефон к формату +7(999)999-99-99 или +7(999)999-99-99 доб.9999"""
    # Убираем все нецифровые символы, кроме добавочного номера
    phone = str(phone)
    
    # Паттерн для основного номера и добавочного
    pattern = r'(\+7|8)?\s*\(?(\d{3})\)?[\s-]*(\d{3})[\s-]*(\d{2})[\s-]*(\d{2})'
    extension_pattern = r'.*?(доб\.?\s*(\d+)).*'
    
    # Ищем добавочный номер
    extension_match = re.search(extension_pattern, phone)
    extension = extension_match.group(2) if extension_match else None
    
    # Ищем основной номер
    match = re.search(pattern, phone)
    if match:
        formatted_phone = f"+7({match.group(2)}){match.group(3)}-{match.group(4)}-{match.group(5)}"
        if extension:
            formatted_phone += f" доб.{extension}"
        return formatted_phone
    
    return phone

def process_contacts(contacts):
    """Обрабатывает контакты: форматирует ФИО и телефоны"""
    processed_contacts = []
    
    for contact in contacts:
        # Обрабатываем ФИО (первые три элемента)
        name_parts = []
        for i in range(3):
            if contact[i]:
                name_parts.extend(contact[i].split())
        
        # Заполняем ФИО (если частей меньше 3, остальные остаются пустыми)
        lastname = name_parts[0] if len(name_parts) > 0 else ""
        firstname = name_parts[1] if len(name_parts) > 1 else ""
        surname = name_parts[2] if len(name_parts) > 2 else ""
        
        # Форматируем телефон
        phone = format_phone(contact[5])
        
        # Создаем новый контакт с отформатированными данными
        new_contact = [
            lastname,
            firstname,
            surname,
            contact[3],  # organization
            contact[4],  # position
            phone,       # formatted phone
            contact[6]   # email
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
            
        key = (contact[0], contact[1])  # ключ: (Фамилия, Имя)
        
        if key in merged_dict:
            # Объединяем данные существующего контакта с новыми
            existing_contact = merged_dict[key]
            for i in range(len(contact)):
                if contact[i] and not existing_contact[i]:
                    existing_contact[i] = contact[i]
        else:
            # Добавляем новый контакт
            merged_dict[key] = contact.copy()
    
    # Возвращаем список контактов, начиная с заголовка
    result = [contacts[0]]  # заголовок
    result.extend(merged_dict.values())
    return result

# Обрабатываем контакты
processed_contacts = process_contacts(contacts_list)

# Объединяем дубликаты
final_contacts = merge_duplicates(processed_contacts)

# Заменяем исходный список обработанными данными
contacts_list = final_contacts

print("Обработанные контакты:")
pprint(contacts_list)

# TODO 2: сохраните получившиеся данные в другой файл
with open("phonebook.csv", "w", encoding="utf-8", newline='') as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(contacts_list)

print("Данные успешно сохранены в файл phonebook.csv")