"""
Django management command to add images to existing products.
Usage: python manage.py add_product_images
"""
from django.core.management.base import BaseCommand
from django.core.files import File
from store.models import Product
from PIL import Image, ImageDraw, ImageFont
import tempfile
import os


class Command(BaseCommand):
    help = 'Adds images to all products that don\'t have images'
    
    # Image URLs mapped by product name - using placeholder.com for reliable images
    PRODUCT_IMAGES = {
        # Mobile Phones
        'iPhone 15 Pro Max': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=iPhone+15+Pro+Max',
        'Samsung Galaxy S24 Ultra': 'https://via.placeholder.com/800x800/0ea5e9/ffffff?text=Galaxy+S24+Ultra',
        'Google Pixel 8 Pro': 'https://via.placeholder.com/800x800/8b5cf6/ffffff?text=Pixel+8+Pro',
        'OnePlus 12': 'https://via.placeholder.com/800x800/ef4444/ffffff?text=OnePlus+12',
        'Xiaomi 14 Pro': 'https://via.placeholder.com/800x800/f59e0b/ffffff?text=Xiaomi+14+Pro',
        'iPhone 14': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=iPhone+14',
        'Samsung Galaxy A54': 'https://via.placeholder.com/800x800/0ea5e9/ffffff?text=Galaxy+A54',
        'Motorola Edge 40': 'https://via.placeholder.com/800x800/8b5cf6/ffffff?text=Motorola+Edge+40',
        'Nothing Phone 2': 'https://via.placeholder.com/800x800/1e293b/ffffff?text=Nothing+Phone+2',
        'Realme GT 5 Pro': 'https://via.placeholder.com/800x800/ef4444/ffffff?text=Realme+GT+5+Pro',
        
        # Laptops
        'MacBook Pro 16" M3 Max': 'https://via.placeholder.com/800x800/1e293b/ffffff?text=MacBook+Pro+16',
        'MacBook Air 15" M3': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=MacBook+Air+15',
        'Dell XPS 15': 'https://via.placeholder.com/800x800/0ea5e9/ffffff?text=Dell+XPS+15',
        'HP Spectre x360 14': 'https://via.placeholder.com/800x800/8b5cf6/ffffff?text=HP+Spectre',
        'Lenovo ThinkPad X1 Carbon': 'https://via.placeholder.com/800x800/ef4444/ffffff?text=ThinkPad+X1',
        'ASUS ROG Zephyrus G16': 'https://via.placeholder.com/800x800/f59e0b/ffffff?text=ROG+Zephyrus',
        'Microsoft Surface Laptop 5': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=Surface+Laptop',
        'Acer Swift 3': 'https://via.placeholder.com/800x800/0ea5e9/ffffff?text=Acer+Swift+3',
        'Razer Blade 15': 'https://via.placeholder.com/800x800/10b981/ffffff?text=Razer+Blade',
        'LG Gram 17': 'https://via.placeholder.com/800x800/8b5cf6/ffffff?text=LG+Gram+17',
        
        # Smartwatches
        'Apple Watch Series 9': 'https://via.placeholder.com/800x800/1e293b/ffffff?text=Apple+Watch+9',
        'Samsung Galaxy Watch 6 Classic': 'https://via.placeholder.com/800x800/0ea5e9/ffffff?text=Galaxy+Watch+6',
        'Garmin Fenix 7 Pro': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=Garmin+Fenix+7',
        'Fitbit Sense 2': 'https://via.placeholder.com/800x800/8b5cf6/ffffff?text=Fitbit+Sense+2',
        'Google Pixel Watch 2': 'https://via.placeholder.com/800x800/ef4444/ffffff?text=Pixel+Watch+2',
        'Amazfit GTR 4': 'https://via.placeholder.com/800x800/f59e0b/ffffff?text=Amazfit+GTR+4',
        'Garmin Venu 3': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=Garmin+Venu+3',
        'OnePlus Watch 2': 'https://via.placeholder.com/800x800/ef4444/ffffff?text=OnePlus+Watch+2',
        'Xiaomi Watch S3': 'https://via.placeholder.com/800x800/f59e0b/ffffff?text=Xiaomi+Watch+S3',
        'Huawei Watch GT 4': 'https://via.placeholder.com/800x800/0ea5e9/ffffff?text=Huawei+Watch+GT+4',
        
        # Cameras
        'Canon EOS R6 Mark II': 'https://via.placeholder.com/800x800/1e293b/ffffff?text=Canon+R6+Mark+II',
        'Sony Alpha 7 IV': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=Sony+Alpha+7+IV',
        'Nikon Z6 III': 'https://via.placeholder.com/800x800/0ea5e9/ffffff?text=Nikon+Z6+III',
        'Fujifilm X-T5': 'https://via.placeholder.com/800x800/8b5cf6/ffffff?text=Fujifilm+X-T5',
        'Panasonic Lumix GH6': 'https://via.placeholder.com/800x800/ef4444/ffffff?text=Lumix+GH6',
        'Olympus OM-D E-M1 Mark III': 'https://via.placeholder.com/800x800/f59e0b/ffffff?text=Olympus+E-M1',
        'Canon EOS R50': 'https://via.placeholder.com/800x800/1e293b/ffffff?text=Canon+R50',
        'Sony ZV-E1': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=Sony+ZV-E1',
        'GoPro Hero 12': 'https://via.placeholder.com/800x800/0ea5e9/ffffff?text=GoPro+Hero+12',
        'DJI Osmo Action 4': 'https://via.placeholder.com/800x800/8b5cf6/ffffff?text=DJI+Osmo+Action+4',
        
        # Headphones
        'Sony WH-1000XM5': 'https://via.placeholder.com/800x800/1e293b/ffffff?text=Sony+WH-1000XM5',
        'Apple AirPods Pro 2': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=AirPods+Pro+2',
        'Bose QuietComfort Ultra': 'https://via.placeholder.com/800x800/0ea5e9/ffffff?text=Bose+QC+Ultra',
        'Sennheiser Momentum 4': 'https://via.placeholder.com/800x800/8b5cf6/ffffff?text=Sennheiser+Momentum+4',
        'Samsung Galaxy Buds2 Pro': 'https://via.placeholder.com/800x800/ef4444/ffffff?text=Galaxy+Buds2+Pro',
        'JBL Tour One M2': 'https://via.placeholder.com/800x800/f59e0b/ffffff?text=JBL+Tour+One+M2',
        'Beats Studio Pro': 'https://via.placeholder.com/800x800/ef4444/ffffff?text=Beats+Studio+Pro',
        'Anker Soundcore Liberty 4 NC': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=Soundcore+Liberty+4',
        'Sony WF-1000XM5': 'https://via.placeholder.com/800x800/1e293b/ffffff?text=Sony+WF-1000XM5',
        'Bose QuietComfort Earbuds II': 'https://via.placeholder.com/800x800/0ea5e9/ffffff?text=Bose+QC+Earbuds+II',
        
        # Accessories
        'Anker 737 Power Bank': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=Anker+737+Power+Bank',
        'Logitech MX Master 3S': 'https://via.placeholder.com/800x800/0ea5e9/ffffff?text=MX+Master+3S',
        'Apple Magic Keyboard': 'https://via.placeholder.com/800x800/1e293b/ffffff?text=Magic+Keyboard',
        'Samsung 980 PRO SSD 1TB': 'https://via.placeholder.com/800x800/8b5cf6/ffffff?text=Samsung+980+PRO',
        'Belkin BoostCharge Pro 3-in-1': 'https://via.placeholder.com/800x800/ef4444/ffffff?text=Belkin+BoostCharge',
        'HyperX Cloud Alpha Wireless': 'https://via.placeholder.com/800x800/f59e0b/ffffff?text=HyperX+Cloud+Alpha',
        'OWC Thunderbolt 4 Dock': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=OWC+Thunderbolt+Dock',
        'SanDisk Extreme Pro SD Card 256GB': 'https://via.placeholder.com/800x800/0ea5e9/ffffff?text=SanDisk+Extreme+Pro',
        'Razer DeathAdder V3 Pro': 'https://via.placeholder.com/800x800/10b981/ffffff?text=DeathAdder+V3+Pro',
        'Corsair K70 RGB TKL': 'https://via.placeholder.com/800x800/8b5cf6/ffffff?text=Corsair+K70+TKL',
        'Blue Yeti X USB Microphone': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=Blue+Yeti+X',
        'Elgato Stream Deck MK.2': 'https://via.placeholder.com/800x800/ef4444/ffffff?text=Stream+Deck+MK2',
        'Anker 7-in-1 USB-C Hub': 'https://via.placeholder.com/800x800/0ea5e9/ffffff?text=Anker+7-in-1+Hub',
        'Spigen Tough Armor Case for iPhone 15': 'https://via.placeholder.com/800x800/1e293b/ffffff?text=Spigen+Case',
        'Sony CFexpress Type B Card 128GB': 'https://via.placeholder.com/800x800/2563eb/ffffff?text=CFexpress+Card',
    }
    
    # Fallback images by category
    CATEGORY_FALLBACK_IMAGES = {
        'Mobile Phones': 'https://images.unsplash.com/photo-1592899677977-9c10ca588bbd?w=800&h=800&fit=crop',
        'Laptops': 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=800&h=800&fit=crop',
        'Smartwatches': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=800&h=800&fit=crop',
        'Cameras': 'https://images.unsplash.com/photo-1606983348286-165e22c0a25e?w=800&h=800&fit=crop',
        'Headphones': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=800&h=800&fit=crop',
        'Accessories': 'https://images.unsplash.com/photo-1609091839311-d5365f9ff1c8?w=800&h=800&fit=crop',
    }
    
    def create_placeholder_image(self, product_name, category_name):
        """Create a placeholder image locally using PIL"""
        try:
            # Create image with category-based colors
            colors = {
                'Mobile Phones': '#2563eb',
                'Laptops': '#0ea5e9',
                'Smartwatches': '#8b5cf6',
                'Cameras': '#ef4444',
                'Headphones': '#f59e0b',
                'Accessories': '#10b981',
            }
            bg_color = colors.get(category_name, '#1e293b')
            
            # Create 800x800 image
            img = Image.new('RGB', (800, 800), bg_color)
            draw = ImageDraw.Draw(img)
            
            # Add text (product name, wrapped if needed)
            try:
                # Try to use a default font
                font_size = 40
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                try:
                    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", font_size)
                except:
                    font = ImageFont.load_default()
            
            # Split product name into lines if too long
            words = product_name.split()
            lines = []
            current_line = []
            for word in words:
                test_line = ' '.join(current_line + [word])
                bbox = draw.textbbox((0, 0), test_line, font=font)
                if bbox[2] - bbox[0] < 700:
                    current_line.append(word)
                else:
                    if current_line:
                        lines.append(' '.join(current_line))
                    current_line = [word]
            if current_line:
                lines.append(' '.join(current_line))
            
            # Draw text centered
            y_offset = 350 - (len(lines) * 30)
            for line in lines:
                bbox = draw.textbbox((0, 0), line, font=font)
                text_width = bbox[2] - bbox[0]
                x = (800 - text_width) // 2
                draw.text((x, y_offset), line, fill='white', font=font)
                y_offset += 60
            
            # Save to temporary file
            img_temp = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
            img.save(img_temp.name, 'JPEG', quality=85)
            img_temp.seek(0)
            
            # Create Django File object
            safe_name = product_name.replace(' ', '_').replace('/', '_').replace('"', '').replace('"', '')
            filename = f"{safe_name}.jpg"
            file_obj = File(open(img_temp.name, 'rb'), name=filename)
            temp_path = img_temp.name
            img_temp.close()
            
            # Clean up temp file
            try:
                os.unlink(temp_path)
            except:
                pass
            
            return file_obj
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'Failed to create image for {product_name}: {str(e)}'))
            return None

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting to add images to products...'))
        
        products = Product.objects.all()
        updated_count = 0
        skipped_count = 0
        error_count = 0
        
        for product in products:
            # Skip if product already has an image
            if product.image:
                skipped_count += 1
                continue
            
            # Create and assign image
            image_file = self.create_placeholder_image(product.name, product.category.name)
            if image_file:
                product.image.save(image_file.name, image_file, save=True)
                updated_count += 1
                self.stdout.write(f'Added image to: {product.name}')
            else:
                error_count += 1
        
        self.stdout.write(self.style.SUCCESS(
            f'\nSuccessfully added images to {updated_count} products!'
        ))
        if skipped_count > 0:
            self.stdout.write(self.style.WARNING(
                f'Skipped {skipped_count} products (already have images)'
            ))
        if error_count > 0:
            self.stdout.write(self.style.ERROR(
                f'Failed to add images to {error_count} products'
            ))
        self.stdout.write(self.style.SUCCESS('Image addition completed!'))

