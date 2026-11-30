from django.db import models
from base.models import BaseModel
from django.utils.text import slugify



class Category(BaseModel):
    category_name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True , null=True , blank=True)
    category_image = models.ImageField(upload_to="catgories")


    def save(self , *args , **kwargs):
        base_slug = slugify(self.category_name) or 'category'
        self.slug = base_slug
        index = 2
        while Category.objects.exclude(pk=self.pk).filter(slug=self.slug).exists():
            self.slug = f'{base_slug}-{index}'
            index += 1
        super(Category, self).save(*args, **kwargs)


    def __str__(self) -> str:
        return self.category_name


class ColorVariant(BaseModel):
    color_name = models.CharField(max_length=100)
    price = models.IntegerField(default=0)

    def __str__(self) -> str:
        return self.color_name

class SizeVariant(BaseModel):
    size_name = models.CharField(max_length=100)
    price = models.IntegerField(default=0)
    
    def __str__(self) -> str:
        return self.size_name




class Product(BaseModel):
    product_name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True  , null=True , blank=True)
    category = models.ForeignKey(Category , on_delete=models.CASCADE , related_name="products")
    price = models.IntegerField()
    product_desription = models.TextField()
    color_variant = models.ManyToManyField(ColorVariant , blank=True)
    size_variant = models.ManyToManyField(SizeVariant , blank=True)


    
    def save(self , *args , **kwargs):
        base_slug = slugify(self.product_name) or 'product'
        self.slug = base_slug
        index = 2
        while Product.objects.exclude(pk=self.pk).filter(slug=self.slug).exists():
            self.slug = f'{base_slug}-{index}'
            index += 1
        super(Product, self).save(*args, **kwargs)


    def __str__(self) -> str:
        return self.product_name





class ProductImage(BaseModel):
    product = models.ForeignKey(Product , on_delete=models.CASCADE , related_name="product_images")
    image =  models.ImageField(upload_to="product")


class Order(BaseModel):
    class PaymentMethod(models.TextChoices):
        DEMO = 'demo', 'Demo payment (no real charge)'
        CASH_ON_DELIVERY = 'cod', 'Cash on delivery'

    class PaymentStatus(models.TextChoices):
        DEMO_PAID = 'demo_paid', 'Paid (demo)'
        PENDING = 'pending', 'Pending'

    customer_name = models.CharField(max_length=200)
    email = models.EmailField()
    shipping_address = models.TextField()
    payment_method = models.CharField(max_length=10, choices=PaymentMethod.choices)
    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
    )
    total = models.PositiveIntegerField()

    def __str__(self):
        return f'Order {str(self.uid)[:8]}'


class OrderItem(BaseModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, null=True, blank=True, on_delete=models.SET_NULL)
    product_name = models.CharField(max_length=100)
    unit_price = models.PositiveIntegerField()
    quantity = models.PositiveSmallIntegerField()
    size_name = models.CharField(max_length=100, blank=True)
    color_name = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f'{self.product_name} × {self.quantity}'