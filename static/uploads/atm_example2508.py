ac_data=["1234 5678 9012","3456 7890 1234","5678 9012 3456","7890 1234 5678"]
pin_no={"1234 5678 9012":1234,"3456 7890 1234":3456,"5678 9012 3456":5678,"7890 1234 5678":7890}

print("welcome to xyz bank")
a_c_no=str(input("enter  12 digit card numnber:"))
if a_c_no in ac_data:
    
  pin_no=int(input("enter your pin :" ))
  balance=10000.00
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
              print("amount deposit was sucessfull","\nyour account balanace is:",balance)
          elif user_choice==y:
              print("welcome to withdrawl space")
              withdraw_amount=float(input("enter amount :"))
              if withdraw_amount<=balance:
                  balance-=withdraw_amount
                  print("transaction sucessful \n please collect your cash ")

                  print("your balace is ", balance)
              elif withdraw_amount>balance:
                   print("sorry insuffecient funds")


          elif user_choice==z:
              print("hello customer","your a/c balance is ",balance)

          else:
              print("please enter correct value \n from deposite |withdraw | mini statement ")


      else:
          print("plz enter valid  pin in numbers")
  
  else: 
     print("enter valid a/c no")

#   print(balance,"called outside of block")
    

else:
    print("invalid a/c no \n please enter valid account no in \n xxxx xxxx xxxx form")