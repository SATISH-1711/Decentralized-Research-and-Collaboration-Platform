from django.shortcuts import redirect, render
from datetime import datetime
from django.template import RequestContext
from django.contrib import messages
from django.http import HttpResponse
from django.core.files.storage import FileSystemStorage
import os
import json
from web3 import Web3, HTTPProvider
import base64
from datetime import date

global username, profileList, usersList, research_id
global contract, web3

#function to call contract
def getContract():
    global contract, web3
    blockchain_address = 'http://127.0.0.1:9545'
    web3 = Web3(HTTPProvider(blockchain_address))
    web3.eth.defaultAccount = web3.eth.accounts[0]
    compiled_contract_path = 'Research.json' #Research contract file
    deployed_contract_address = '0x212ab24b178C8B097f502B3B4772C54fc86EEda5' #contract address
    with open(compiled_contract_path) as file:
        contract_json = json.load(file)  # load contract info as JSON
        contract_abi = contract_json['abi']  # fetch contract's abi - necessary to call its functions
    file.close()
    contract = web3.eth.contract(address=deployed_contract_address, abi=contract_abi)
getContract()

def getUsersList():
    global usersList, contract
    usersList = []
    count = contract.functions.getUserCount().call()
    for i in range(0, count):
        user = contract.functions.getUsername(i).call()
        password = contract.functions.getPassword(i).call()
        phone = contract.functions.getPhone(i).call()
        email = contract.functions.getEmail(i).call()
        usertype = contract.functions.getUserType(i).call()
        usersList.append([user, password, phone, email, usertype])

def getProfileList():
    global profileList, contract
    profileList = []
    count = contract.functions.getProfileCount().call()
    for i in range(0, count):
        pname = contract.functions.getProfileName(i).call()
        rid = contract.functions.getResearchId(i).call()
        rwork = contract.functions.getResearchWork(i).call()
        desc = contract.functions.getDescription(i).call()
        technology = contract.functions.getTechnologies(i).call()
        expertise = contract.functions.getExpertise(i).call()
        required_funds = contract.functions.getRequiredFunds(i).call()
        status = contract.functions.getFundingStatus(i).call()
        upload_date = contract.functions.getUploadDate(i).call()
        profileList.append([pname, rid, rwork, desc, technology, expertise, required_funds, status, upload_date])

getUsersList()
getProfileList()
def ViewReleaseFunds(request):
    if request.method == 'GET':
        global profileList
        username = request.session.get('username')
        if not username:
            return HttpResponse("Please login first.")

        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Researcher Name</font></th>'
        output+='<th><font size=3 color=black>Research ID</font></th>'
        output+='<th><font size=3 color=black>Research Work</font></th>'
        output+='<th><font size=3 color=black>Funder Name</font></th>'
        output+='<th><font size=3 color=black>Release Amount</font></th>'
        output+='<th><font size=3 color=black>Release Date</font></th></tr>'

        for plist in profileList:
            if 'Approved' in plist[7]:
                funds = plist[7].split("\n")[1:]  # Skip 'Approved' line
                for entry in funds:
                    arr = entry.split("#")
                    if len(arr) == 3 and arr[0] == username:
                        output += f'<tr><td><font size=3 color=black>{plist[0]}</font></td>'
                        output += f'<td><font size=3 color=black>{plist[1]}</font></td>'
                        output += f'<td><font size=3 color=black>{plist[2]}</font></td>'
                        output += f'<td><font size=3 color=black>{arr[0]}</font></td>'
                        output += f'<td><font size=3 color=black>{arr[1]}</font></td>'
                        output += f'<td><font size=3 color=black>{arr[2]}</font></td></tr>'
        
        output += "</table><br/><br/><br/><br/>"
        context = {'data': output}
        return render(request, 'FunderScreen.html', context)
