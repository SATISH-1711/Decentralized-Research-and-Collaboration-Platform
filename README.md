
# Decentralized Research Funding & Collaboration Platform

##  Overview

This project is a **Blockchain-powered platform** to connect researchers and funders in a secure, transparent, and tamper-proof environment.
Instead of relying on centralized servers (which can be altered by administrators), all data is stored on the **Ethereum blockchain** using **Solidity smart contracts**.
The platform is built with:

* **Backend:** Django (Python).
* **Blockchain:** Ethereum (Truffle, Ganache).
* **Smart Contracts:** Solidity.
* **Frontend:** HTML/CSS/JS served by Django.

##  Features

* **New User Signup:** Researchers and funders can register, with data stored on the blockchain.
* **Admin Dashboard:** Approve or reject research proposals, view funders’ investments.
* **Researcher Dashboard:**

  * Submit research proposals.
  * View approval status.
  * Update project progress.
  * View funding status.
  * Message funders.
* **Funder Dashboard:**

  * Search for research projects.
  * Fund selected proposals.
  * View past investments.
  * Read messages from researchers.
* **Secure & Transparent:** Every transaction is immutable and recorded on-chain.

##  Tech Stack

* **Python (Django)** – Web framework
* **Solidity** – Smart contract logic (`Research.sol`)
* **Web3.py** – Python–Ethereum interaction
* **Truffle** – Smart contract deployment
* **Ganache** – Local Ethereum blockchain

## How to Run

1. **Start Truffle Blockchain**

   ```bash
   cd hello-eth
   truffle develop
   migrate --reset
   ```

2. **Run Django Server**

   ```bash
   cd "Decentralized Research Funding & Collaboration Platform"
   python manage.py runserver
   ```

3. **Open in Browser**

   ```
   http://127.0.0.1:8000/index.html
   ```

##  Basic Test Flow

Refer to **BasicWorkflowTest.txt** for a step-by-step:

1. Register user
2. Login as Researcher/Funder
3. Submit research
4. Approve/Reject
5. Release funds
6. Update progress
7. Messaging

