import json
import xml.etree.ElementTree as ET

class RestaurantError(Exception):
    pass

class MenuError(RestaurantError):
    pass

class OrderError(RestaurantError):
    pass

class FileFormatError(RestaurantError):
    pass

class MenuItem:

    def __init__(self, item_id, name, price, category):
        self.id = item_id
        self.name = name
        self.price = price
        self.category = category

    def to_dict(self):
        """словарь"""
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "category": self.category
        }


class Menu:

    def __init__(self):
        self.items = []

    def add_item(self, item):

        for existing_item in self.items:
            if existing_item.id == item.id:
                raise MenuError("Блюдо с таким ID уже существует!")
        self.items.append(item)

    def get_item(self, item_id):
        """Поиск блюда по ID."""
        for item in self.items:
            if item.id == item_id:
                return item
        raise MenuError("Блюдо не найдено!")

    def to_list(self):
        """Преобразование меню в список словарей."""
        return [item.to_dict() for item in self.items]


class Table:

    def __init__(self, number, seats, status="free"):
        self.number = number
        self.seats = seats
        self.status = status

    def to_dict(self):
        return {
            "number": self.number,
            "seats": self.seats,
            "status": self.status
        }


class OrderItem:
    """Класс позиции заказа (блюдо + количество)."""

    def __init__(self, dish_id, quantity):
        self.dish_id = dish_id
        self.quantity = quantity

    def to_dict(self):
        return {
            "dish_id": self.dish_id,
            "quantity": self.quantity
        }


class Order:

    def __init__(self, order_id, table_number):
        self.id = order_id
        self.table_number = table_number
        self.items = []
        self.status = "new"

    def add_item(self, order_item):
        """Добавление позиции в заказ"""
        self.items.append(order_item)

    def calculate_total(self, menu):
        total = 0
        for item in self.items:
            dish = menu.get_item(item.dish_id)
            total += dish.price * item.quantity
        return total

    def to_dict(self):
        return {
            "id": self.id,
            "table_number": self.table_number,
            "status": self.status,
            "items": [item.to_dict() for item in self.items]
        }


class Restaurant:
    """Главный класс ресторана"""

    def __init__(self, name):
        self.name = name
        self.menu = Menu()
        self.tables = []
        self.orders = []

    def add_table(self, table):
        self.tables.append(table)

    def create_order(self, order):
        for existing_order in self.orders:
            if existing_order.id == order.id:
                raise OrderError("Заказ с таким ID уже существует!")

        for table in self.tables:
            if table.number == order.table_number:
                self.orders.append(order)
                return

        raise OrderError("Столик не найден!")

    def pay_order(self, order_id):
        for order in self.orders:
            if order.id == order_id:
                order.status = "paid"
                return
        raise OrderError("Заказ не найден!")

    def to_dict(self):
        """Преобразование ресторана в словарь"""
        return {
            "name": self.name,
            "menu": self.menu.to_list(),
            "tables": [table.to_dict() for table in self.tables],
            "orders": [order.to_dict() for order in self.orders]
        }


def save_json(restaurant, file_name):
    try:
        with open(file_name, "w", encoding="utf-8") as file:
            json.dump({"restaurant": restaurant.to_dict()},
                      file, ensure_ascii=False, indent=4)
    except Exception as error:
        raise FileFormatError(error)


def load_json(file_name):
    """Загрузка данных из JSON файла"""
    try:
        with open(file_name, "r", encoding="utf-8") as file:
            json.load(file)
    except Exception as error:
        raise FileFormatError(error)


def save_xml(restaurant, file_name):
    root = ET.Element("restaurant")
    root.set("name", restaurant.name)

    menu_element = ET.SubElement(root, "menu")
    for item in restaurant.menu.items:
        item_element = ET.SubElement(menu_element, "item")
        item_element.set("id", str(item.id))
        ET.SubElement(item_element, "name").text = item.name
        ET.SubElement(item_element, "price").text = str(item.price)
        ET.SubElement(item_element, "category").text = item.category

    tables_element = ET.SubElement(root, "tables")
    for table in restaurant.tables:
        table_element = ET.SubElement(tables_element, "table")
        table_element.set("number", str(table.number))
        table_element.set("seats", str(table.seats))
        table_element.set("status", table.status)

    orders_element = ET.SubElement(root, "orders")
    for order in restaurant.orders:
        order_element = ET.SubElement(orders_element, "order")
        order_element.set("id", str(order.id))
        order_element.set("table_number", str(order.table_number))
        order_element.set("status", order.status)

    tree = ET.ElementTree(root)
    tree.write(file_name, encoding="utf-8", xml_declaration=True)


def demo():
    print("=== СОЗДАНИЕ РЕСТОРАНА ===")
    restaurant = Restaurant("Python Cafe")

    print("=== ДОБАВЛЕНИЕ МЕНЮ ===")
    restaurant.menu.add_item(MenuItem(1, "Пицца", 600, "Main"))
    restaurant.menu.add_item(MenuItem(2, "Кофе", 150, "Drinks"))

    print("=== ДОБАВЛЕНИЕ СТОЛИКОВ ===")
    restaurant.add_table(Table(1, 4))

    print("=== СОЗДАНИЕ ЗАКАЗА ===")
    order = Order(101, 1)
    order.add_item(OrderItem(1, 2))
    order.add_item(OrderItem(2, 2))

    try:
        restaurant.create_order(order)
        print("Сумма заказа:", order.calculate_total(restaurant.menu))
        restaurant.pay_order(101)
        print("Заказ оплачен.")
    except OrderError as error:
        print("Ошибка:", error)

    print("=== СОХРАНЕНИЕ ФАЙЛОВ ===")
    save_json(restaurant, "restaurant.json")
    save_xml(restaurant, "restaurant.xml")
    print("Файлы успешно сохранены.")


if __name__ == "__main__":
    demo()
