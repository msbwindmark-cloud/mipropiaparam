import threading
import json # <-- Añadimos el import de json para serializar los ingredientes
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.contrib import messages
from django.conf import settings
from .models import Product, Category, Order, OrderItem
from .cart import Cart
from .utils import send_telegram_notification
from django.db import transaction
from django.http import JsonResponse
from .models_moods import EstadoAnimo, IngredienteOrigen 
from groq import Groq
from django.db.models import Q



class HomeView(ListView):
    model = Product
    template_name = 'core/home.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        return Product.objects.filter(is_active=True).prefetch_related('images')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        
        # === NUEVA LÓGICA DINÁMICA DE LA BASE DE DATOS ===
        
        # 1. Pasamos los estados de ánimo al contexto para el bucle HTML
        context['estados_animo'] = EstadoAnimo.objects.all()
        
        # 2. Convertimos los ingredientes al formato exacto de objeto que pide tu JS del mapa
        ingredientes_queryset = IngredienteOrigen.objects.all()
        ingredientes_dict = {}
        for ing in ingredientes_queryset:
            ingredientes_dict[ing.slug] = {
                "name": ing.nombre,
                "coords": [ing.longitud, ing.latitud],
                "info": ing.informacion
            }
        
        # Convertimos el diccionario a una cadena JSON limpia
        context['ingredientes_json'] = json.dumps(ingredientes_dict)
        
        # =================================================
        return context

class ProductDetailView(DetailView):
    model = Product
    template_name = 'core/product_detail.html'
    context_object_name = 'product'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['related_products'] = Product.objects.filter(category=self.object.category).exclude(id=self.object.id)[:4]
        return context

