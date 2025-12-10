from django.shortcuts import render
def accueil(request):
    return render(request, 'acceuil.html')
def a_propos(request):
    return render(request, 'a_propos.html')