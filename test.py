import os

from customer import Customer
from customer_rep_base import CustomerRepBase
from customer_rep_file_decorator import CustomerRepFileQueryDecorator

# Тестовые данные
data = {"inn": "7707083893", "name": "ООО Тест", "address": "Москва", "phone": "+79990000000", "contact_person": "Иван"}

print("--- 1. Работа с JSON через единый класс ---")
repo = CustomerRepBase("test.json")
c1 = Customer(data)
repo.add(c1)
print(f"✅ Добавлено в JSON: {c1.name}. Всего: {repo.get_count()}")

print("\n--- 2. Конвертация JSON -> YAML в одну строку ---")
# Просто передаем желаемый формат и путь в save_all!
repo.save_all(target_format="yaml", target_filepath="test.yaml")
print("✅ Данные успешно сконвертированы и сохранены в YAML")

print("\n--- 3. Проверка YAML ---")
repo_yaml = CustomerRepBase("test.yaml")
print(f"✅ Прочитано из YAML: {repo_yaml.get_count()} записей. Первая: {repo_yaml._customers[0].name}")

print("\n--- 4. Декоратор файлового репозитория: фильтр и сортировка (п. 8**) ---")
file_repo = CustomerRepFileQueryDecorator(CustomerRepBase("test.json"))
print(f"Всего записей: {file_repo.get_count()}")
print(f"С фильтром по адресу 'Москва': {file_repo.get_count(filter_by={'address': 'Москва'})}")
print("Страница: фильтр по адресу, сортировка по name (по убыванию):")
for short in file_repo.get_k_n_short_list(
    k=5, n=0, filter_by={"address": "Москва"}, sort_by="name", descending=True
):
    print(f"  {short}")

print("\n--- 5. Декоратор репозитория БД: фильтр и сортировка (п. 7*) ---")
try:
    from customer_rep_db_adapter import CustomerRepDbAdapter
    from customer_rep_db_decorator import CustomerRepDbQueryDecorator
except ImportError:
    print("⚠️ psycopg2 не установлен - демонстрация работы с БД пропущена")
else:
    db_repo = CustomerRepDbQueryDecorator(CustomerRepDbAdapter())
    print(f"Всего записей в БД: {db_repo.get_count()}")
    print(f"С фильтром по адресу 'Москва': {db_repo.get_count(filter_by={'address': 'Москва'})}")
    print("Первые 5 записей, сортировка по name:")
    for short in db_repo.get_k_n_short_list(k=5, n=0, sort_by="name"):
        print(f"  {short}")

# Уборка тестовых файлов
# for f in ["test.json", "test.yaml"]:
#     if os.path.exists(f): os.remove(f)
