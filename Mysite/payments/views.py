import stripe
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .models import UserProfile, TokenTransaction

stripe.api_key = settings.STRIPE_SECRET_KEY

TOKEN_PACKAGES = [
    {'id': 'pkg_10',  'tokens': 10,  'price_cents': 1000,  'price_display': '$10.00 MXN'},
    {'id': 'pkg_50',  'tokens': 50,  'price_cents': 4000,  'price_display': '$40.00 MXN'},
    {'id': 'pkg_100', 'tokens': 100, 'price_cents': 7000,  'price_display': '$70.00 MXN'},
]


@login_required
def select_package(request):
    return render(request, 'payments/select_package.html', {'packages': TOKEN_PACKAGES})


@login_required
def create_checkout_session(request):
    pkg_id = request.POST.get('package_id')
    package = next((p for p in TOKEN_PACKAGES if p['id'] == pkg_id), None)
    if not package:
        return redirect('payments:select_package')
    base_url = request.build_absolute_uri('/').rstrip('/')
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'mxn',
                    'unit_amount': package['price_cents'],
                    'product_data': {'name': f"{package['tokens']} Tokens — Personajes Ilustres"},
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=base_url + '/payments/success/?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=base_url + '/payments/cancel/',
            metadata={
                'user_id': str(request.user.id),
                'token_amount': str(package['tokens']),
            },
        )
    except stripe.error.StripeError:
        messages.error(request, 'Ocurrió un error al conectar con el servicio de pago. Intenta de nuevo.')
        return redirect('payments:select_package')
    return redirect(session.url, permanent=False)


@login_required
def payment_success(request):
    return render(request, 'payments/success.html')


@login_required
def payment_cancel(request):
    return render(request, 'payments/cancel.html')


@csrf_exempt
@require_POST
def stripe_webhook(request):
    payload = request.body
    sig_header = request.headers.get('Stripe-Signature', '')
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)
    except (ValueError, stripe.error.SignatureVerificationError):
        return HttpResponse(status=400)
    if event.type == 'checkout.session.completed':
        session = event.data.object
        if session.payment_status != 'paid':
            return HttpResponse(status=200)
        meta = session.metadata if session.metadata else {}
        user_id = meta['user_id'] if 'user_id' in meta else None
        token_amount = meta['token_amount'] if 'token_amount' in meta else None
        if user_id and token_amount:
            try:
                profile = UserProfile.objects.get(user_id=int(user_id))
                profile.tokens += int(token_amount)
                profile.save()
                cache.delete(f'user_tokens_{user_id}')
                TokenTransaction.objects.get_or_create(
                    stripe_session_id=session.id,
                    defaults={
                        'user_id': int(user_id),
                        'tokens': int(token_amount),
                        'amount_cents': session.amount_total or 0,
                    }
                )
            except UserProfile.DoesNotExist:
                pass
    return HttpResponse(status=200)
