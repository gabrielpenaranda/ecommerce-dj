from django.db import models
from django.utils.text import slugify
from django.core.files import File
from django.core.exceptions import ValidationError
from io import BytesIO
from PIL import Image

class Brand(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(editable=False, unique=True)
    is_active = models.BooleanField(default=True)
    image = models.ImageField(upload_to='uploads/brand/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False)

    class Meta:
        ordering = ('name',)
        verbose_name = 'Brand'
        verbose_name_plural = 'Brands'

    def __str__(self) -> str:
        return self.name
    
    def save(self, *args, **kwargs):
        # Auto-generar slug si no existe
        if not self.slug:
            self.slug = slugify(self.name)
        
        super().save(*args, **kwargs)
    

class Category(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(editable=False, unique=True)
    is_active = models.BooleanField(default=True)
    image = models.ImageField(upload_to='uploads/category/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False)

    class Meta:
        ordering = ('name',)
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'

    def __str__(self) -> str:
        return self.name
    
    def save(self, *args, **kwargs):
        # Auto-generar slug si no existe
        if not self.slug:
            self.slug = slugify(self.name)

        super().save(*args, **kwargs)
        

class Product(models.Model):
    category = models.ForeignKey(Category, related_name='products', on_delete=models.RESTRICT)
    brand = models.ForeignKey(Brand, related_name='products', on_delete=models.RESTRICT)
    name = models.CharField(max_length=255)
    slug = models.SlugField(editable=False, unique=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    is_inventoried = models.BooleanField(default=True)
    is_sale = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    quantity = models.IntegerField(
        default=0, 
        null=True, 
        blank=True,
        verbose_name='Stock disponible',
        help_text='Solo aplica si "Controlar inventario" está activado'
    )
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    sale_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    image_1 = models.ImageField(upload_to='uploads/product/', blank=True, null=True)
    image_2 = models.ImageField(upload_to='uploads/product/', blank=True, null=True)
    image_3 = models.ImageField(upload_to='uploads/product/', blank=True, null=True)
    image_4 = models.ImageField(upload_to='uploads/product/', blank=True, null=True)
    image_5 = models.ImageField(upload_to='uploads/product/', blank=True, null=True)
    thumbnail = models.ImageField(upload_to='uploads/product/thumbnail/', blank=True, null=True, editable=False)

    def __str__(self) -> str:
        return self.name
    
    def get_thumbnail(self):
        if self.thumbnail:
            return self.thumbnail.url
        else:
            if self.image_1:
                self.thumbnail = self.make_thumbnail(self.image_1)
                self.save()

                return self.thumbnail.url
            else:
                return 'https://placehold.co/240x240.webp'
            
    """ def make_thumbnail(self, image, size=(300, 300)):
        img = Image.open(image)
        img.convert('RGB')
        img.thumbnail(size)

        thumb_io = BytesIO()
        img.save(thumb_io, 'JPEG', quality=85)

        thumbnail_name = f"thumb_{image.name.split('/')[-1].split('.')[0]}.jpg"

        thumbnail = File(thumb_io, name=thumbnail_name)

        return thumbnail """
    

    def make_thumbnail(self, image, size=(300, 300)):
        # Abrir la imagen
        img = Image.open(image)
        
        # Convertir a RGB (necesario para WebP y para eliminar canales alpha)
        # ¡Importante! convert() devuelve una nueva imagen, no modifica in-place
        img = img.convert('RGB')
        
        # Crear thumbnail
        img.thumbnail(size)
        
        # Guardar en buffer como WebP
        thumb_io = BytesIO()
        img.save(thumb_io, 'WEBP', quality=85, optimize=True)
        
        # Generar nombre con extensión .webp
        original_name = image.name.split('/')[-1].split('.')[0]
        thumbnail_name = f"thumb_{original_name}.webp"
        
        # Crear archivo Django
        thumbnail = File(thumb_io, name=thumbnail_name)
        
        return thumbnail
    

    def clean(self):
        """Validaciones personalizadas"""
        # Validar que si NO es inventoried, quantity sea 0 o null
        if not self.is_inventoried and self.quantity not in [0, None]:
            self.quantity = 0
        
        # Validar que sale_price no sea mayor que price
        if self.is_sale and self.sale_price >= self.price:
            raise ValidationError({
                'sale_price': 'El precio de oferta debe ser menor que el precio regular'
            })
    

    def save(self, *args, **kwargs):
        # Auto-generar slug si no existe
        if not self.slug:
            self.slug = slugify(self.name)
        
        # Si no es inventoried, quantity = 0
        if not self.is_inventoried:
            self.quantity = 0
        
        # Ejecutar validaciones SOLO si no estamos en un bulk_create/update
        if kwargs.get('skip_validation'):
            super().save(*args, **kwargs)
        else:
            self.full_clean()
            super().save(*args, **kwargs)
    

    @property
    def has_stock(self) -> bool:
        """Verifica si hay stock disponible"""
        if not self.is_inventoried:
            return True
        return self.quantity > 0
    

    @property
    def current_price(self) -> float:
        """Retorna el precio actual (normal o en oferta)"""
        if self.is_sale and self.sale_price > 0:
            return self.sale_price
        return self.price