def ReleaseFundAction(request):
    if request.method == 'POST':
        global profileList
        username = request.session.get('username')  # Get username from session
        if not username:
            return HttpResponse("Please login first.")

        rid = request.POST.get('t1', '')
        amount = request.POST.get('t2', '')
        card = request.POST.get('t3', '')
        cvv = request.POST.get('t4', '')
        dd = str(date.today())
        receiver = None

        for i in range(len(profileList)):
            plist = profileList[i]
            if plist[1] == rid:
                if plist[7].startswith("Approved"):
                    update = plist[7] + "\n" + username + "#" + amount + "#" + dd
                else:
                    update = "Approved\n" + username + "#" + amount + "#" + dd

                plist[7] = update  # Update local copy
                receiver = plist[0]

                # ✅ Update blockchain as well
                try:
                    tx_hash = contract.functions.updateFunding(i, update).transact()
                    web3.eth.wait_for_transaction_receipt(tx_hash)  # proper syntax for latest web3.py
                except Exception as e:
                    return HttpResponse(f"Blockchain error: {str(e)}")

                break

        if receiver:
            context = {'data': 'Your fund Successfully Sent to ' + receiver}
        else:
            context = {'data': 'Error: Research ID not found.'}

        return render(request, 'FunderScreen.html', context)

def SearchResearch(request):
    if request.method == 'GET':
       return render(request, 'SearchResearch.html', {})
def ReleaseFund(request):
    if request.method == 'GET':
        global profileList
        research_id = request.GET.get('rid')
        types = request.GET.get('type')

        if not research_id or not types:
            return HttpResponse("Missing parameters: 'rid' or 'type'.")

        # You can also validate research_id exists in profileList here if needed

        output = f'''
        <tr>
            <td><font size="3" color="black"><b>Research&nbsp;ID</b></td>
            <td><input type="text" name="t1" size="15" value="{research_id}" readonly></td>
        </tr>
        '''
        context = {'data1': output}
        return render(request, 'ReleaseFund.html', context)

def SearchResearchAction(request):
    if request.method == 'POST':
        global profileList, username
        search = request.POST.get('t1', False)
        query = search.lower().split(" ")
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Researcher Name</font></th>'
        output+='<th><font size=3 color=black>Research ID</font></th>'
        output+='<th><font size=3 color=black>Research Work</font></th>'
        output+='<th><font size=3 color=black>Description</font></th>'
        output+='<th><font size=3 color=black>Technolgies</font></th>'
        output+='<th><font size=3 color=black>Expertised</font></th>'
        output+='<th><font size=3 color=black>Required Funds</font></th>'
        output+='<th><font size=3 color=black>Project Status</font></th>'
        output+='<th><font size=3 color=black>Upload Date</font></th>'
        output+='<th><font size=3 color=black>Click Here to Release Fund</font></th></tr>'
        for i in range(len(profileList)):
            plist = profileList[i]
            work = plist[2].lower().split(" ")
            desc = plist[3].lower().split(" ")
            data1 = list(set(work) & set(query))
            data2 = list(set(desc) & set(query))
            if len(data1) >= 1 or len(data2) >= 1:
                if 'Approved' in plist[7]:
                    approve = plist[7].split("\n")
                    ud = plist[8].split("\n")
                    output+='<tr><td><font size=3 color=black>'+plist[0]+'</font></td>'
                    output+='<td><font size=3 color=black>'+plist[1]+'</font></td>'
                    output+='<td><font size=3 color=black>'+plist[2]+'</font></td>'
                    output+='<td><font size=3 color=black>'+plist[3]+'</font></td>'
                    output+='<td><font size=3 color=black>'+plist[4]+'</font></td>'
                    output+='<td><font size=3 color=black>'+plist[5]+'</font></td>'
                    output+='<td><font size=3 color=black>'+plist[6]+'</font></td>'
                    output+='<td><font size=3 color=black>'+approve[0]+'</font></td>'
                    output+='<td><font size=3 color=black>'+ud[0]+'</font></td>'
                    output+='<td><a href=\'ReleaseFund?rid='+plist[1]+'&type=update\'><font size=3 color=blue>Click Here</font></a></td></tr>'                
        output += "</table><br/><br/><br/><br/>"
        context= {'data':output}        
        return render(request,'FunderScreen.html', context)     
