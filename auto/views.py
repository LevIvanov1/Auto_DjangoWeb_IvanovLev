from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Min
from datetime import datetime
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Blog, Comment, Category, CatalogItem, Order, OrderItem, Configuration
from .forms import (
    PoolForm,
    CommentForm,
    BlogForm,
    CategoryForm,
    CatalogItemForm,
    ManagerCreationForm,
    ClientCreationForm,
    ConfigurationForm,
)


def is_client(user):
    return user.is_authenticated and not user.is_staff and not user.is_superuser


def is_manager(user):
    return user.is_staff


def is_admin(user):
    return user.is_superuser


def index(request):
    return render(request, 'Auto_DjangoWeb_IvanovLev/index.html')


def about(request):
    return render(request, 'Auto_DjangoWeb_IvanovLev/about.html')


def links(request):
    return render(request, 'Auto_DjangoWeb_IvanovLev/links.html')


def contact(request):
    return render(request, 'Auto_DjangoWeb_IvanovLev/contacts.html')


@user_passes_test(is_admin)
def admin_dashboard(request):
    return render(request, 'Auto_DjangoWeb_IvanovLev/admin_dashboard.html')


def pool(request):
    data = None
    if request.method == 'POST':
        form = PoolForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            form = None
    else:
        form = PoolForm()

    return render(request, 'Auto_DjangoWeb_IvanovLev/pool.html', {'form': form, 'data': data})


def registration(request):
    if request.method == "POST":
        regform = UserCreationForm(request.POST)
        if regform.is_valid():
            reg_f = regform.save(commit=False)
            reg_f.is_staff = False
            reg_f.is_active = True
            reg_f.is_superuser = False
            reg_f.date_joined = datetime.now()
            reg_f.last_login = datetime.now()
            reg_f.save()
            return redirect('home')
    else:
        regform = UserCreationForm()

    return render(request, 'Auto_DjangoWeb_IvanovLev/registration.html', {'regform': regform})


def blog(request):
    posts = Blog.objects.all()
    return render(request, 'Auto_DjangoWeb_IvanovLev/blog.html', {
        'title': 'Блог',
        'posts': posts,
    })


def blogpost(request, parametr):
    post_1 = get_object_or_404(Blog, id=parametr)
    comments = Comment.objects.filter(post=post_1)

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment_f = form.save(commit=False)
            comment_f.author = request.user
            comment_f.date = datetime.now()
            comment_f.post = post_1
            comment_f.save()
            return redirect('blogpost', parametr=post_1.id)
    else:
        form = CommentForm()

    return render(request, 'Auto_DjangoWeb_IvanovLev/blogpost.html', {
        'post_1': post_1,
        'comments': comments,
        'form': form,
    })


@user_passes_test(is_admin)
def newpost(request):
    if request.method == "POST":
        blogform = BlogForm(request.POST, request.FILES)
        if blogform.is_valid():
            blog_f = blogform.save(commit=False)
            blog_f.posted = datetime.now()
            blog_f.author = request.user
            blog_f.save()
            return redirect('blog')
    else:
        blogform = BlogForm()

    return render(request, 'Auto_DjangoWeb_IvanovLev/newpost.html', {'blogform': blogform})


def videopost(request):
    return render(request, 'Auto_DjangoWeb_IvanovLev/videopost.html', {'title': 'Видео'})


def catalog(request):
    categories = Category.objects.all()
    return render(request, 'Auto_DjangoWeb_IvanovLev/catalog.html', {'categories': categories})


def category(request, category_id):
    category_obj = get_object_or_404(Category, id=category_id)
    items = CatalogItem.objects.filter(category=category_obj).annotate(
        min_config_price=Min('configurations__price')
    )
    return render(request, 'Auto_DjangoWeb_IvanovLev/category.html', {'category': category_obj, 'items': items})


def catalog_item(request, item_id):
    item = get_object_or_404(CatalogItem, id=item_id)
    return render(request, 'Auto_DjangoWeb_IvanovLev/catalog_item.html', {'item': item})


@user_passes_test(is_admin)
def add_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('catalog')
    else:
        form = CategoryForm()
    return render(request, 'Auto_DjangoWeb_IvanovLev/add_category.html', {'form': form})


