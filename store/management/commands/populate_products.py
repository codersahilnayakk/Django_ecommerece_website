"""
Django management command to populate the database with sample electronic products.
Usage: python manage.py populate_products
"""
from django.core.management.base import BaseCommand
from django.core.files import File
from django.core.files.temp import NamedTemporaryFile
from store.models import Category, Product
from decimal import Decimal
import requests
import os
from urllib.parse import urlparse


class Command(BaseCommand):
    help = 'Populates the database with 50+ sample electronic products'
    
    def download_image(self, url, product_name):
        """Download image from URL and return a File object"""
        try:
            response = requests.get(url, timeout=10, stream=True)
            response.raise_for_status()
            
            # Create a temporary file
            img_temp = NamedTemporaryFile(delete=True, suffix='.jpg')
            img_temp.write(response.content)
            img_temp.flush()
            
            # Create a Django File object
            return File(img_temp, name=f"{product_name.replace(' ', '_')}.jpg")
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'Failed to download image for {product_name}: {str(e)}'))
            return None

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting to populate products...'))
        
        # Create categories if they don't exist
        categories_data = [
            'Mobile Phones',
            'Laptops',
            'Smartwatches',
            'Cameras',
            'Headphones',
            'Accessories'
        ]
        
        category_objects = {}
        for cat_name in categories_data:
            category, created = Category.objects.get_or_create(name=cat_name)
            category_objects[cat_name] = category
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created category: {cat_name}'))
        
        # Product data
        products_data = [
            # Mobile Phones (10 products)
            {
                'name': 'iPhone 15 Pro Max',
                'description': 'Latest iPhone with A17 Pro chip, 256GB storage, titanium design, and advanced camera system with 5x optical zoom.',
                'category': 'Mobile Phones',
                'price': Decimal('1199.99'),
                'stock': 25,
                'image_url': 'https://images.unsplash.com/photo-1592899677977-9c10ca588bbd?w=800&h=800&fit=crop'
            },
            {
                'name': 'Samsung Galaxy S24 Ultra',
                'description': 'Premium Android flagship with Snapdragon 8 Gen 3, 256GB storage, S Pen support, and 200MP camera.',
                'category': 'Mobile Phones',
                'price': Decimal('1099.99'),
                'stock': 30,
                'image_url': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=800&h=800&fit=crop'
            },
            {
                'name': 'Google Pixel 8 Pro',
                'description': 'AI-powered smartphone with Tensor G3 chip, 128GB storage, exceptional camera with Magic Eraser, and 7 years of updates.',
                'category': 'Mobile Phones',
                'price': Decimal('899.99'),
                'stock': 20,
                'image_url': 'https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb?w=800&h=800&fit=crop'
            },
            {
                'name': 'OnePlus 12',
                'description': 'Flagship killer with Snapdragon 8 Gen 3, 256GB storage, 100W fast charging, and OxygenOS.',
                'category': 'Mobile Phones',
                'price': Decimal('799.99'),
                'stock': 35,
                'image_url': 'https://images.unsplash.com/photo-1556656793-08538906a9f8?w=800&h=800&fit=crop'
            },
            {
                'name': 'Xiaomi 14 Pro',
                'description': 'Premium device with Snapdragon 8 Gen 3, 256GB storage, Leica camera system, and 120W charging.',
                'category': 'Mobile Phones',
                'price': Decimal('749.99'),
                'stock': 28,
                'image_url': 'https://images.unsplash.com/photo-1601972602237-8c79241f468d?w=800&h=800&fit=crop'
            },
            {
                'name': 'iPhone 14',
                'description': 'Reliable iPhone with A15 Bionic chip, 128GB storage, dual camera system, and all-day battery life.',
                'category': 'Mobile Phones',
                'price': Decimal('699.99'),
                'stock': 40,
                'image_url': 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=800&h=800&fit=crop'
            },
            {
                'name': 'Samsung Galaxy A54',
                'description': 'Mid-range smartphone with Exynos 1380, 128GB storage, 50MP camera, and 5G connectivity.',
                'category': 'Mobile Phones',
                'price': Decimal('449.99'),
                'stock': 50,
                'image_url': 'https://images.unsplash.com/photo-1574944985070-8f3ebc6b79d2?w=800&h=800&fit=crop'
            },
            {
                'name': 'Motorola Edge 40',
                'description': 'Affordable flagship with MediaTek Dimensity 8020, 256GB storage, 144Hz display, and 68W charging.',
                'category': 'Mobile Phones',
                'price': Decimal('399.99'),
                'stock': 45,
                'image_url': 'https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb?w=800&h=800&fit=crop'
            },
            {
                'name': 'Nothing Phone 2',
                'description': 'Unique design with Snapdragon 8+ Gen 1, 256GB storage, Glyph interface, and transparent back.',
                'category': 'Mobile Phones',
                'price': Decimal('599.99'),
                'stock': 22,
                'image_url': 'https://images.unsplash.com/photo-1556656793-08538906a9f8?w=800&h=800&fit=crop'
            },
            {
                'name': 'Realme GT 5 Pro',
                'description': 'Performance beast with Snapdragon 8 Gen 3, 512GB storage, 240W charging, and premium build.',
                'category': 'Mobile Phones',
                'price': Decimal('649.99'),
                'stock': 30,
                'image_url': 'https://images.unsplash.com/photo-1601972602237-8c79241f468d?w=800&h=800&fit=crop'
            },
            
            # Laptops (10 products)
            {
                'name': 'MacBook Pro 16" M3 Max',
                'description': 'Professional laptop with M3 Max chip, 36GB RAM, 1TB SSD, Liquid Retina XDR display, and exceptional performance.',
                'category': 'Laptops',
                'price': Decimal('3499.99'),
                'stock': 15
            },
            {
                'name': 'MacBook Air 15" M3',
                'description': 'Ultra-thin laptop with M3 chip, 16GB RAM, 512GB SSD, 15.3-inch display, and all-day battery.',
                'category': 'Laptops',
                'price': Decimal('1499.99'),
                'stock': 25
            },
            {
                'name': 'Dell XPS 15',
                'description': 'Premium Windows laptop with Intel i7-13700H, 16GB RAM, 512GB SSD, 15.6" OLED display, and NVIDIA RTX 4050.',
                'category': 'Laptops',
                'price': Decimal('1799.99'),
                'stock': 20
            },
            {
                'name': 'HP Spectre x360 14',
                'description': '2-in-1 convertible with Intel i7-1355U, 16GB RAM, 1TB SSD, 14" OLED touchscreen, and premium design.',
                'category': 'Laptops',
                'price': Decimal('1599.99'),
                'stock': 18
            },
            {
                'name': 'Lenovo ThinkPad X1 Carbon',
                'description': 'Business laptop with Intel i7-1355U, 16GB RAM, 512GB SSD, 14" display, and legendary keyboard.',
                'category': 'Laptops',
                'price': Decimal('1699.99'),
                'stock': 22
            },
            {
                'name': 'ASUS ROG Zephyrus G16',
                'description': 'Gaming laptop with Intel i9-13900H, 32GB RAM, 1TB SSD, RTX 4070, 16" 240Hz display.',
                'category': 'Laptops',
                'price': Decimal('2199.99'),
                'stock': 12
            },
            {
                'name': 'Microsoft Surface Laptop 5',
                'description': 'Sleek laptop with Intel i7-1255U, 16GB RAM, 512GB SSD, 13.5" PixelSense touchscreen, and premium build.',
                'category': 'Laptops',
                'price': Decimal('1299.99'),
                'stock': 30
            },
            {
                'name': 'Acer Swift 3',
                'description': 'Budget-friendly laptop with AMD Ryzen 7 7730U, 16GB RAM, 512GB SSD, 14" display, and lightweight design.',
                'category': 'Laptops',
                'price': Decimal('699.99'),
                'stock': 40
            },
            {
                'name': 'Razer Blade 15',
                'description': 'Gaming laptop with Intel i7-13700H, 16GB RAM, 1TB SSD, RTX 4060, 15.6" 144Hz display, and RGB keyboard.',
                'category': 'Laptops',
                'price': Decimal('1999.99'),
                'stock': 10
            },
            {
                'name': 'LG Gram 17',
                'description': 'Ultra-lightweight laptop with Intel i7-1360P, 16GB RAM, 1TB SSD, 17" display, and exceptional battery life.',
                'category': 'Laptops',
                'price': Decimal('1499.99'),
                'stock': 25
            },
            
            # Smartwatches (10 products)
            {
                'name': 'Apple Watch Series 9',
                'description': 'Latest Apple Watch with S9 SiP chip, 45mm case, GPS + Cellular, always-on display, and health tracking.',
                'category': 'Smartwatches',
                'price': Decimal('429.99'),
                'stock': 35
            },
            {
                'name': 'Samsung Galaxy Watch 6 Classic',
                'description': 'Premium smartwatch with rotating bezel, 47mm case, LTE connectivity, advanced health monitoring, and Wear OS.',
                'category': 'Smartwatches',
                'price': Decimal('399.99'),
                'stock': 30
            },
            {
                'name': 'Garmin Fenix 7 Pro',
                'description': 'Rugged outdoor watch with GPS, heart rate monitor, 16GB storage, solar charging, and multi-sport tracking.',
                'category': 'Smartwatches',
                'price': Decimal('799.99'),
                'stock': 20
            },
            {
                'name': 'Fitbit Sense 2',
                'description': 'Health-focused smartwatch with stress management, ECG, skin temperature sensor, and 6+ day battery.',
                'category': 'Smartwatches',
                'price': Decimal('299.99'),
                'stock': 45
            },
            {
                'name': 'Google Pixel Watch 2',
                'description': 'Premium Wear OS watch with Fitbit integration, LTE option, heart rate tracking, and Google Assistant.',
                'category': 'Smartwatches',
                'price': Decimal('349.99'),
                'stock': 28
            },
            {
                'name': 'Amazfit GTR 4',
                'description': 'Affordable smartwatch with 1.43" AMOLED display, GPS, heart rate monitor, 14-day battery, and 150+ sports modes.',
                'category': 'Smartwatches',
                'price': Decimal('199.99'),
                'stock': 50
            },
            {
                'name': 'Garmin Venu 3',
                'description': 'Fitness smartwatch with AMOLED display, advanced sleep coaching, GPS, and up to 14 days battery life.',
                'category': 'Smartwatches',
                'price': Decimal('449.99'),
                'stock': 25
            },
            {
                'name': 'OnePlus Watch 2',
                'description': 'Premium smartwatch with dual-chip architecture, 100+ sports modes, 100-hour battery, and Wear OS.',
                'category': 'Smartwatches',
                'price': Decimal('299.99'),
                'stock': 32
            },
            {
                'name': 'Xiaomi Watch S3',
                'description': 'Feature-rich smartwatch with 1.43" AMOLED display, GPS, heart rate monitor, 15-day battery, and 150+ watch faces.',
                'category': 'Smartwatches',
                'price': Decimal('179.99'),
                'stock': 40
            },
            {
                'name': 'Huawei Watch GT 4',
                'description': 'Elegant smartwatch with premium design, 14-day battery, 100+ workout modes, and advanced health monitoring.',
                'category': 'Smartwatches',
                'price': Decimal('249.99'),
                'stock': 35
            },
            
            # Cameras (10 products)
            {
                'name': 'Canon EOS R6 Mark II',
                'description': 'Full-frame mirrorless camera with 24.2MP sensor, 4K video, in-body stabilization, and 40fps burst shooting.',
                'category': 'Cameras',
                'price': Decimal('2499.99'),
                'stock': 12
            },
            {
                'name': 'Sony Alpha 7 IV',
                'description': 'Professional full-frame camera with 33MP sensor, 4K 60p video, real-time tracking, and excellent low-light performance.',
                'category': 'Cameras',
                'price': Decimal('2499.99'),
                'stock': 15
            },
            {
                'name': 'Nikon Z6 III',
                'description': 'Full-frame mirrorless with 24.5MP sensor, 6K video recording, 120fps burst, and advanced autofocus system.',
                'category': 'Cameras',
                'price': Decimal('2199.99'),
                'stock': 10
            },
            {
                'name': 'Fujifilm X-T5',
                'description': 'APS-C mirrorless with 40.2MP sensor, 6.2K video, 5-axis stabilization, and classic film simulation modes.',
                'category': 'Cameras',
                'price': Decimal('1699.99'),
                'stock': 18
            },
            {
                'name': 'Panasonic Lumix GH6',
                'description': 'Micro Four Thirds camera with 25.2MP sensor, 5.7K video, unlimited recording, and professional video features.',
                'category': 'Cameras',
                'price': Decimal('1999.99'),
                'stock': 14
            },
            {
                'name': 'Olympus OM-D E-M1 Mark III',
                'description': 'Weather-sealed camera with 20.4MP sensor, 5-axis stabilization, 60fps burst, and pro capture mode.',
                'category': 'Cameras',
                'price': Decimal('1799.99'),
                'stock': 16
            },
            {
                'name': 'Canon EOS R50',
                'description': 'Entry-level mirrorless with 24.2MP sensor, 4K video, guided UI, and excellent autofocus for beginners.',
                'category': 'Cameras',
                'price': Decimal('699.99'),
                'stock': 30
            },
            {
                'name': 'Sony ZV-E1',
                'description': 'Full-frame vlogging camera with 12.1MP sensor, 4K 120p video, AI autofocus, and compact design.',
                'category': 'Cameras',
                'price': Decimal('2199.99'),
                'stock': 20
            },
            {
                'name': 'GoPro Hero 12',
                'description': 'Action camera with 5.3K video, HyperSmooth 6.0 stabilization, 8x slow motion, and waterproof design.',
                'category': 'Cameras',
                'price': Decimal('399.99'),
                'stock': 40
            },
            {
                'name': 'DJI Osmo Action 4',
                'description': 'Action camera with 4K 120fps, RockSteady stabilization, 10-bit color, and excellent low-light performance.',
                'category': 'Cameras',
                'price': Decimal('379.99'),
                'stock': 35
            },
            
            # Headphones (10 products)
            {
                'name': 'Sony WH-1000XM5',
                'description': 'Premium noise-cancelling headphones with 30-hour battery, LDAC support, quick charge, and exceptional sound quality.',
                'category': 'Headphones',
                'price': Decimal('399.99'),
                'stock': 25
            },
            {
                'name': 'Apple AirPods Pro 2',
                'description': 'Wireless earbuds with active noise cancellation, spatial audio, H2 chip, and up to 6 hours battery per charge.',
                'category': 'Headphones',
                'price': Decimal('249.99'),
                'stock': 50
            },
            {
                'name': 'Bose QuietComfort Ultra',
                'description': 'Premium noise-cancelling headphones with Immersive Audio, 24-hour battery, and world-class comfort.',
                'category': 'Headphones',
                'price': Decimal('429.99'),
                'stock': 20
            },
            {
                'name': 'Sennheiser Momentum 4',
                'description': 'High-end wireless headphones with 60-hour battery, adaptive noise cancellation, and audiophile-grade sound.',
                'category': 'Headphones',
                'price': Decimal('349.99'),
                'stock': 22
            },
            {
                'name': 'Samsung Galaxy Buds2 Pro',
                'description': 'Premium earbuds with active noise cancellation, 360 Audio, IPX7 water resistance, and 8 hours battery.',
                'category': 'Headphones',
                'price': Decimal('199.99'),
                'stock': 40
            },
            {
                'name': 'JBL Tour One M2',
                'description': 'Noise-cancelling headphones with 50-hour battery, JBL Spatial Sound, and Google Fast Pair support.',
                'category': 'Headphones',
                'price': Decimal('249.99'),
                'stock': 30
            },
            {
                'name': 'Beats Studio Pro',
                'description': 'Premium headphones with active noise cancellation, spatial audio, 40-hour battery, and Apple H1 chip.',
                'category': 'Headphones',
                'price': Decimal('349.99'),
                'stock': 28
            },
            {
                'name': 'Anker Soundcore Liberty 4 NC',
                'description': 'Affordable noise-cancelling earbuds with 10-hour battery, LDAC support, and excellent sound quality.',
                'category': 'Headphones',
                'price': Decimal('99.99'),
                'stock': 60
            },
            {
                'name': 'Sony WF-1000XM5',
                'description': 'Premium true wireless earbuds with industry-leading noise cancellation, LDAC, and 8-hour battery.',
                'category': 'Headphones',
                'price': Decimal('299.99'),
                'stock': 35
            },
            {
                'name': 'Bose QuietComfort Earbuds II',
                'description': 'Premium earbuds with CustomTune technology, active noise cancellation, and 6-hour battery life.',
                'category': 'Headphones',
                'price': Decimal('279.99'),
                'stock': 32
            },
            
            # Accessories (10+ products)
            {
                'name': 'Anker 737 Power Bank',
                'description': 'High-capacity 24,000mAh power bank with 140W output, USB-C PD, and digital display for battery level.',
                'category': 'Accessories',
                'price': Decimal('149.99'),
                'stock': 45
            },
            {
                'name': 'Logitech MX Master 3S',
                'description': 'Premium wireless mouse with MagSpeed scrolling, 70-day battery, multi-device connectivity, and ergonomic design.',
                'category': 'Accessories',
                'price': Decimal('99.99'),
                'stock': 50
            },
            {
                'name': 'Apple Magic Keyboard',
                'description': 'Wireless keyboard with scissor mechanism, rechargeable battery, and sleek aluminum design for Mac.',
                'category': 'Accessories',
                'price': Decimal('149.99'),
                'stock': 40
            },
            {
                'name': 'Samsung 980 PRO SSD 1TB',
                'description': 'High-performance NVMe SSD with 7,000MB/s read speed, PCIe 4.0, and 5-year warranty for gaming and professional use.',
                'category': 'Accessories',
                'price': Decimal('129.99'),
                'stock': 35
            },
            {
                'name': 'Belkin BoostCharge Pro 3-in-1',
                'description': 'Wireless charging stand for iPhone, Apple Watch, and AirPods with MagSafe compatibility and fast charging.',
                'category': 'Accessories',
                'price': Decimal('149.99'),
                'stock': 30
            },
            {
                'name': 'HyperX Cloud Alpha Wireless',
                'description': 'Gaming headset with 300-hour battery, DTS Headphone:X, and memory foam ear cushions for comfort.',
                'category': 'Accessories',
                'price': Decimal('199.99'),
                'stock': 25
            },
            {
                'name': 'OWC Thunderbolt 4 Dock',
                'description': 'Professional dock with 11 ports including Thunderbolt 4, USB-A, HDMI, SD card reader, and 96W power delivery.',
                'category': 'Accessories',
                'price': Decimal('299.99'),
                'stock': 20
            },
            {
                'name': 'SanDisk Extreme Pro SD Card 256GB',
                'description': 'High-speed SD card with 200MB/s read, 140MB/s write, V90 rating, and 4K video recording support.',
                'category': 'Accessories',
                'price': Decimal('89.99'),
                'stock': 50
            },
            {
                'name': 'Razer DeathAdder V3 Pro',
                'description': 'Wireless gaming mouse with Focus Pro 30K sensor, 90-hour battery, and lightweight design for competitive gaming.',
                'category': 'Accessories',
                'price': Decimal('149.99'),
                'stock': 30
            },
            {
                'name': 'Corsair K70 RGB TKL',
                'description': 'Tenkeyless mechanical keyboard with Cherry MX switches, per-key RGB lighting, and aluminum frame.',
                'category': 'Accessories',
                'price': Decimal('179.99'),
                'stock': 28
            },
            {
                'name': 'Blue Yeti X USB Microphone',
                'description': 'Professional USB microphone with 4-capsule array, Blue VO!CE effects, and studio-quality recording.',
                'category': 'Accessories',
                'price': Decimal('169.99'),
                'stock': 22
            },
            {
                'name': 'Elgato Stream Deck MK.2',
                'description': '15-key customizable control surface with LCD keys, unlimited actions, and integration with streaming software.',
                'category': 'Accessories',
                'price': Decimal('149.99'),
                'stock': 25
            },
            {
                'name': 'Anker 7-in-1 USB-C Hub',
                'description': 'Compact hub with HDMI 4K, USB-A 3.0, USB-C PD, SD/TF card readers, and 100W power delivery.',
                'category': 'Accessories',
                'price': Decimal('59.99'),
                'stock': 60
            },
            {
                'name': 'Spigen Tough Armor Case for iPhone 15',
                'description': 'Protective case with Air Cushion Technology, raised edges, and military-grade drop protection.',
                'category': 'Accessories',
                'price': Decimal('34.99'),
                'stock': 80
            },
            {
                'name': 'Sony CFexpress Type B Card 128GB',
                'description': 'High-speed memory card with 1,700MB/s read, 1,480MB/s write for professional 4K/8K video recording.',
                'category': 'Accessories',
                'price': Decimal('199.99'),
                'stock': 18
            },
        ]
        
        # Create products
        created_count = 0
        skipped_count = 0
        
        for product_data in products_data:
            category = category_objects[product_data['category']]
            
            # Check if product already exists
            if Product.objects.filter(name=product_data['name']).exists():
                skipped_count += 1
                continue
            
            product = Product.objects.create(
                name=product_data['name'],
                category=category,
                description=product_data['description'],
                price=product_data['price'],
                stock=product_data['stock']
            )
            created_count += 1
            self.stdout.write(f'Created: {product.name}')
        
        self.stdout.write(self.style.SUCCESS(
            f'\nSuccessfully created {created_count} products!'
        ))
        if skipped_count > 0:
            self.stdout.write(self.style.WARNING(
                f'Skipped {skipped_count} products (already exist)'
            ))
        self.stdout.write(self.style.SUCCESS('Product population completed!'))

