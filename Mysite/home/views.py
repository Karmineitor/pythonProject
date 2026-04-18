import hashlib
import hmac
import subprocess
from decouple import config
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from ilustres.models import IlustresModel


def home(request):
    ilustresModel = IlustresModel.objects.all()
    return render(request, "home/home.html", {"IlustresModel": ilustresModel})


@csrf_exempt
def github_webhook(request):
    if request.method != 'POST':
        return HttpResponseForbidden('Method not allowed')

    secret = config('WEBHOOK_SECRET').encode()
    signature = request.headers.get('X-Hub-Signature-256', '')
    expected = 'sha256=' + hmac.new(secret, request.body, hashlib.sha256).hexdigest()

    if not hmac.compare_digest(signature, expected):
        return HttpResponseForbidden('Invalid signature')

    subprocess.run(['git', 'pull'], cwd=config('REPO_PATH', default='/home/roelver/pythonProject'))

    wsgi_path = config('WSGI_PATH', default='/var/www/www_hefestosoft_dev_wsgi.py')
    subprocess.run(['touch', wsgi_path])

    return HttpResponse('OK')