@user_passes_test(is_admin)
def add_catalog_item(request):
    if request.method == 'POST':
        form = CatalogItemForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('admin_catalog')
    else:
        form = CatalogItemForm()
    return render(request, 'Auto_DjangoWeb_IvanovLev/add_catalog_item.html', {'form': form})


@user_passes_test(is_client)
def cart_view(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0
    for key, quantity in cart.items():
        if key.startswith('config_'):
            config = Configuration.objects.filter(id=int(key.replace('config_', ''))).first()
            if config:
                item_total = config.price * quantity
                total += item_total
                items.append({
                    'type': 'config',
                    'config': config,
                    'product': config.car,
                    'name': f"{config.car.name} — {config.name}",
                    'price': config.price,
                    'quantity': quantity,
                    'item_total': item_total,
                    'key': key,
                })
        else:
            product = CatalogItem.objects.filter(id=int(key)).first()
            if product:
                item_total = product.price * quantity
                total += item_total
                items.append({
                    'type': 'car',
                    'product': product,
                    'name': product.name,
                    'price': product.price,
                    'quantity': quantity,
                    'item_total': item_total,
                    'key': key,
                })
    return render(request, 'Auto_DjangoWeb_IvanovLev/cart.html', {'items': items, 'total': total})


@login_required
def cart_add(request, product_id):
    if request.user.is_staff or request.user.is_superuser:
        return redirect('catalog')
    product = get_object_or_404(CatalogItem, id=product_id)
    cart = request.session.get('cart', {})
    current = cart.get(str(product_id), 0)
    if current < product.stock:
        cart[str(product_id)] = current + 1
        request.session['cart'] = cart
    return redirect('cart')


@login_required
def cart_add_config(request, config_id):
    if request.user.is_staff or request.user.is_superuser:
        return redirect('catalog')
    config = get_object_or_404(Configuration, id=config_id)
    if config.stock <= 0:
        return redirect('catalog_item', item_id=config.car.id)
    cart = request.session.get('cart', {})
    key = f"config_{config_id}"
    current = cart.get(key, 0)
    if current < config.stock:
        cart[key] = current + 1
        request.session['cart'] = cart
    return redirect('cart')


@user_passes_test(is_client)
def cart_remove(request, key):
    cart = request.session.get('cart', {})
    if key in cart:
        del cart[key]
    request.session['cart'] = cart
    return redirect('cart')


@user_passes_test(is_client)
def cart_update(request, key):
    if request.method == 'POST':
        raw = request.POST.get('quantity', '1').strip()
        try:
            quantity = int(raw)
        except ValueError:
            quantity = 1

        cart = request.session.get('cart', {})
        max_qty = 0
        if key.startswith('config_'):
            config = Configuration.objects.filter(id=int(key.replace('config_', ''))).first()
            if config:
                max_qty = config.stock
        else:
            product = CatalogItem.objects.filter(id=int(key)).first()
            if product:
                max_qty = product.stock

        if quantity > max_qty:
            quantity = max_qty
            messages.warning(request, f"Максимальное доступное количество — {max_qty} шт.")
        if quantity <= 0:
            cart.pop(key, None)
        else:
            cart[key] = quantity
        request.session['cart'] = cart
    return redirect('cart')


@user_passes_test(is_client)
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('cart')
    for key, quantity in cart.items():
        if key.startswith('config_'):
            config = Configuration.objects.get(id=int(key.replace('config_', '')))
            if config.stock < quantity:
                messages.error(request, f"«{config.car.name} — {config.name}»: в наличии только {config.stock} шт.")
                return redirect('cart')
        else:
            product = CatalogItem.objects.get(id=int(key))
            if product.stock < quantity:
                messages.error(request, f"«{product.name}»: в наличии только {product.stock} шт.")
                return redirect('cart')
    order = Order.objects.create(user=request.user, total_price=0)
    total = 0
    for key, quantity in cart.items():
        if key.startswith('config_'):
            config = Configuration.objects.get(id=int(key.replace('config_', '')))
            OrderItem.objects.create(
                order=order,
                product=config.car,
                configuration=config,
                price=config.price,
                quantity=quantity,
            )
            total += config.price * quantity
            config.stock -= quantity
            config.save()
        else:
            product = CatalogItem.objects.get(id=int(key))
            OrderItem.objects.create(
                order=order,
                product=product,
                price=product.price,
                quantity=quantity,
            )
            total += product.price * quantity
            product.stock -= quantity
            product.save()
    order.total_price = total
    order.save()
    request.session['cart'] = {}
    return redirect('my_orders')


@user_passes_test(is_client)
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status == 'new':
        for item in order.items.all():
            if item.configuration:
                item.configuration.stock += item.quantity
                item.configuration.save()
            else:
                item.product.stock += item.quantity
                item.product.save()
        order.status = 'cancelled'
        order.save()
    return redirect('my_orders')


@user_passes_test(is_client)
def edit_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status != 'new':
        return redirect('my_orders')

    cart = request.session.get('cart', {})
    for item in order.items.all():
        if item.configuration:
            key = f"config_{item.configuration.id}"
            cart[key] = cart.get(key, 0) + item.quantity
            item.configuration.stock += item.quantity
            item.configuration.save()
        else:
            pid = str(item.product.id)
            cart[pid] = cart.get(pid, 0) + item.quantity
            item.product.stock += item.quantity
            item.product.save()
    request.session['cart'] = cart

    order.status = 'cancelled'
    order.save()
    return redirect('my_orders')


@user_passes_test(is_client)
def my_orders(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'Auto_DjangoWeb_IvanovLev/my_orders.html', {'orders': orders})


@user_passes_test(is_manager)
def manager_orders(request):
    orders = Order.objects.prefetch_related('items__product', 'items__configuration')
    transitions = {
        'new': [('confirmed', 'В обработке'), ('cancelled', 'Отменить')],
        'confirmed': [('completed', 'Выполнен'), ('cancelled', 'Отменить')],
        'cancelled': [],
        'completed': [],
    }
    return render(request, 'Auto_DjangoWeb_IvanovLev/manager_orders.html', {
        'orders': orders,
        'transitions': transitions,
    })


@user_passes_test(is_manager)
def order_status(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        new_status = request.POST.get('status')
        allowed = {
            'new': ['confirmed', 'cancelled'],
            'confirmed': ['completed', 'cancelled'],
            'cancelled': [],
            'completed': [],
        }
        if new_status in allowed.get(order.status, []):
            if new_status == 'cancelled':
                for item in order.items.all():
                    if item.configuration:
                        item.configuration.stock += item.quantity
                        item.configuration.save()
                    else:
                        item.product.stock += item.quantity
                        item.product.save()
            order.status = new_status
            order.save()
    return redirect('manager_orders')


@user_passes_test(is_admin)
def admin_catalog(request):
    categories = Category.objects.all()
    items = CatalogItem.objects.all()
    return render(request, 'Auto_DjangoWeb_IvanovLev/admin_catalog.html', {
        'categories': categories,
        'items': items,
    })


@user_passes_test(is_admin)
def toggle_role(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user.is_superuser:
        return redirect('admin_users')
    if request.method == 'POST':
        user.is_staff = not user.is_staff
        user.save()
    return redirect('admin_users')


@user_passes_test(is_admin)
def edit_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect('admin_catalog')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'Auto_DjangoWeb_IvanovLev/edit_form.html', {
        'form': form,
        'title': 'Редактировать категорию',
    })


@user_passes_test(is_admin)
def delete_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    if request.method == 'POST':
        category.delete()
    return redirect('admin_catalog')


@user_passes_test(is_admin)
def edit_catalog_item(request, item_id):
    item = get_object_or_404(CatalogItem, id=item_id)
    if request.method == 'POST':
        form = CatalogItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            return redirect('admin_catalog')
    else:
        form = CatalogItemForm(instance=item)
    return render(request, 'Auto_DjangoWeb_IvanovLev/edit_form.html', {
        'form': form,
        'title': 'Редактировать товар',
    })


@user_passes_test(is_admin)
def delete_catalog_item(request, item_id):
    item = get_object_or_404(CatalogItem, id=item_id)
    if request.method == 'POST':
        item.delete()
    return redirect('admin_catalog')


@user_passes_test(is_admin)
def admin_news(request):
    posts = Blog.objects.all()
    return render(request, 'Auto_DjangoWeb_IvanovLev/admin_news.html', {'posts': posts})


@user_passes_test(is_admin)
def edit_post(request, post_id):
    post = get_object_or_404(Blog, id=post_id)
    if request.method == 'POST':
        form = BlogForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('admin_news')
    else:
        form = BlogForm(instance=post)
    return render(request, 'Auto_DjangoWeb_IvanovLev/edit_form.html', {
        'form': form,
        'title': 'Редактировать статью',
    })


@user_passes_test(is_admin)
def delete_post(request, post_id):
    post = get_object_or_404(Blog, id=post_id)
    if request.method == 'POST':
        post.delete()
    return redirect('admin_news')


@user_passes_test(is_admin)
def admin_users(request):
    clients = User.objects.filter(is_staff=False, is_superuser=False)
    managers = User.objects.filter(is_staff=True, is_superuser=False)
    return render(request, 'Auto_DjangoWeb_IvanovLev/admin_users.html', {
        'clients': clients,
        'managers': managers,
    })


@user_passes_test(is_admin)
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user.is_superuser:
        return redirect('admin_users')
    if request.method == 'POST':
        user.delete()
    return redirect('admin_users')


@user_passes_test(is_admin)
def register_manager(request):
    if request.method == 'POST':
        form = ManagerCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_users')
    else:
        form = ManagerCreationForm()
    return render(request, 'Auto_DjangoWeb_IvanovLev/edit_form.html', {
        'form': form,
        'title': 'Регистрация менеджера',
    })


@user_passes_test(is_manager)
def manager_stock(request):
    items = CatalogItem.objects.all()
    configs = Configuration.objects.all()
    return render(request, 'Auto_DjangoWeb_IvanovLev/manager_stock.html', {
        'items': items,
        'configs': configs,
    })


@user_passes_test(is_manager)
def stock_update(request, item_id):
    item = get_object_or_404(CatalogItem, id=item_id)
    if request.method == 'POST':
        try:
            item.stock = int(request.POST.get('stock', 0))
            item.save()
        except ValueError:
            pass
    return redirect('manager_stock')


@user_passes_test(is_manager)
def stock_update_config(request, config_id):
    config = get_object_or_404(Configuration, id=config_id)
    if request.method == 'POST':
        try:
            config.stock = int(request.POST.get('stock', 0))
            config.save()
        except ValueError:
            pass
    return redirect('manager_stock')


@user_passes_test(is_admin)
def register_client(request):
    if request.method == 'POST':
        form = ClientCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_users')
    else:
        form = ClientCreationForm()
    return render(request, 'Auto_DjangoWeb_IvanovLev/edit_form.html', {
        'form': form,
        'title': 'Регистрация клиента',
    })


@user_passes_test(is_admin)
def admin_configurations(request, item_id):
    item = get_object_or_404(CatalogItem, id=item_id)
    configs = item.configurations.all()
    return render(request, 'Auto_DjangoWeb_IvanovLev/admin_configurations.html', {
        'item': item,
        'configs': configs,
    })


@user_passes_test(is_admin)
def add_configuration(request, item_id):
    item = get_object_or_404(CatalogItem, id=item_id)
    if request.method == 'POST':
        form = ConfigurationForm(request.POST)
        if form.is_valid():
            config = form.save(commit=False)
            config.car = item
            config.save()
            item.has_configurations = True
            item.save()
            return redirect('admin_configurations', item_id=item.id)
    else:
        form = ConfigurationForm()
    return render(request, 'Auto_DjangoWeb_IvanovLev/edit_form.html', {
        'form': form,
        'title': f'Добавить комплектацию для {item.name}',
    })


@user_passes_test(is_admin)
def edit_configuration(request, config_id):
    config = get_object_or_404(Configuration, id=config_id)
    if request.method == 'POST':
        form = ConfigurationForm(request.POST, instance=config)
        if form.is_valid():
            form.save()
            return redirect('admin_configurations', item_id=config.car.id)
    else:
        form = ConfigurationForm(instance=config)
    return render(request, 'Auto_DjangoWeb_IvanovLev/edit_form.html', {
        'form': form,
        'title': f'Редактировать комплектацию: {config.name}',
    })


@user_passes_test(is_admin)
def delete_configuration(request, config_id):
    config = get_object_or_404(Configuration, id=config_id)
    item = config.car
    if request.method == 'POST':
        config.delete()
        if not item.configurations.exists():
            item.has_configurations = False
            item.save()
    return redirect('admin_configurations', item_id=item.id)