def ViewMessage(request):
    if request.method == 'GET':
        username = request.session.get('username')  # ✅ Get username from session
        if not username:
            return redirect('FundLogin')  # 🔐 Redirect to login if session expired or user not logged in

        global usersList
        output = '<table border=1 align=center>'
        output += '<tr><th><font size=3 color=black>Researcher Name</font></th>'
        output += '<th><font size=3 color=black>Funder Name</font></th>'
        output += '<th><font size=3 color=black>Subject</font></th>'
        output += '<th><font size=3 color=black>Message</font></th>'
        output += '<th><font size=3 color=black>Date</font></th></tr>'

        for i in range(len(usersList)):
            ulist = usersList[i]
            if ulist[0] == username:
                message = ulist[2].split("\n")
                for j in range(1, len(message)):
                    arr = message[j].split("#")
                    if len(arr) >= 5:
                        output += '<tr><td><font size=3 color=black>' + arr[0] + '</font></td>'
                        output += '<td><font size=3 color=black>' + arr[1] + '</font></td>'
                        output += '<td><font size=3 color=black>' + arr[2] + '</font></td>'
                        output += '<td><font size=3 color=black>' + arr[3] + '</font></td>'
                        output += '<td><font size=3 color=black>' + arr[4] + '</font></td></tr>'

        output += "</table><br/><br/><br/><br/>"
        context = {'data': output}
        return render(request, 'FunderScreen.html', context)

def MessagingAction(request):
    if request.method == 'POST':
        global usersList, username
        funder = request.POST.get('t1', False)
        subject = request.POST.get('t2', False)
        msg = request.POST.get('t3', False)
        dd = str(date.today())
        for i in range(len(usersList)):
            ulist = usersList[i]
            if ulist[0] == funder:
                update = ulist[2]+"\n"+username+"#"+funder+"#"+subject+"#"+msg+"#"+dd
                ulist[2] = update
                contract.functions.updateMessaging(i, update).transact()
                break
        context= {'data':'Message Successfully sent to : '+funder}        
        return render(request,'ResearchScreen.html', context) 

def Messaging(request):
    if request.method == 'GET':
        global usersList
        output = '<tr><td><font size="3" color="black"><b>Choose&nbsp;Funder</b></td><td><select name="t1">'
        for i in range(len(usersList)):
            ulist = usersList[i]
            if ulist[4] == 'Funder':
                output += '<option value="'+ulist[0]+'">'+ulist[0]+'</option>'
        output += '</select></td></tr>'
        context= {'data1':output}        
        return render(request,'Messaging.html', context)
def ViewFundStatus(request):
    if request.method == 'GET':
        username = request.session.get('username')  # ✅ safer and session-based
        if not username:
            return redirect('ResearchLogin')  # 🔐 Redirect to login if session expired

        global profileList
        output = '<table border=1 align=center>'
        output += '<tr><th><font size=3 color=black>Researcher Name</font></th>'
        output += '<th><font size=3 color=black>Research ID</font></th>'
        output += '<th><font size=3 color=black>Research Work</font></th>'
        output += '<th><font size=3 color=black>Funder Name</font></th>'
        output += '<th><font size=3 color=black>Release Amount</font></th>'
        output += '<th><font size=3 color=black>Release Date</font></th></tr>'

        for plist in profileList:
            if plist[0] == username and 'Approved' in plist[7]:
                fund_updates = plist[7].split("\n")[1:]  # Skip 'Approved'
                for update in fund_updates:
                    try:
                        funder_name, amount, date = update.split("#")
                        output += f'<tr><td>{plist[0]}</td>'
                        output += f'<td>{plist[1]}</td>'
                        output += f'<td>{plist[2]}</td>'
                        output += f'<td>{funder_name}</td>'
                        output += f'<td>{amount}</td>'
                        output += f'<td>{date}</td></tr>'
                    except ValueError:
                        continue  # Skip malformed records

        output += "</table><br/><br/><br/><br/>"
        context = {'data': output}
        return render(request, 'ResearchScreen.html', context)

