from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from decimal import Decimal, InvalidOperation

from .models import Viatura


@login_required
def dashboard(request):

    total_viaturas = Viatura.objects.count()
    viaturas_recentes = Viatura.objects.all().order_by('-id')[:5]

    marcas = Viatura.objects.values('marca').annotate(total=Count('marca'))

    labels = [m['marca'] for m in marcas]
    valores = [m['total'] for m in marcas]

    return render(request, 'viaturas/dashboard.html', {
        'total_viaturas': total_viaturas,
        'viaturas_recentes': viaturas_recentes,
        'labels': labels,
        'valores': valores
    })


def login_view(request):

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('dashboard')

        return render(request, 'viaturas/login.html', {
            'error': 'Credenciais inválidas'
        })

    return render(request, 'viaturas/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def lista_viaturas(request):
    viaturas = Viatura.objects.all().order_by('-id')
    return render(request, 'viaturas/lista.html', {'viaturas': viaturas})


@login_required
def adicionar_viatura(request):

    if request.method == 'POST':

        marca = request.POST.get('marca', '').strip()
        modelo = request.POST.get('modelo', '').strip()
        ano = request.POST.get('ano', '').strip()
        preco = request.POST.get('preco', '').strip()

        if not marca or not modelo or not ano or not preco:
            return render(request, 'viaturas/form.html', {
                'viatura': None,
                'error': 'Preencha todos os campos'
            })

        try:
            Viatura.objects.create(
                marca=marca,
                modelo=modelo,
                ano=int(ano),
                preco=Decimal(preco)
            )

        except (ValueError, InvalidOperation):
            return render(request, 'viaturas/form.html', {
                'viatura': None,
                'error': 'Ano ou preço inválido'
            })

        return redirect('lista')

    return render(request, 'viaturas/form.html', {'viatura': None})


@login_required
def editar_viatura(request, id):

    viatura = get_object_or_404(Viatura, id=id)

    if request.method == 'POST':

        try:
            viatura.marca = request.POST.get('marca')
            viatura.modelo = request.POST.get('modelo')
            viatura.ano = int(request.POST.get('ano'))
            viatura.preco = Decimal(request.POST.get('preco'))

            viatura.save()

            return redirect('lista')

        except (ValueError, InvalidOperation):
            return render(request, 'viaturas/form.html', {
                'viatura': viatura,
                'error': 'Dados inválidos'
            })

    return render(request, 'viaturas/form.html', {'viatura': viatura})


@login_required
def eliminar_viatura(request, id):

    viatura = get_object_or_404(Viatura, id=id)

    if request.method == 'POST':
        viatura.delete()

    return redirect('lista')