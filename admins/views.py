from django.shortcuts import render,HttpResponse
from django.contrib import messages
from users.models import BitUserRegisterModel,BlockChainLedger
from agents.models import BitAgentRegisterModel
from .models import cryptcurrencyratemodel,CurrencyUpdateModel
import string
import random
from datetime import date
from django.db.models import Sum



from datetime import date
from decimal import Decimal
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from .models import cryptcurrencyratemodel, CurrencyUpdateModel


# Create your views here.

def adminlogincheck(request):
    if request.method=='POST':
        usrid = request.POST.get('adminid')
        pswd  = request.POST.get('pswd')
        print("User ID is = ", usrid)
        if usrid == 'admin' and pswd == 'admin':
            return render(request, 'admins/adminhome.html')
        else:
            messages.success(request, 'Please Check Your Login Details')
    return render(request, 'admins.html')

def viewusers(request):
    dict = BitUserRegisterModel.objects.all()
    return render(request, 'admins/userslist.html', {'objects': dict})

def viewagents(request):
    dict = BitAgentRegisterModel.objects.all()
    return render(request,'admins/agentslist.html',{'objects':dict})
def activatewaitedusers(request):
    if request.method=='GET':
        id = request.GET.get('uid')
        status = 'activated'
        print("PID = ", id, status)
        authkey = genSecretKey(8)
        BitUserRegisterModel.objects.filter(id=id).update(status=status,authkey=authkey)
        registerusers = BitUserRegisterModel.objects.all()
        return render(request, 'admins/userslist.html', {'objects': registerusers})
def activatewaitedagents(request):
    if request.method=='GET':
        id = request.GET.get('uid')
        status = 'activated'
        print("PID = ", id, status)
        authkey = genSecretKey(8)
        BitAgentRegisterModel.objects.filter(id=id).update(status=status, authkey=authkey)
        registerusers = BitAgentRegisterModel.objects.all()
        return render(request, 'admins/agentslist.html', {'objects': registerusers})

def genSecretKey(stringLength=8):
    """Generate a random string of letters and digits """
    lettersAndDigits = string.ascii_letters + string.digits
    return ''.join(random.choice(lettersAndDigits) for i in range(stringLength))

def currentrate(request):
    dict = cryptcurrencyratemodel.objects.all()
    dict2 = CurrencyUpdateModel.objects.all()
    return render(request,'admins/cryptoratecurrent.html',{'objects':dict,'objects1':dict2})



def updatecryptocurrency(request, curr):
    rate = request.GET.get('rate')

    # Validation
    if rate is None:
        return HttpResponse("Rate is required")

    try:
        incrementRate = Decimal(rate)
    except:
        return HttpResponse("Invalid rate value")

    # Get currency safely
    check = get_object_or_404(cryptcurrencyratemodel, currencytype=curr)

    currentRate = Decimal(check.doller)
    currentRupee = Decimal(check.rupee)
    originalDollerrate = Decimal(check.originalprice)

    today = date.today()

    # ---------------- INCREASE ----------------
    if incrementRate > 0:

        newCurrencyVal = (incrementRate * currentRate) / 100
        newRupee = (incrementRate * currentRupee) / 100

        changes = currentRate + newCurrencyVal
        newRup = currentRupee + newRupee

    # ---------------- DECREASE ----------------
    elif incrementRate < 0:

        newCurrencyVal = (abs(incrementRate) * currentRate) / 100
        newRupee = (abs(incrementRate) * currentRupee) / 100

        changes = currentRate - newCurrencyVal
        newRup = currentRupee - newRupee

    else:
        return HttpResponse("Conversion rate cannot be zero")

    # Profit or Loss
    currencygain = 'Gain' if changes > currentRate else 'Loss'

    # ---------------- UPDATE OR CREATE (FIX) ----------------
    CurrencyUpdateModel.objects.update_or_create(
        currencyname=curr,
        changedate=today,
        defaults={
            'conversionRate': rate,
            'newCurrencyValue': changes,
            'originalCurrencyValue': originalDollerrate,
            'chnageValue': changes,
            'profitorloss': currencygain
        }
    )

    # Update current price
    cryptcurrencyratemodel.objects.filter(currencytype=curr).update(
        doller=changes,
        rupee=newRup
    )

    # Fetch data for UI
    dict1 = cryptcurrencyratemodel.objects.all()
    dict2 = CurrencyUpdateModel.objects.all()

    return render(
        request,
        'admins/cryptoratecurrent.html',
        {'objects': dict1, 'objects1': dict2}
    )



def AdminGetLedger(request):
    check = BlockChainLedger.objects.aggregate(Sum('blockchainmoney'))
    x = check.get("blockchainmoney__sum")
    x = round(x, 2)
    print('Totoal Ledger Sum ', x)
    dict = BlockChainLedger.objects.all()
    return render(request, 'admins/adminsblock.html', {'objects': dict, 'ledger': x})