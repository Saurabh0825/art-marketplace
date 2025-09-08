
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from api.models import Artwork, OrderStatus, Order, OrderItem, OrderStatusHistory
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont
import io, random, os

class Command(BaseCommand):
    help = 'Seed demo users, statuses, artworks, and demo orders'

    def handle(self, *args, **options):
        # users
        if not User.objects.filter(username='demo').exists():
            User.objects.create_user('demo', password='demo123')
            self.stdout.write('Created user: demo / demo123')
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            admin = User.objects.get(username='admin')
            admin.is_staff = True
            admin.save()
            self.stdout.write('Created superuser: admin / admin123')

        # statuses
        default_statuses = ['Pending','Shipped','Completed']
        for s in default_statuses:
            OrderStatus.objects.get_or_create(name=s)

        # sample images from packaged media_samples if present
        sample_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'media_samples')
        sample_images = []
        if os.path.isdir(sample_dir):
            for f in os.listdir(sample_dir):
                if f.lower().endswith(('.png','.jpg','.jpeg')):
                    sample_images.append(os.path.join(sample_dir, f))

        titles = [
            ('Sunset Vibes','Warm gradient landscape'),
            ('Ocean Calm','Minimal seascape'),
            ('City Lights','Night skyline abstract'),
            ('Forest Mist','Soft green tones'),
            ('Aurora Dream','Northern lights inspiration')
        ]
        for i, (t,d) in enumerate(titles, start=1):
            if Artwork.objects.filter(title=t).exists():
                continue
            art = Artwork(title=t, description=d, price=round(120 + random.random()*300,2))
            # attach sample image if available
            if sample_images:
                path = sample_images[i % len(sample_images)]
                with open(path, 'rb') as fh:
                    art.image.save(os.path.basename(path), ContentFile(fh.read()), save=True)
            else:
                # generate placeholder
                img = Image.new('RGB', (800,560), color=(random.randint(40,200), random.randint(40,200), random.randint(40,200)))
                draw = ImageDraw.Draw(img)
                try:
                    fnt = ImageFont.load_default()
                    draw.text((24,24), t, font=fnt, fill=(255,255,255))
                except Exception:
                    draw.text((24,24), t, fill=(255,255,255))
                buf = io.BytesIO()
                img.save(buf, format='PNG')
                buf.seek(0)
                art.image.save(f'art_{i}.png', ContentFile(buf.read()), save=True)
            art.save()
            self.stdout.write(f'Created artwork: {t}')

        # demo orders for 'demo' user
        demo = User.objects.filter(username='demo').first()
        if demo:
            if not Order.objects.filter(user=demo).exists():
                artworks = list(Artwork.objects.all()[:2])
                if artworks:
                    order = Order.objects.create(user=demo, total=0)
                    total = 0
                    pending = OrderStatus.objects.filter(name__iexact='Pending').first()
                    for a in artworks:
                        qty = 1
                        OrderItem.objects.create(order=order, artwork=a, quantity=qty, price=a.price)
                        total += float(a.price) * qty
                    order.total = total
                    if pending:
                        order.status = pending
                    order.save()
                    if pending:
                        OrderStatusHistory.objects.create(order=order, status=pending, changed_by=demo)
                    self.stdout.write(f'Created demo order for user demo (id={order.id})')

        self.stdout.write(self.style.SUCCESS('Seeding complete.'))
