print("welcome to xyz bank")
a_c_no=str(input("enter  12 digit card number:"))
balance=10000.00
pin_no=int(input("enter your pin :" ))
if a_c_no !=" ":
    if type(pin_no) == int:
        print("welcome customer what you wanted to proceed: ")
        x="deposite"
        y="withdraw"
        z="mini statement"
        user_choice=str(input("enter what you need from deposite |withdraw | mini statement "))
        if user_choice==x:
            print("welcome to desposite space")
            deposite_amount=float(input("enter deposite:"))
            balance+=deposite_amount
            print("amount deposite was sucessful","/nyour balance is:",balance )
        elif user_choice==y:
            print("well come to withdraw space")
            withdraw_amount=float(input("enter deposite:"))
            balance-=withdraw_amount
            print("transaction sucessful","/n please collect cash")
        elif user_choice==z:
            print("your balance is:",balance)
            



    else:
        print("plz enter valid  pin in numbers")
  
else: 
   print("enter valid a/c no")