def ApprovalStatus(request):
    if request.method == 'GET':
        global profileList, username
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Researcher Name</font></th>'
        output+='<th><font size=3 color=black>Research ID</font></th>'
        output+='<th><font size=3 color=black>Research Work</font></th>'
        output+='<th><font size=3 color=black>Description</font></th>'
        output+='<th><font size=3 color=black>Technolgies</font></th>'
        output+='<th><font size=3 color=black>Expertised</font></th>'
        output+='<th><font size=3 color=black>Required Funds</font></th>'
        output+='<th><font size=3 color=black>Project Status</font></th>'
        output+='<th><font size=3 color=black>Upload Date</font></th></tr>'
        for i in range(len(profileList)):
            plist = profileList[i]
            if plist[0] == username:
                approve = plist[7].split("\n")
                ud = plist[8].split("\n")
                output+='<tr><td><font size=3 color=black>'+plist[0]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[1]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[2]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[3]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[4]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[5]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[6]+'</font></td>'
                output+='<td><font size=3 color=black>'+approve[0]+'</font></td>'
                output+='<td><font size=3 color=black>'+ud[0]+'</font></td></tr>'                
        output += "</table><br/><br/><br/><br/>"
        context= {'data':output}        
        return render(request,'ResearchScreen.html', context)


def ProgressUpdatesAction(request):
    if request.method == 'POST':
        global profileList, username
        rid = request.POST.get('t1', False)
        progress = request.POST.get('t2', False)
        dd = str(date.today())
        for i in range(len(profileList)):
            plist = profileList[i]
            if plist[1] == rid:
                update = plist[8]+"\n"+progress+"#"+dd
                plist[8] = update
                contract.functions.updateProgress(i, update).transact()
                break
        context= {'data':'Work Progress Successfully Updated'}        
        return render(request,'ResearchScreen.html', context) 

def UpdateProgress(request):
    if request.method == 'GET':
        global profileList, research_id
        research_id = request.GET['rid']
        types = request.GET['type']
        output = '<tr><td><font size="3" color="black"><b>Research&nbsp;ID</b></td><td><input type="text" name="t1" size="15" value="'+research_id+'" readonly></td></tr>'
        context= {'data1':output}        
        return render(request,'ProgressUpdates.html', context)
    
def ProgressUpdates(request):
    if request.method == 'GET':
        global profileList, username
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Researcher Name</font></th>'
        output+='<th><font size=3 color=black>Research ID</font></th>'
        output+='<th><font size=3 color=black>Research Work</font></th>'
        output+='<th><font size=3 color=black>Description</font></th>'
        output+='<th><font size=3 color=black>Technolgies</font></th>'
        output+='<th><font size=3 color=black>Expertised</font></th>'
        output+='<th><font size=3 color=black>Required Funds</font></th>'
        output+='<th><font size=3 color=black>Project Status</font></th>'
        output+='<th><font size=3 color=black>Upload Date</font></th>'
        output+='<th><font size=3 color=black>Click Here to Update Progress</font></th></tr>'
        for i in range(len(profileList)):
            plist = profileList[i]
            if 'Approved' in plist[7] and plist[0] == username:
                approve = plist[7].split("\n")
                ud = plist[8].split("\n")
                output+='<tr><td><font size=3 color=black>'+plist[0]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[1]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[2]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[3]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[4]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[5]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[6]+'</font></td>'
                output+='<td><font size=3 color=black>'+approve[0]+'</font></td>'
                output+='<td><font size=3 color=black>'+ud[0]+'</font></td>'
                output+='<td><a href=\'UpdateProgress?rid='+plist[1]+'&type=update\'><font size=3 color=blue>Click to Update</font></a></td></tr>'                
        output += "</table><br/><br/><br/><br/>"
        context= {'data':output}        
        return render(request,'ResearchScreen.html', context)