class CategoryListView(ListView):
    model = Product
    template_name = 'core/category_products.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'])
        return Product.objects.filter(category=self.category, is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        context['categories'] = Category.objects.all()
        return context

# Views para el Carrito y Pago
def add_to_cart(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.add(product=product)
    messages.success(request, f"{product.name} añadido al carrito.")
    return redirect('home')


def enviar_notificaciones_segundo_plano(subject, message, recipient_list, tg_message):
    """
    Función auxiliar ejecutada en un hilo paralelo.
    Evita que los retrasos de Gmail o Telegram congelen la web del cliente.
    """
    # 1. Intenta enviar la tanda de correos electrónicos
    try:
        send_mail(
            subject,
            '',
            settings.DEFAULT_FROM_EMAIL,
            recipient_list,
            html_message=message
        )
    except Exception as e:
        print(f"Error asíncrono al enviar email: {e}")

    # 2. Intenta enviar la alerta de Telegram
    try:
        send_telegram_notification(tg_message)
    except Exception as e:
        print(f"Error asíncrono Telegram: {e}")
        
        
def checkout(request):
    cart = Cart(request)
    
    is_cart_empty = True
    for item in cart:
        is_cart_empty = False
        break

    if is_cart_empty:
        messages.warning(request, "Tu carrito está vacío.")
        return redirect('home')

    if request.method == 'POST' and request.user.is_authenticated:
        try:
            with transaction.atomic():
                # 1. Crear el pedido
                order = Order.objects.create(
                    user=request.user,
                    full_name=request.POST.get('full_name'),
                    email=request.POST.get('email'),
                    address=request.POST.get('address'),
                    total_paid=cart.get_total_price(),
                )
                
                # 2. Crear los items del pedido y descontar stock de forma segura
                for item in cart:
                    producto = item['product']
                    cantidad_comprada = int(item['quantity'])
                    
                    producto_db = Product.objects.select_for_update().get(id=producto.id)
                    
                    if producto_db.stock < cantidad_comprada:
                        raise ValueError(
                            f"Lo sentimos, no hay suficiente stock de '{producto_db.name}'. "
                            f"Disponible: {producto_db.stock} unidades."
                        )
                    
                    producto_db.stock -= cantidad_comprada
                    producto_db.save()
                    
                    OrderItem.objects.create(
                        order=order,
                        product=producto_db,
                        price=item['price'],
                        quantity=cantidad_comprada
                    )
                
            # --- FUERA DEL BLOQUE ATÓMICO (La base de datos ya guardó todo con éxito) ---
            
            # 3. Preparar los datos del correo
            subject = f'Confirmación de Pedido #{order.id} - MegaParafarmacia'
            message = render_to_string('core/email_order.html', {
                'order': order,
                'user': request.user,
            })
            
            # Construcción limpia de la lista de destinatarios
            recipient_list = [order.email]
            admin_emails = getattr(settings, 'ADMIN_ORDER_EMAILS', [])
            for email in admin_emails:
                if email not in recipient_list:
                    recipient_list.append(email)
            
            # 4. Preparar el mensaje de Telegram
            tg_message = f"📦 <b>¡Nuevo Pedido Recibido!</b>\n\n" \
                         f"ID: #{order.id}\n" \
                         f"Cliente: {order.full_name}\n" \
                         f"Total: {order.total_paid}€\n" \
                         f"Stock actualizado de forma segura."
            
            # 🔥 TRUCO MÁGICO: Lanzamos el proceso de red pesado en un hilo secundario
            # Esto libera la petición del cliente de inmediato.
            hilo_notificaciones = threading.Thread(
                target=enviar_notificaciones_segundo_plano,
                args=(subject, message, recipient_list, tg_message)
            )
            hilo_notificaciones.start() # Arranca en segundo plano
            
            # 5. Limpiamos carrito y respondemos de inmediato al navegador del usuario
            cart.clear()
            return render(request, 'core/order_success.html', {'order': order})

        except ValueError as e:
            messages.error(request, str(e))
            return redirect('checkout')
        except Exception as e:
            messages.error(request, f"Hubo un error al procesar tu compra: {e}")
            return redirect('checkout')
    
    return render(request, 'core/checkout.html', {'cart': cart})




def checkout_old2(request):
    cart = Cart(request)
    
    # CORRECCIÓN: Comprobamos si el carrito está vacío usando su iterador 
    # o verificando si el precio total es cero, evitando el error de len().
    is_cart_empty = True
    for item in cart:
        is_cart_empty = False
        break

    if is_cart_empty:
        messages.warning(request, "Tu carrito está vacío.")
        return redirect('home')

    if request.method == 'POST' and request.user.is_authenticated:
        try:
            with transaction.atomic():
                # 1. Crear el pedido
                order = Order.objects.create(
                    user=request.user,
                    full_name=request.POST.get('full_name'),
                    email=request.POST.get('email'),
                    address=request.POST.get('address'),
                    total_paid=cart.get_total_price(),
                )
                
                # 2. Crear los items del pedido y descontar stock
                for item in cart:
                    producto = item['product']
                    cantidad_comprada = int(item['quantity'])
                    
                    # Bloqueamos el producto en base de datos para transacciones concurrentes seguras
                    producto_db = Product.objects.select_for_update().get(id=producto.id)
                    
                    # Validamos disponibilidad
                    if producto_db.stock < cantidad_comprada:
                        raise ValueError(
                            f"Lo sentimos, no hay suficiente stock de '{producto_db.name}'. "
                            f"Disponible: {producto_db.stock} unidades."
                        )
                    
                    # Descontamos las unidades
                    producto_db.stock -= cantidad_comprada
                    producto_db.save()
                    
                    # Registramos el elemento comprado
                    OrderItem.objects.create(
                        order=order,
                        product=producto_db,
                        price=item['price'],
                        quantity=cantidad_comprada
                    )
                
            # --- Fuera del bloque atómico si todo ha salido bien ---
            
            # 3. Enviar Email a múltiples destinatarios de forma segura
            subject = f'Confirmación de Pedido #{order.id} - MegaParafarmacia'
            message = render_to_string('core/email_order.html', {
                'order': order,
                'user': request.user,
            })
            
            # Construimos la lista de destinatarios
            # Primero añadimos el correo que el cliente ingresó en la orden
            recipient_list = [order.email]
            
            # Traemos la lista de correos administrativos desde settings si existe
            admin_emails = getattr(settings, 'ADMIN_ORDER_EMAILS', [])
            
            # Sumamos ambas listas (así evitamos duplicados si el admin compra como cliente)
            for email in admin_emails:
                if email not in recipient_list:
                    recipient_list.append(email)
            
            try:
                send_mail(
                    subject,
                    '',
                    settings.DEFAULT_FROM_EMAIL,
                    recipient_list,  # <-- Ahora pasamos la lista completa con todos los correos
                    html_message=message
                )
            except Exception as e:
                print(f"Error al enviar email: {e}")
                messages.warning(request, "Pedido guardado, pero hubo un error al enviar las copias de email.")
            
            # 4. Notificación de Telegram
            try:
                tg_message = f"📦 <b>¡Nuevo Pedido Recibido!</b>\n\n" \
                             f"ID: #{order.id}\n" \
                             f"Cliente: {order.full_name}\n" \
                             f"Total: {order.total_paid}€\n" \
                             f"Stock actualizado de forma segura."
                send_telegram_notification(tg_message)
            except Exception as e:
                print(f"Error Telegram: {e}")
            
            cart.clear()
            return render(request, 'core/order_success.html', {'order': order})

        except ValueError as e:
            messages.error(request, str(e))
            return redirect('checkout')
        except Exception as e:
            messages.error(request, f"Hubo un error al procesar tu compra: {e}")
            return redirect('checkout')
    
    return render(request, 'core/checkout.html', {'cart': cart})



def checkout_old(request):
    cart = Cart(request)
    
    # CORRECCIÓN: Comprobamos si el carrito está vacío usando su iterador 
    # o verificando si el precio total es cero, evitando el error de len().
    is_cart_empty = True
    for item in cart:
        is_cart_empty = False
        break

    if is_cart_empty:
        messages.warning(request, "Tu carrito está vacío.")
        return redirect('home')

    if request.method == 'POST' and request.user.is_authenticated:
        try:
            with transaction.atomic():
                # 1. Crear el pedido
                order = Order.objects.create(
                    user=request.user,
                    full_name=request.POST.get('full_name'),
                    email=request.POST.get('email'),
                    address=request.POST.get('address'),
                    total_paid=cart.get_total_price(),
                )
                
                # 2. Crear los items del pedido y descontar stock
                for item in cart:
                    producto = item['product']
                    cantidad_comprada = int(item['quantity'])
                    
                    # Bloqueamos el producto en base de datos para transacciones concurrentes seguras
                    producto_db = Product.objects.select_for_update().get(id=producto.id)
                    
                    # Validamos disponibilidad
                    if producto_db.stock < cantidad_comprada:
                        raise ValueError(
                            f"Lo sentimos, no hay suficiente stock de '{producto_db.name}'. "
                            f"Disponible: {producto_db.stock} unidades."
                        )
                    
                    # Descontamos las unidades
                    producto_db.stock -= cantidad_comprada
                    producto_db.save()
                    
                    # Registramos el elemento comprado
                    OrderItem.objects.create(
                        order=order,
                        product=producto_db,
                        price=item['price'],
                        quantity=cantidad_comprada
                    )
                
            # --- Fuera del bloque atómico si todo ha salido bien ---
            
            # 3. Enviar Email
            subject = f'Confirmación de Pedido #{order.id} - MegaParafarmacia'
            message = render_to_string('core/email_order.html', {
                'order': order,
                'user': request.user,
            })
            
            try:
                send_mail(
                    subject,
                    '',
                    settings.DEFAULT_FROM_EMAIL,
                    [order.email],
                    html_message=message
                )
            except Exception as e:
                print(f"Error al enviar email: {e}")
                messages.warning(request, "Pedido guardado, pero hubo un error al enviar el email.")
            
            # 4. Notificación de Telegram
            try:
                tg_message = f"📦 <b>¡Nuevo Pedido Recibido!</b>\n\n" \
                             f"ID: #{order.id}\n" \
                             f"Cliente: {order.full_name}\n" \
                             f"Total: {order.total_paid}€\n" \
                             f"Stock actualizado de forma segura."
                send_telegram_notification(tg_message)
            except Exception as e:
                print(f"Error Telegram: {e}")
            
            cart.clear()
            return render(request, 'core/order_success.html', {'order': order})

        except ValueError as e:
            messages.error(request, str(e))
            return redirect('checkout')
        except Exception as e:
            messages.error(request, f"Hubo un error al procesar tu compra: {e}")
            return redirect('checkout')

    return render(request, 'core/checkout.html', {'cart': cart})



def paypal_success(request):
    """Confirmación de pago PayPal y aviso administrativo."""
    cart = Cart(request)
    order_id = request.GET.get('id', 'Desconocido')
    
    tg_message = f"💰 <b>¡NUEVA VENTA PAYPAL!</b>\n\n" \
                 f"ID PayPal: {order_id}\n" \
                 f"Monto: {cart.get_total_price()}€\n" \
                 f"¡Revisa el panel administrativo!"
    send_telegram_notification(tg_message)
    
    cart.clear()
    return render(request, 'core/order_success.html')




def remove_from_cart(request, product_id):
    """Elimina un producto por completo del carrito"""
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    messages.success(request, f"{product.name} ha sido eliminado del carrito.")
    return redirect('checkout') # Ajusta 'cart_detail' al nombre de la URL de la vista de tu carrito



def update_cart_quantity(request, product_id):
    """Aumenta, disminuye o actualiza la cantidad de un producto"""
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        action = request.POST.get('action') # Puede ser 'add', 'subtract' o un número directo
        
        if action == 'add':
            # Validamos si hay stock físico disponible antes de aumentar en el carrito
            cart_item = cart.cart.get(str(product.id), {'quantity': 0})
            if product.stock > cart_item['quantity']:
                cart.add(product=product, quantity=1)
                messages.success(request, f"Cantidad de {product.name} actualizada.")
            else:
                messages.warning(request, f"No puedes añadir más unidades. Stock máximo alcanzado.")
                
        elif action == 'subtract':
            # Si bajamos de 1, eliminamos el producto del carrito automáticamente
            cart_item = cart.cart.get(str(product.id), {'quantity': 0})
            if cart_item['quantity'] > 1:
                # Tu método add() suma cantidades, pasamos -1 para restar
                cart.add(product=product, quantity=-1)
            else:
                cart.remove(product)
            messages.success(request, f"Cantidad de {product.name} actualizada.")
            
    return redirect('checkout')

def clear_cart(request):
    """Vacía el carrito por completo"""
    cart = Cart(request)
    cart.clear()
    messages.success(request, "El carrito se ha vaciado correctamente.")
    return redirect('checkout')



def ultima_compra_api(request):
    # Traemos el último pedido de tu base de datos (sea "Pendiente" o lo que sea)
    ultimo_pedido = Order.objects.order_by('-created_at').first()

    if ultimo_pedido:
        try:
            # Intentamos sacar el producto. Si da error por la estructura de tu modelo, 
            # saltará al 'except' de abajo de forma segura.
            primer_item = ultimo_pedido.items.first() 
            producto_nombre = primer_item.product.name if primer_item else "un producto de bienestar"
        except Exception:
            producto_nombre = "un producto de parafarmacia"
        
        # Filtramos el nombre del cliente (moha)
        nombre_anonimo = "Un cliente"
        if ultimo_pedido.full_name:
            nombre_anonimo = ultimo_pedido.full_name.split()[0]
        elif ultimo_pedido.user and ultimo_pedido.user.username:
            nombre_anonimo = ultimo_pedido.user.username.capitalize()

        # Usamos la dirección si existe
        ciudad = "España"
        if ultimo_pedido.address:
            ciudad = ultimo_pedido.address

        return JsonResponse({
            'hay_compra': True,
            'comprador': f"{nombre_anonimo} en {ciudad}",
            'producto': producto_nombre
        })
        
    return JsonResponse({'hay_compra': False})





def asesor_ia_api(request):
    """Elige el producto ideal usando Python en el backend y usa Groq SOLO para redactar la frase comercial."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            mood = data.get('mood', '').lower()
            
            # 1. Traemos todos los productos activos
            productos_db = Product.objects.filter(is_active=True)
            
            # 2. Tu lógica de negocio original mapeada en Python (Rápida, robusta e inmune a errores de tokens)
            producto_elegido = None
            
            if 'cansado' in mood or 'energía' in mood or 'energia' in mood:
                # Busca el primer producto que contenga estas palabras clave
                producto_elegido = productos_db.filter(name__icontains='maca').first() or productos_db.filter(name__icontains='vitamina').first() or productos_db.first()
            elif 'estres' in mood or 'ansioso' in mood or 'calma' in mood or 'relax' in mood:
                producto_elegido = productos_db.filter(name__icontains='magnesio').first() or productos_db.filter(name__icontains='relax').first() or productos_db.filter(name__icontains='aromaterapia').first() or productos_db.first()
            elif 'concentra' in mood or 'foco' in mood or 'cerebro' in mood:
                producto_elegido = productos_db.filter(name__icontains='omega').first() or productos_db.filter(name__icontains='memoria').first() or productos_db.first()
            elif 'brillar' in mood or 'piel' in mood or 'pelo' in mood or 'belleza' in mood:
                producto_elegido = productos_db.filter(name__icontains='colágeno').first() or productos_db.filter(name__icontains='piel').first() or productos_db.first()
            
            # Si no ha entrado en ningún filtro, seleccionamos el primer producto por defecto
            if not producto_elegido and productos_db.exists():
                producto_elegido = productos_db.first()

            if not producto_elegido:
                return JsonResponse({"error": "No hay productos en la base de datos"}, status=404)

            # 3. Llamamos a Groq únicamente para generar el texto comercial personalizado (Gasta poquísimos tokens)
            client = Groq(api_key=settings.GROQ_API_KEY)
            
            prompt_texto = f"Escribe una sola frase muy corta, empática, profesional y comercial en español dirigida a un cliente de farmacia que dice estar '{mood}', recomendándole el producto '{producto_elegido.name}'."
            
            chat_completion = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "Eres un farmacéutico experto. Responde únicamente con la frase solicitada, sin introducciones ni marcas de formato."},
                    {"role": "user", "content": prompt_texto}
                ],
                temperature=0.6
            )
            
            explicacion_ia = chat_completion.choices[0].message.content.strip()
            
            # 4. Devolvemos la respuesta perfecta al JavaScript
            return JsonResponse({
                "producto_id": producto_elegido.id,
                "explicacion": explicacion_ia
            })
            
        except Exception as e:
            print("Error en Asesor:", str(e))
            return JsonResponse({"error": "Error interno del servidor"}, status=500)
            
    return JsonResponse({"error": "Método no permitido"}, status=400)