'''
Object oriented programming is a programing technique in which
a class is created and to use its methods and its attributes
we have to create an object of it
'''

'''
Construction is a method that is intialized first when the
object of that particular class is created

'''

class Restaurant:
    def __init__(self, food_items, quantity, upi_id):
        self.food_items = food_items #shared attributes
        self.__upi_id = upi_id# private attribute
        self.quantity = quantity #shared attributes
        print(f"Upi id is {self.__upi_id}")

    def cooked(self):
        print(f"{self.food_items} has been cooked")


amritesh = Restaurant("Dosa", 2, "kt344442")

sanika = Restaurant("Biryani", 1,"rt344442")

chaitanya = Restaurant("Fried Rice", 1, "rt34532")

print(chaitanya.food_items)

print(sanika.food_items)
print(sanika.quantity)


import mysql.connector
from mysql.connector import Error
from datetime import datetime, date
from config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME


connection = mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database="superstore",
                port  = 3307
            )

cursor = connection.cursor()
today = datetime.now().strftime("%Y%m%d")

sql = "Select Count(*) as cnt from superstore where CustomerName = %s"

cursor.execute(sql,("Claire Gute",))

count = cursor.fetchone()[0]

print(count)

print(f"INV-{today}-{count + 1:03d}")


print(f"{34:05d}")