def ViewFundings(request):
    if request.method == 'GET':
        global profileList
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Researcher Name</font></th>'
        output+='<th><font size=3 color=black>Research ID</font></th>'
        output+='<th><font size=3 color=black>Research Work</font></th>'
        output+='<th><font size=3 color=black>Funder Name</font></th>'
        output+='<th><font size=3 color=black>Release Amount</font></th>'
        output+='<th><font size=3 color=black>Release Date</font></th></tr>'
        for i in range(len(profileList)):
            plist = profileList[i]
            if 'Approved' in plist[7]:
                funds = plist[7].split("\n")
                for j in range(1, len(funds)):
                    arr = funds[j].split("#")
                    output+='<tr><td><font size=3 color=black>'+plist[0]+'</font></td>'
                    output+='<td><font size=3 color=black>'+plist[1]+'</font></td>'
                    output+='<td><font size=3 color=black>'+plist[2]+'</font></td>'
                    output+='<td><font size=3 color=black>'+arr[0]+'</font></td>'
                    output+='<td><font size=3 color=black>'+arr[1]+'</font></td>'
                    output+='<td><font size=3 color=black>'+arr[2]+'</font></td></tr>'
        output += "</table><br/><br/><br/><br/>"
        context= {'data':output}        
        return render(request,'AdminScreen.html', context)            

def ApproveRejectAction(request):
    if request.method == 'GET':
        global profileList
        rid = request.GET['rid']
        types = request.GET['type']
        for i in range(len(profileList)):
            plist = profileList[i]
            if plist[1] == rid:
                plist[7] = types
                contract.functions.updateFunding(i, types).transact({
    'from': web3.eth.accounts[0]
})

                break
        context= {'data':'Research Work with ID = '+rid+" successfully "+types}        
        return render(request,'AdminScreen.html', context)    

def ApproveReject(request):
    if request.method == 'GET':
        global profileList, username
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Researcher Name</font></th>'
        output+='<th><font size=3 color=black>Research ID</font></th>'
        output+='<th><font size=3 color=black>Research Work</font></th>'
        output+='<th><font size=3 color=black>Description</font></th>'
        output+='<th><font size=3 color=black>Technolgies</font></th>'
        output+='<th><font size=3 color=black>Expertised</font></th>'
        output+='<th><font size=3 color=black>Required Funds</font></th>'
        output+='<th><font size=3 color=black>Project Status</font></th>'
        output+='<th><font size=3 color=black>Upload Date</font></th>'
        output+='<th><font size=3 color=black>Accept</font></th>'
        output+='<th><font size=3 color=black>Reject</font></th></tr>'
        for i in range(len(profileList)):
            plist = profileList[i]
            if plist[7] == 'Pending':
                output+='<tr><td><font size=3 color=black>'+plist[0]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[1]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[2]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[3]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[4]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[5]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[6]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[7]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[8]+'</font></td>'
                output+='<td><a href=\'ApproveRejectAction?rid='+plist[1]+'&type=Approved\'><font size=3 color=green>Click to Approved</font></a></td>'
                output+='<td><a href=\'ApproveRejectAction?rid='+plist[1]+'&type=Rejected\'><font size=3 color=red>Click to Reject</font></a></td></tr>'
        output += "</table><br/><br/><br/><br/>"
        context= {'data':output}        
        return render(request,'AdminScreen.html', context)

