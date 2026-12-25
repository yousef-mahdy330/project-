import json

from django.db import migrations

PRODUCTS = r"""
[
 {
  "id": 1,
  "name": "Smartphone 128GB",
  "price": 8999,
  "category": "Phones & Tablets",
  "image": "images/products/smartphone.jpg",
  "rating": 4.5,
  "stock": 12,
  "description": "A fast, everyday smartphone with a bright display and a camera that handles low light well. Comfortable for a full day of use.",
  "specifications": [
   "128GB storage",
   "6.5-inch display",
   "50MP main camera",
   "5000mAh battery"
  ]
 },
 {
  "id": 2,
  "name": "Tablet 10-inch",
  "price": 6499,
  "category": "Phones & Tablets",
  "image": "images/products/tablet.jpg",
  "rating": 4.3,
  "stock": 8,
  "description": "A lightweight tablet for reading, streaming and note taking, with a sharp screen and long battery life.",
  "specifications": [
   "10.1-inch display",
   "64GB storage",
   "Wi-Fi",
   "Up to 12 hours of battery"
  ]
 },
 {
  "id": 3,
  "name": "Laptop 15.6-inch",
  "price": 24999,
  "category": "Laptops",
  "image": "images/products/laptop.jpg",
  "rating": 4.4,
  "stock": 5,
  "description": "A reliable all-round laptop for study and work, with enough power for multitasking and a full-size keyboard.",
  "specifications": [
   "15.6-inch Full HD display",
   "16GB RAM",
   "512GB SSD",
   "Windows"
  ]
 },
 {
  "id": 4,
  "name": "Ultrabook 14-inch",
  "price": 32999,
  "category": "Laptops",
  "image": "images/products/ultrabook.jpg",
  "rating": 4.7,
  "stock": 3,
  "description": "A thin and light laptop built for people on the move, with a premium finish and all-day battery.",
  "specifications": [
   "14-inch display",
   "16GB RAM",
   "1TB SSD",
   "1.2kg weight"
  ]
 },
 {
  "id": 5,
  "name": "Wireless Headphones",
  "price": 1299,
  "category": "Audio",
  "image": "images/products/headphones.jpg",
  "rating": 4.6,
  "stock": 25,
  "description": "Over-ear headphones with deep bass, active noise cancelling and soft ear cushions for long listening sessions.",
  "specifications": [
   "Bluetooth 5.3",
   "Noise cancelling",
   "30 hours of battery",
   "Foldable design"
  ]
 },
 {
  "id": 6,
  "name": "Bluetooth Speaker",
  "price": 899,
  "category": "Audio",
  "image": "images/products/speaker.jpg",
  "rating": 4.4,
  "stock": 18,
  "description": "A portable speaker with loud, clear sound that goes anywhere. Splash resistant, so it handles the pool or the beach.",
  "specifications": [
   "Bluetooth 5.0",
   "12 hours of battery",
   "Water resistant",
   "Built-in microphone"
  ]
 },
 {
  "id": 7,
  "name": "True Wireless Earbuds",
  "price": 799,
  "category": "Audio",
  "image": "images/products/earbuds.jpg",
  "rating": 4.2,
  "stock": 30,
  "description": "Compact earbuds with a secure fit and a charging case, good for the commute or the gym.",
  "specifications": [
   "Bluetooth 5.2",
   "6 hours per charge",
   "24 hours with case",
   "Touch controls"
  ]
 },
 {
  "id": 8,
  "name": "Smartwatch",
  "price": 2499,
  "category": "Wearables",
  "image": "images/products/smartwatch.jpg",
  "rating": 4.5,
  "stock": 14,
  "description": "Track your activity, sleep and heart rate, and see your notifications on your wrist.",
  "specifications": [
   "1.7-inch AMOLED display",
   "Heart rate monitor",
   "GPS",
   "5-day battery"
  ]
 },
 {
  "id": 9,
  "name": "Fitness Band",
  "price": 749,
  "category": "Wearables",
  "image": "images/products/fitness-band.jpg",
  "rating": 4.1,
  "stock": 40,
  "description": "A slim band that counts steps, tracks sleep and workouts, and lasts for weeks between charges.",
  "specifications": [
   "Step and sleep tracking",
   "14-day battery",
   "Water resistant",
   "Heart rate monitor"
  ]
 },
 {
  "id": 10,
  "name": "Power Bank 20000mAh",
  "price": 599,
  "category": "Accessories",
  "image": "images/products/power-bank.jpg",
  "rating": 4.5,
  "stock": 22,
  "description": "Charge your phone several times over with a single power bank. Two ports let you charge two devices at once.",
  "specifications": [
   "20000mAh capacity",
   "USB-C and USB-A ports",
   "Fast charging",
   "Charge indicator"
  ]
 },
 {
  "id": 11,
  "name": "USB-C Fast Charger",
  "price": 349,
  "category": "Accessories",
  "image": "images/products/charger.jpg",
  "rating": 4.3,
  "stock": 50,
  "description": "A compact fast charger that powers up phones and tablets in a fraction of the usual time.",
  "specifications": [
   "30W output",
   "USB-C port",
   "Compact design",
   "Over-heat protection"
  ]
 },
 {
  "id": 12,
  "name": "Wireless Mouse",
  "price": 299,
  "category": "Accessories",
  "image": "images/products/mouse.jpg",
  "rating": 4.2,
  "stock": 35,
  "description": "A quiet, comfortable mouse that connects with a tiny USB receiver and runs for months on one battery.",
  "specifications": [
   "2.4GHz wireless",
   "1600 DPI",
   "Silent clicks",
   "12-month battery"
  ]
 },
 {
  "id": 13,
  "name": "Mechanical Keyboard",
  "price": 1199,
  "category": "Accessories",
  "image": "images/products/keyboard.jpg",
  "rating": 4.6,
  "stock": 9,
  "description": "A mechanical keyboard with satisfying keys and backlighting, built for long typing and gaming sessions.",
  "specifications": [
   "Mechanical switches",
   "RGB backlight",
   "Full-size layout",
   "USB-C cable"
  ]
 },
 {
  "id": 14,
  "name": "1080p Webcam",
  "price": 849,
  "category": "Accessories",
  "image": "images/products/webcam.jpg",
  "rating": 4,
  "stock": 0,
  "description": "A plug-and-play webcam with a clear picture and a built-in microphone for calls and classes.",
  "specifications": [
   "1080p at 30fps",
   "Built-in microphone",
   "Auto light correction",
   "USB plug and play"
  ]
 }
]
"""


def seed(apps, schema_editor):
    Product = apps.get_model("store", "Product")
    for row in json.loads(PRODUCTS):
        Product.objects.update_or_create(id=row.pop("id"), defaults=row)


class Migration(migrations.Migration):
    dependencies = [("store", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