def SubmitResearchAction(request):
    if request.method == 'POST':
        global profileList

        # ✅ Get the username from session
        username = request.session.get('username')
        if not username:
            return HttpResponse("Error: Username not found in session. Please login again.")

        rwork = request.POST.get('t1', False)
        desc = request.POST.get('t2', False)
        technology = request.POST.get('t3', False)
        expertise = request.POST.get('t4', False)
        funds = request.POST.get('t5', False)
        myfile = request.FILES['t6'].read()
        fname = request.FILES['t6'].name
        rid = str(len(profileList) + 1)
        fname = fname.split(".")
        fname = rid + "." + fname[1]
        upload_date = str(date.today())

        msg = contract.functions.saveResearch(
            username, rid, rwork, desc, technology, expertise, funds, "Pending", upload_date
        ).transact({
            'from': web3.eth.accounts[0]
        })

        tx_receipt = web3.eth.wait_for_transaction_receipt(msg)
        profileList.append([username, rid, rwork, desc, technology, expertise, funds, "Pending", upload_date])
        
        if os.path.exists("ResearchApp/static/works/" + fname):
            os.remove("ResearchApp/static/works/" + fname)

        with open("ResearchApp/static/works/" + fname, "wb") as file:
            file.write(myfile)

        context = {
            'data': 'Your research work created with ID = ' + str(rid) +
                    ' & Successfully submitted to Admin for Approval<br/><br/>' + str(tx_receipt)
        }
        return render(request, 'SubmitResearch.html', context)

def SubmitResearch(request):
    if request.method == 'GET':
        return render(request,'SubmitResearch.html', {})

def AdminLogin(request):
    if request.method == 'GET':
        return render(request,'AdminLogin.html', {})

def index(request):
    if request.method == 'GET':
        return render(request,'index.html', {})

def Register(request):
    if request.method == 'GET':
       return render(request, 'Register.html', {})
    
def ResearchLogin(request):
    if request.method == 'GET':
       return render(request, 'ResearchLogin.html', {})

def FundLogin(request):
    if request.method == 'GET':
       return render(request, 'FundLogin.html', {})    

def RegisterAction(request):
    if request.method == 'POST':
        global usersList
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        contact = request.POST.get('t3', False)
        email = request.POST.get('t4', False)
        user_type = request.POST.get('t5', False)
        status = "none"
        for i in range(len(usersList)):
            users = usersList[i]
            if username == users[0]:
                status = "exists"
                break
        if status == "none":
            msg = contract.functions.saveUser(username, password, contact, email, user_type).transact({'from': web3.eth.accounts[0]})
            tx_receipt = web3.eth.wait_for_transaction_receipt(msg)
            usersList.append([username, password, contact, email, user_type])
            context= {'data':'Signup Process Completed<br/>'+str(tx_receipt)}
            return render(request, 'Register.html', context)
        else:
            context= {'data':'Given username already exists'}
            return render(request, 'Register.html', context)
def FundLoginAction(request):
    if request.method == 'POST':
        global usersList
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        status = 'none'
        for i in range(len(usersList)):
            ulist = usersList[i]
            user1 = ulist[0]
            pass1 = ulist[1]
            utype = ulist[4]
            if user1 == username and pass1 == password and utype == 'Funder':
                status = "success"
                break
        if status == 'success':
            request.session['username'] = username  # ✅ FIXED: store session
            output = 'Welcome ' + username
            context = {'data': output}
            return render(request, "FunderScreen.html", context)
        else:
            context = {'data': 'Invalid login details'}
            return render(request, 'FundLogin.html', context)

def ResearchLoginAction(request):
    if request.method == 'POST':
        global username, contract, usersList
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        status = 'none'
        for i in range(len(usersList)):
            ulist = usersList[i]
            user1 = ulist[0]
            pass1 = ulist[1]
            utype = ulist[4]
            if user1 == username and pass1 == password and utype == 'Researcher':
                status = "success"
                break
        if status == 'success':
            request.session['username'] = username  # ✅ store username in session
            output = 'Welcome ' + username
            context = {'data': output}
            return render(request, "ResearchScreen.html", context)
        if status == 'none':
            context = {'data': 'Invalid login details'}
            return render(request, 'ResearchLogin.html', context)

        
def AdminLoginAction(request):
    if request.method == 'POST':
        global username, contract, usersList
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        if username == 'admin' and password == 'admin':
            output = 'Welcome '+username
            context= {'data':output}
            return render(request, "AdminScreen.html", context)
        else:
            context= {'data':'Invalid login details'}
            return render(request, 'AdminLogin.html', context)










        


        
